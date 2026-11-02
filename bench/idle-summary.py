#!/usr/bin/env python3
"""idle-summary.py — turns the raw idle-footprint files (ram.txt, cpu.txt, method.txt) into evidence/P09/footprint/idle-s19/summary.json.
Plain English: reads the saved idle memory and CPU numbers of the default and hardened s19 images and writes them as JSON, so the console shows what the files say, not typed-in numbers.
Usage: bench/idle-summary.py [idle-dir]. Links: bench/idle-footprint.sh, P09 deviation 23, review fix 4."""
import json, re, sys
from pathlib import Path

D = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(__file__).resolve().parents[1] / "evidence/P09/footprint/idle-s19"
out = {"note": "Emulated BMC, one boot per image, 10 minutes idle. CPU is emulator time: compare the two images, not a hardware figure.", "images": {}}
for v in ("default", "hardened"):
    d = D / f"out-{v}"
    ram = (d / "ram.txt").read_text(); cpu = (d / "cpu.txt").read_text(); meth = (d / "method.txt").read_text()
    reads = [float(x) for x in re.findall(r"busy_percent=([\d.]+)", cpu)]
    out["images"][v] = {"mem_total_kb": int(re.search(r"MemTotal:\s+(\d+)", ram).group(1)), "mem_available_kb": int(re.search(r"MemAvailable:\s+(\d+)", ram).group(1)),
                        "cpu_busy_percent_reads": reads, "cpu_busy_percent_mean": round(sum(reads) / len(reads), 2),
                        "idle_wait_s": int(re.search(r"idle_wait_s=(\d+)", meth).group(1)), "image_sha256": re.search(r"sha256=([0-9a-f]{64})", meth).group(1),
                        "source_files": [f"out-{v}/ram.txt", f"out-{v}/cpu.txt", f"out-{v}/method.txt"]}
(D / "summary.json").write_text(json.dumps(out, indent=1) + "\n")
print("wrote", D / "summary.json")
