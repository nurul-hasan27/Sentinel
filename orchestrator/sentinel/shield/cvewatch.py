"""cvewatch.py — turn a CVE scan of the image's parts list into "what is new since last time" events.
Plain English: the scan lists known security advisories that mention parts of the image. This keeps the previous list and reports only the new
ones, so a daily run says something only when something changed. Tool: Bootlin sbom-cve-check (GPL-2.0, run as an external program) over a local
copy of the public CVE List. Docs: docs/adr/0027-cve-watch.md"""
from __future__ import annotations
import csv, json, subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]


def parse_csv(path: Path) -> list[dict]:
    out = []
    with open(path, newline="") as f:
        for r in csv.DictReader(f):
            score = next((float(r[k]) for k in ("scorev4", "scorev3", "scorev2") if r.get(k)), None)
            out.append({"cve": r["vuln-id"], "package": r["build"], "version": r["version"], "score": score, "status": r["status"], "note": r["statement"], "binaries": r["package names"]})
    return out


def key(f: dict) -> str:
    return f"{f['cve']}|{f['package']}|{f['version']}"


def diff(previous: dict | None, current: list[dict]) -> tuple[list[dict], list[str]]:
    """(new findings, keys that disappeared). previous = {'keys': [...]} or None for the first run (everything is new)."""
    prev = set(previous["keys"]) if previous else set()
    now = {key(f): f for f in current}
    new = [f for k, f in now.items() if k not in prev]
    gone = sorted(prev - set(now))
    return sorted(new, key=lambda f: (-(f["score"] or 0), f["cve"])), gone


def load_state(path: Path) -> dict | None:
    return json.loads(path.read_text()) if path.exists() else None


def save_state(path: Path, current: list[dict], meta: dict) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps({"keys": sorted(key(f) for f in current), "meta": meta}, indent=1))


def db_info() -> dict:
    d = ROOT / "bench/.cache/p06/cvedb/cvelist"
    try:
        rev = subprocess.run(["git", "-C", str(d), "log", "-1", "--format=%H %cI"], capture_output=True, text=True, check=True).stdout.strip()
    except Exception:
        rev = "unknown"
    return {"cve_list_commit": rev}


def scan(sbom: Path, out_csv: Path, offline: bool) -> subprocess.CompletedProcess:
    cmd = [str(ROOT / "bench/cve-scan.sh"), str(sbom), str(out_csv)] + (["--offline"] if offline else [])
    return subprocess.run(cmd, capture_output=True, text=True)
