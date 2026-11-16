"""Assemble a private deployment directory from the shared GAASD dashboard and wheels."""
from pathlib import Path
import re
import shutil
import sys
import zipfile

HERE = Path(__file__).resolve().parent
BACKEND = HERE.parents[1] / "backend"
ROOT = Path(sys.argv[1]).resolve()
BASE = "/gaasd/status-ppu"


def put(name, content):
    (ROOT / "windows/ui" / name).write_text(content, encoding="utf-8")


for system in ("linux", "windows"):
    target = ROOT / system
    target.mkdir(parents=True, exist_ok=True)
    wheels = list((ROOT / "wheels" / system).glob("*.whl"))
    if not wheels:
        raise RuntimeError("Missing wheels for " + system)
    for wheel in wheels:
        with zipfile.ZipFile(wheel) as archive:
            archive.extractall(target)
    for name in ("status_collector.py", "gpu_metrics.py"):
        shutil.copy2(BACKEND / name, target)
shutil.copy2(HERE / "probe.py", ROOT / "linux")
for name in ("collect.py", "web.py"):
    shutil.copy2(HERE / name, ROOT / "windows")
shutil.copy2(BACKEND / "gpu_usage.py", ROOT / "windows")
(ROOT / "windows/ui").mkdir(exist_ok=True)
ui = BACKEND / "ui"
for name in ("status.css", "dashboard.css"):
    shutil.copy2(ui / name, ROOT / "windows/ui")

html = (ui / "status.html").read_text(encoding="utf-8")
html = html.replace("/status/assets/", BASE + "/assets/").replace("/favicon.svg", "data:,")
html = html.replace('href="/"', 'href="/gaasd/"').replace('服务器状态 · GAASD', 'PPU 服务器状态 · GAASD')
html = re.sub(r'(<nav class="top-actions".*?</span>).*?</nav>',
              r'\1<a href="/gaasd/">GAASD 首页 ↗</a></nav>', html, count=1, flags=re.S)
html = re.sub(r'(<select id="server-select">).*?</select>',
              r'\1<option value="ppu">阿里云 · 16 卡 PPU</option></select>', html, count=1, flags=re.S)
html = html.replace("正在连接腾讯云服务器", "正在连接 PPU 计算服务器")
html = html.replace("<h1>服务器状态</h1>", "<h1>PPU 服务器状态</h1>")
html = html.replace("8 × A100", "16 × ZW810E").replace("8 卡", "16 卡").replace("8 张卡", "16 张卡")
html = re.sub(r"显存为 8\s+张卡", "显存为 16 张卡", html)
html = re.sub(r"各机器每 30 秒采样.*?保持开机联网。", "阿里云每 30 秒经奇安信 VPN 和内网跳板采样。"
              "最近 24 小时的趋势按分钟汇总。关闭网页后，后台仍会继续采集。", html, flags=re.S)
put("status.html", html.replace("GPU", "PPU"))
js = (ui / "status.js").read_text(encoding="utf-8")
js = js.replace('`/${location.pathname.split("/")[1]}`', repr(BASE))
js = js.replace('=== "intranet"', '=== "ppu"').replace('gpu.expected_count || 8', 'gpu.expected_count || 16')
put("status.js", js.replace("NVIDIA 驱动", "PPU 驱动").replace("GPU", "PPU"))
js = (ui / "status-gpu-usage.js").read_text(encoding="utf-8")
js = js.replace('["intranet", "rtx4090", "rtx5090"].includes(server)', 'server === "ppu"')
put("status-gpu-usage.js", js.replace("8 卡", "16 卡").replace("GPU", "PPU"))
