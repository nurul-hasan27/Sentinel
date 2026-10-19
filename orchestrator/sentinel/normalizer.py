"""normalizer.py — turn raw probe records into trace events using mapping rules.
Plain English: probes capture raw lines from the real system; rules in
orchestrator/mappings/*.yaml decide which lines are worth showing and what words go with
them. Lines with no rule are still saved raw in the bundle but not shown.
See docs/DEMO_SYSTEM.md section 5."""
from __future__ import annotations
import re
from pathlib import Path
import yaml

MAPPINGS_DIR = Path(__file__).resolve().parents[1] / "mappings"


class Normalizer:
    def __init__(self, rules: list[dict] | None = None):
        if rules is None:
            rules = []
            for f in sorted(MAPPINGS_DIR.glob("*.yaml")):
                rules += yaml.safe_load(f.read_text()) or []
        self.rules = [{**r, "_re": re.compile(r["match"])} for r in rules]

    def to_event(self, rec: dict) -> dict | None:
        """rec: {probe, ref, text, ...}. Returns trace-event fields or None if unmapped."""
        for r in self.rules:
            if r["probe"] != rec["probe"]:
                continue
            m = r["_re"].search(rec.get("text", ""))
            if not m:
                continue
            args = {f"g{i}": g for i, g in enumerate(m.groups(), 1)}
            args.update(text=rec.get("text", ""), ref=rec["ref"])
            ev = {k: (v.format(**args) if isinstance(v, str) else v) for k, v in r["event"].items()}
            ev["from"] = ev.pop("from_", ev.get("from"))
            ev["source"] = {"probe": rec["probe"], "ref": rec["ref"]}
            ev.setdefault("status", "ok")
            ev.setdefault("result", args["text"][:200])
            return ev
        return None
