"""Read-only WSGI app behind Caddy. The web identity has no SSH key."""
import base64
import hashlib
import hmac
import json
from pathlib import Path
import sqlite3
import time
from urllib.parse import parse_qs

from gpu_usage import report
from waitress import serve

APP = Path(__file__).resolve().parent
DATA = APP.parent / "data"
BASE = "/gaasd/status-ppu"
AUTH = json.loads((APP.parent / "auth/verifier.json").read_text(encoding="utf-8-sig"))
METHOD, SALT, HASH = AUTH["password_hash"].split("$")
if METHOD != "scrypt:32768:8:1":
    raise RuntimeError("Unrecognized GAASD verifier")
verified = None
FILES = {"": ("status.html", "text/html"), "/": ("status.html", "text/html")}
for name in ("status.css", "dashboard.css", "status.js", "status-gpu-usage.js"):
    FILES["/assets/" + name] = (name, "text/css" if name.endswith(".css") else "text/javascript")


def authorized(header):
    global verified
    scheme, _, token = header.partition(" ")
    if scheme.lower() != "basic" or len(token) > 3072:
        return False
    try:
        user, password = base64.b64decode(token, validate=True).split(b":", 1)
    except ValueError:
        return False
    if not hmac.compare_digest(user, AUTH["username"].encode()) or len(password) > 512:
        return False
    digest = hashlib.sha256(password).digest()
    if verified is not None and hmac.compare_digest(verified, digest):
        return True
    candidate = hashlib.scrypt(password, salt=SALT.encode(), n=32768, r=8, p=1,
                               maxmem=64 * 1024**2, dklen=len(HASH) // 2)
    if hmac.compare_digest(candidate.hex(), HASH):
        verified = digest
        return True
    return False


def read(name):
    return json.loads((DATA / name).read_bytes())


def api(path, args):
    if args.get("server", ["ppu"])[0] != "ppu":
        raise ValueError("unknown server")
    if path == "/api/history":
        return read("history.json")
    if path == "/api/gpu-usage":
        selected = {k: v[0] for k, v in args.items() if k in {"group", "count", "through"}}
        return report(DATA / "usage.sqlite3", gpu_count=16, **selected)
    snapshot = read("latest.json")
    age = max(0, time.time() - snapshot["generated_at"])
    try:
        connection = read("connection.json")
    except FileNotFoundError:
        connection = {}
    snapshot.update(server=dict(id="ppu", name="阿里云 · 16 卡 PPU", address="172.25.17.33"),
                    age_seconds=age, stale=age > 90 or connection.get("ok") is False,
                    connection=connection)
    return snapshot


def application(env, respond):
    headers = [("Cache-Control", "no-store"), ("X-Content-Type-Options", "nosniff"),
               ("X-Robots-Tag", "noindex, nofollow, noarchive"), ("Referrer-Policy", "no-referrer"),
               ("Content-Security-Policy", "default-src 'self'; script-src 'self'; style-src 'self'; "
                "img-src 'self' data:; connect-src 'self'; frame-ancestors 'none'; base-uri 'none'; object-src 'none'")]
    status, mime, body = "404 Not Found", "text/plain", b"Not found"
    url = env.get("PATH_INFO", "")
    path = url[len(BASE):]
    if not authorized(env.get("HTTP_AUTHORIZATION", "")):
        status, body = "401 Unauthorized", b"Authentication required"
        headers.append(("WWW-Authenticate", 'Basic realm="GAASD Statistics", charset="UTF-8"'))
    elif env["REQUEST_METHOD"] not in ("HEAD", "GET"):
        status, body = "405 Method Not Allowed", b"Read-only"
        headers.append(("Allow", "GET, HEAD"))
    elif url == BASE or url.startswith(BASE + "/"):
        if path in FILES:
            name, mime = FILES[path]
            status, body = "200 OK", (APP / "ui" / name).read_bytes()
        elif path in ("/api/snapshot", "/api/history", "/api/gpu-usage"):
            try:
                args = parse_qs(env.get("QUERY_STRING", ""), max_num_fields=8)
                payload = api(path, args)
                status, mime = "200 OK", "application/json"
                body = json.dumps(payload, ensure_ascii=False, allow_nan=False).encode()
            except (ValueError, OverflowError):
                status, body = "400 Bad Request", b"Invalid query"
            except (OSError, sqlite3.Error):
                status, body = "503 Service Unavailable", b"Sample not ready"
    headers.extend([("Content-Type", mime + "; charset=utf-8"), ("Content-Length", str(len(body)))])
    respond(status, headers)
    return [] if env["REQUEST_METHOD"] == "HEAD" else [body]


if __name__ == "__main__":
    serve(application, host="127.0.0.1", port=18465, threads=4, expose_tracebacks=False)
