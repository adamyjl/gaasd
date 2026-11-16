"""Alibaba Cloud Windows sampler. Runs independently of HTTP requests."""
import json
import os
from pathlib import Path
import subprocess
import time

from gpu_usage import UsageStore
from status_collector import Sampler, atomic_json

ROOT = Path(__file__).resolve().parent.parent
SSH = Path(os.environ["SystemRoot"]) / "System32/OpenSSH/ssh.exe"


def collect():
    result = subprocess.run([str(SSH), "-F", str(ROOT / "private/ssh_config"), "-T",
                             "ppu-node", "/usr/bin/python3.11 /opt/gaasd-ppu-monitor/probe.py"],
                            check=True, capture_output=True, timeout=24)
    if len(result.stdout) > 4_000_000:
        raise ValueError("Oversized sample")
    data = json.loads(result.stdout)
    if data["host"]["name"] != "qcjd-ppu-02" or abs(time.time() - data["generated_at"]) > 90:
        raise ValueError("Unexpected host or stale response")
    return data


if __name__ == "__main__":
    folder = ROOT / "data"
    publisher = Sampler(folder, profile="ppu")
    store = UsageStore(folder / "usage.sqlite3", gpu_count=16, read_only_web=True)
    while True:
        start = time.monotonic()
        try:
            snapshot = collect()
            publisher.publish(snapshot)
            connection = dict(ok=True, message=None)
        except (OSError, ValueError, KeyError, subprocess.SubprocessError) as exc:
            connection = dict(ok=False, message="PPU 采集连接异常，显示最后一次成功采样。请检查奇安信 VPN 和内网跳板。")
            print(type(exc).__name__, flush=True)
        atomic_json(folder / "connection.json", dict(checked_at=time.time(), **connection))
        if connection["ok"]:
            store.record(snapshot)
        time.sleep(max(1, 30 - (time.monotonic() - start)))
