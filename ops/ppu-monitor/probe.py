"""Read-only sample for qcjd-ppu-02. Uses the vendor's CSV query interface."""
import csv
import json
from pathlib import Path
import subprocess
import time

from gpu_metrics import GPU_FIELDS, numeric, parse_gpus
from status_collector import Sampler


def query(kind, fields):
    command = ["/opt/pg1/ppu-smi/bin/ppu-smi", "--query-" + kind + "=" + fields,
               "--format=csv,noheader,nounits"]
    return subprocess.run(command, check=True, capture_output=True, text=True, timeout=6).stdout


def accelerators():
    result = dict(expected_count=16, devices=[], processes=[], available=False)
    try:
        fields = GPU_FIELDS.replace(".gpu", ".ppu")
        devices = parse_gpus(query("ppu", fields))
        for device in devices:
            if device["performance_state"] in ("N/A", "[N/A]"):
                device["performance_state"] = None
        result.update(available=True, devices=devices)
        if len(devices) != 16:
            result["note"] = f"预期 16 张 PPU，本次读取到 {len(devices)} 张。"
    except (OSError, ValueError, subprocess.SubprocessError):
        result["note"] = "PPU-SMI 暂时无法读取设备。"
        return result
    try:
        raw = query("compute-apps", "ppu_uuid,pid,process_name,used_memory")
        for uuid, pid, name, used in csv.reader(raw.splitlines(), skipinitialspace=True):
            result["processes"].append(dict(gpu_uuid=uuid, pid=int(pid), name=Path(name).name,
                                            memory_used=numeric(used, 1024**2)))
    except (OSError, ValueError, subprocess.SubprocessError):
        result["process_note"] = "PPU-SMI 未返回完整的进程信息。"
    return result


if __name__ == "__main__":
    sampler = Sampler(None, profile="ppu")
    sampler.sample()
    time.sleep(1)
    snapshot = sampler.sample()
    snapshot["gpu"] = accelerators()
    print(json.dumps(snapshot, ensure_ascii=True, allow_nan=False))
