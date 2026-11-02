#!/usr/bin/env python3
"""footprint-report.py — runs the observe/footprint block's reader on the saved buildhistory folders and writes evidence/P09/footprint/footprint-s19.json.
Plain English: the footprint numbers come out of the build's own files, not from typing. Also compares default, hardened and (when present) the stock image.
Links: blocks/observe/footprint/README.md, P09 deviations 23 and 27. Usage: bench/footprint-report.py"""
import importlib.util, json, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location("fp", ROOT / "blocks/observe/footprint/block.py")
fp = importlib.util.module_from_spec(spec)
sys.path.insert(0, str(ROOT / "orchestrator")); spec.loader.exec_module(fp)

base = ROOT / "evidence/P09/footprint/buildhistory-s19"
out = {"method": "installed-package-sizes.txt and image-info.txt from Yocto buildhistory (VM builds 2026-11-02), parsed by blocks/observe/footprint; installed sizes are uncompressed KiB", "emulated": True, "images": {}}
for name in ("default", "hardened", "stock"):
    d = base / name / "buildhistory-image"
    if not (d / "installed-package-sizes.txt").exists():
        continue
    s = fp.summarise(d)
    s["flash_image_bytes"] = 67108864 if name != "stock" else None
    out["images"][name] = {k: s[k] for k in ("packages", "installed_kib", "sentinel_kib", "sentinel_share_percent", "image_size_kib", "sentinel_packages", "largest")}
if "default" in out["images"] and "stock" in out["images"]:
    a, b = out["images"]["default"], out["images"]["stock"]
    out["default_vs_stock"] = {"extra_packages": a["packages"] - b["packages"], "extra_installed_kib": a["installed_kib"] - b["installed_kib"],
                               "note": "difference includes everything the Sentinel build adds: Sentinel packages, TPM tools and kernel options, not only sentinel-* packages"}
if "default" in out["images"] and "hardened" in out["images"]:
    out["hardened_vs_default"] = {"extra_installed_kib": out["images"]["hardened"]["installed_kib"] - out["images"]["default"]["installed_kib"]}
(ROOT / "evidence/P09/footprint/footprint-s19.json").write_text(json.dumps(out, indent=1))
print(json.dumps({k: {kk: vv for kk, vv in v.items() if kk not in ("largest", "sentinel_packages")} for k, v in out["images"].items()}, indent=1))
for k in ("default_vs_stock", "hardened_vs_default"):
    if k in out: print(k, out[k])
