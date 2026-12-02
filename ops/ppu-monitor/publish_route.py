"""Validate and gracefully reload only the PPU addition to the existing Caddyfile."""
import datetime
import hashlib
import json
import os
from pathlib import Path
import shutil
import subprocess
import urllib.error
import urllib.request

ROOT = Path(r"C:\ProgramData\GAASD-PPU-Monitor")
CONFIG = Path(r"C:\srv\ai-cbdes-rule\app\.runtime\Caddyfile")
CADDY = CONFIG.parent / "bin/caddy.exe"
MARKER = b"  @gaasd_exact path /gaasd"
BLOCK = b"""  handle /gaasd/status-ppu {
    reverse_proxy 127.0.0.1:18465
  }
  handle /gaasd/status-ppu/* {
    reverse_proxy 127.0.0.1:18465
  }
"""
opener = urllib.request.build_opener(urllib.request.ProxyHandler({}))


def caddy(action, path):
    return subprocess.check_output([str(CADDY), action, "--config", str(path), "--adapter",
                                    "caddyfile"], stderr=subprocess.PIPE)


def probe(path):
    try:
        page = opener.open("http://127.0.0.1" + path, timeout=5)
    except urllib.error.HTTPError as error:
        page = error
    with page:
        return page.status, page.headers.get("WWW-Authenticate"), hashlib.sha256(page.read()).digest()


if __name__ == "__main__":
    raw = CONFIG.read_bytes()
    needle = BLOCK.replace(b"\n", b"\r\n") if b"\r\n" in raw else BLOCK
    if needle in raw:
        raise SystemExit("PPU route already installed")
    if raw.count(MARKER) != 1:
        raise SystemExit("Unexpected Caddyfile layout")
    active = json.load(opener.open("http://127.0.0.1:2019/config/", timeout=5))
    if json.loads(caddy("adapt", CONFIG)) != active:
        raise SystemExit("Active Caddy configuration differs from disk")
    if not json.loads((ROOT / "data/connection.json").read_bytes())["ok"]:
        raise SystemExit("Collector not ready")
    before = probe("/gaasd/")
    backup = ROOT / "private" / ("Caddyfile.before-" + datetime.datetime.now().strftime("%Y%m%d-%H%M%S"))
    shutil.copy2(CONFIG, backup)
    candidate = CONFIG.with_name("Caddyfile.ppu-" + str(os.getpid()))
    try:
        candidate.write_bytes(raw.replace(MARKER, needle + MARKER))
        caddy("validate", candidate)
        if CONFIG.read_bytes() != raw:
            raise SystemExit("Configuration changed during validation")
        os.replace(candidate, CONFIG)
        try:
            caddy("reload", CONFIG)
            for path in ("/gaasd/status-ppu", "/gaasd/status-ppu/api/snapshot"):
                code, realm, _ = probe(path)
                if code != 401 or not realm or "GAASD Statistics" not in realm:
                    raise RuntimeError("Route authentication check failed")
            if probe("/gaasd/") != before:
                raise RuntimeError("Existing GAASD homepage changed")
        except Exception:
            shutil.copy2(backup, candidate)
            os.replace(candidate, CONFIG)
            caddy("reload", CONFIG)
            raise
        print("Reloaded; protected page and API verified; homepage matches. Backup:", backup)
    finally:
        candidate.unlink(missing_ok=True)
