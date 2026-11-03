#!/usr/bin/env python3
"""check-records.py — check every run record under a folder (P10). Plain English: for each run folder with a record.json it (1) validates the
record against orchestrator/schemas/run-record.v1.schema.json, (2) recomputes it from the raw files and fails on any difference, and (3) checks
that the logs/ files exist. Usage: check-records.py <folder> [--no-recompute]. Exit 1 if anything is wrong."""
import json, subprocess, sys
from pathlib import Path
import jsonschema

ROOT = Path(__file__).resolve().parent.parent
schema = json.loads((ROOT / "orchestrator/schemas/run-record.v1.schema.json").read_text())
base = Path(sys.argv[1]); recompute = "--no-recompute" not in sys.argv
bad = n = 0
for rec in sorted(base.rglob("record.json")):
    n += 1
    d = rec.parent
    try:
        r = json.loads(rec.read_text())
        jsonschema.validate(r, schema)
    except Exception as e:
        print("SCHEMA", rec, str(e)[:160]); bad += 1; continue
    for f in ("logs/summary.plain.md", "logs/summary.engineering.md"):
        if not (d / f).exists():
            print("MISSING", d / f); bad += 1
    if recompute:
        sf = r["story"]["file"]
        p = subprocess.run([sys.executable, str(ROOT / "bench/export-record.py"), str(d), "--story-file", str(ROOT / sf), "--attempt", str(r["run"]["attempt"]),
                            "--image-name", r["run"]["image"].get("name") or "", "--check"], capture_output=True, text=True, cwd=ROOT)
        if p.returncode != 0:
            print("RECOMPUTE", rec, p.stdout.strip()[:120]); bad += 1
print(f"checked {n} records, {bad} problems")
sys.exit(1 if bad else 0)
