#!/usr/bin/env python3
"""build_demo_static.py — writes the JSON data folder of the replay-only demo (make demo-static).
Plain English: copies a handful of saved, real emulator runs and asks the console's own server code
for every answer the screens need, then saves those answers as files. The result needs no server.
Links: docs/DEMO-TRY-IT.md. Usage: build_demo_static.py <out_dir>/data"""
from __future__ import annotations
import json, shutil, sys, tempfile
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "orchestrator"))
from fastapi.testclient import TestClient  # noqa: E402
from sentinel.server import create_app  # noqa: E402

KEEP = ("trace.jsonl", "result.json", "env.json", "thermal.json", "power.json", "ledger.jsonl", "ledger.pub", "ledger.witness.json")


def bundles() -> list[Path]:
    out = []
    for line in (ROOT / "demo" / "bundles.txt").read_text().splitlines():
        line = line.split("#")[0].strip()
        if line:
            p = ROOT / line
            if not (p / "trace.jsonl").exists() or not (p / "result.json").exists():
                sys.exit(f"missing bundle: {line}")
            out.append(p)
    return out


def copy_runs(dest: Path) -> set[str]:
    """Copies the curated bundles (trace/result/ledger files only) into dest/<run_id>/; returns the story names."""
    names = set()
    for b in bundles():
        res = json.loads((b / "result.json").read_text())
        d = dest / res["run_id"]; d.mkdir(parents=True)
        for f in KEEP:
            if (b / f).exists():
                shutil.copy2(b / f, d / f)
        names.add(res["story"])
    return names


def main(data: Path) -> None:
    if data.exists():
        shutil.rmtree(data)
    (data / "stories").mkdir(parents=True); (data / "runs").mkdir()
    with tempfile.TemporaryDirectory() as td:
        runs, stories = Path(td) / "runs", Path(td) / "stories"
        runs.mkdir(); stories.mkdir()
        copy_runs(runs)
        # every story file (the library lists them all); only the curated ones have a saved run to replay
        for s in (ROOT / "stories").glob("*.yaml"):
            shutil.copy2(s, stories / s.name)
        c = TestClient(create_app(runs_dir=runs, stories_dir=stories), raise_server_exceptions=False)

        def dump(url: str, dest: str, optional: bool = False, patch=None) -> None:
            r = c.get(url)
            if r.status_code >= 400 and optional:
                if r.status_code != 404:
                    print(f"note: {url} not included (server said {r.status_code})")
                return
            r.raise_for_status()
            body = r.json()
            if patch:
                body = patch(body)
            f = data / (dest + ".json"); f.parent.mkdir(parents=True, exist_ok=True)
            f.write_text(json.dumps(body, separators=(",", ":")))

        for k in ("blocks", "nodes", "stories", "soak", "facts", "proof"):
            dump(f"/api/{k}", k)
        st = c.get("/api/stories").json()
        for s in st:
            dump(f"/api/stories/{s['file']}", f"stories/{s['file']}")
        listing = c.get("/api/runs").json()
        # newest first, as the server lists them; the date is the bundle's save time, so use the run id's own stamp
        for r in listing:
            r["date"] = datetime.strptime(r["run_id"][:15], "%Y%m%dT%H%M%S").replace(tzinfo=timezone.utc).isoformat()
        p10 = {json.loads(m.read_text())["sha256"] for m in (ROOT / "evidence/P10/images").glob("*/manifest.json")}
        for r in listing:   # honest label: which image made this run
            try:
                sha = json.loads((runs / r["run_id"] / "env.json").read_text()).get("image_sha256")
            except Exception:
                sha = None
            r["image_label"] = "p10" if sha in p10 else "older image"
        listing.sort(key=lambda r: r["run_id"], reverse=True)
        (data / "runs.json").write_text(json.dumps(listing, separators=(",", ":")))
        stamp = datetime.now(timezone.utc).isoformat(timespec="seconds").replace("+00:00", "Z")
        for r in listing:
            i = r["run_id"]
            dump(f"/api/runs/{i}/trace", f"runs/{i}/trace")
            dump(f"/api/runs/{i}/thermal", f"runs/{i}/thermal", optional=True)
            dump(f"/api/runs/{i}/power", f"runs/{i}/power", optional=True)
            dump(f"/api/runs/{i}/ledger", f"runs/{i}/ledger", optional=True,
                 patch=lambda b: {**b, "checked_at": stamp + " (when this demo was built)"})
    print(f"demo data: {len(listing)} runs, {len(st)} stories -> {data}")


if __name__ == "__main__":
    if sys.argv[1] == "--runs":                       # only the runs folder, for the hosted live demo (scripts/demo-server/vm.sh)
        out = Path(sys.argv[2])
        if out.exists(): shutil.rmtree(out)
        out.mkdir(parents=True); print(f"{len(copy_runs(out))} stories' runs -> {out}")
    else:
        main(Path(sys.argv[1]))
