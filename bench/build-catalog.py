#!/usr/bin/env python3
"""build-catalog.py — write the P10 catalog (JSON) for the user interface. Plain English: one folder of small, regular files that describe everything
the interface needs to show: stories, blocks, features, diagram nodes, images, runs and which run proves which story. Built only from the story
files, block manifests, docs/nodes.yaml, the image manifests and the run records under evidence/P10. A story that was not rerun on p10 is listed
as `carried` with its reason and the newest older evidence (never as a p10 run). Output: evidence/P10/index/*.json. Usage: build-catalog.py"""
import json, re
from pathlib import Path
import yaml

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "evidence/P10/index"
OUT.mkdir(parents=True, exist_ok=True)


def dump(name, obj):
    (OUT / name).write_text(json.dumps(obj, indent=1, sort_keys=True, ensure_ascii=False) + "\n")


blocks = {}
for f in sorted((ROOT / "blocks").glob("*/*/block.yaml")):
    d = yaml.safe_load(f.read_text())
    if d and d.get("id"):
        blocks[d["id"]] = {k: d.get(k) for k in ("id", "plane", "kind", "status", "version", "features", "title_plain", "summary_plain", "analogy", "summary_eng",
                                                 "params", "outputs", "requires", "provides", "nodes", "probes", "reuse")}
        blocks[d["id"]]["readme"] = str(f.parent.relative_to(ROOT) / "README.md") if (f.parent / "README.md").exists() else None
        blocks[d["id"]]["used_by"] = []

live = {}
_lp = ROOT / "evidence/P10/live/results.jsonl"
if _lp.exists():
    for _l in _lp.read_text().splitlines():
        if _l.strip():
            _d = json.loads(_l); live[_d["story"]] = _d      # the last line per story wins
rerun = yaml.safe_load((ROOT / "docs/phases/P10-final-image-and-live-bench/RERUN-SET.yaml").read_text())
in_default = {re.sub(r"\s.*", "", s) for s in rerun["default"]}
in_hard = {s.split("@")[0] for s in rerun["hardened"]}
carried = set(rerun["carried"])

# runs from the p10 records
runs, by_story = [], {}
for rec in sorted((ROOT / "evidence/P10/runs").rglob("record.json")):
    r = json.loads(rec.read_text())
    row = {"run_id": r["run"]["id"], "story": r["run"]["story"], "ok": r["run"]["ok"], "attempt": r["run"]["attempt"], "image": r["run"]["image"],
           "git": r["run"]["git"], "duration_s": r["run"]["duration_s"], "failed_step": r["run"]["failed_step"], "started": r["run"]["started"],
           "dir": str(rec.parent.relative_to(ROOT)), "record": str(rec.relative_to(ROOT))}
    runs.append(row); by_story.setdefault(r["run"]["story"], []).append(row)
dump("runs.json", runs)

# older evidence (newest bundle per story, any phase) for carried stories
old = {}
for res in (ROOT / "evidence").rglob("result.json"):
    if "/P10/" in str(res):
        continue
    try:
        r = json.loads(res.read_text())
    except Exception:
        continue
    s = r.get("story")
    if s and r.get("run_id") and (s not in old or r["run_id"] > old[s]["run_id"]):
        env = res.parent / "env.json"
        sha = json.loads(env.read_text()).get("image_sha256") if env.exists() else None
        old[s] = {"run_id": r["run_id"], "ok": bool(r.get("ok")), "dir": str(res.parent.relative_to(ROOT)), "image_sha256": sha}

stories = []
for f in sorted((ROOT / "stories").glob("*.yaml")):
    d = yaml.safe_load(f.read_text())
    sid = d.get("story") or f.stem
    used = []
    def walk(steps):
        for s in steps or []:
            if "use" in s: used.append(s["use"])
            if "parallel" in s: walk(s["parallel"])
    walk(d.get("steps"))
    for b in set(used):
        if b in blocks: blocks[b]["used_by"].append(sid)
    planes = sorted({blocks[b]["plane"] for b in used if b in blocks and blocks[b].get("plane")})
    feats = sorted({x for b in used if b in blocks for x in (blocks[b].get("features") or [])})
    status = "rerun-p10" if (sid in in_default or sid in in_hard) else ("carried" if sid in carried else "unlisted")
    p10 = by_story.get(sid, [])
    lv = live.get(f.name)
    stories.append({"id": sid, "file": f"stories/{f.name}", "title": d.get("title"), "audience_note": d.get("audience_note"), "vars": d.get("vars") or {},
                    "blocks": sorted(set(used)), "planes": planes, "features": feats, "has_hardened_form": "hardened" in sid,
                    "evidence_status": status,
                    "reason": ("outcome could change in p10: touches the ledger/Coordinator, the exporter, a flagship or a plane canary" if status == "rerun-p10"
                               else "not rerun on p10 (PLAN Amendment 1). Evidence is from an older image (s17). Some Coordinator/ledger code changed in p10; that path is covered by the rerun stories, not by this one" if status == "carried" else ""),
                    "p10_runs": [{"run_id": x["run_id"], "ok": x["ok"], "attempt": x["attempt"], "image": x["image"]["name"]} for x in p10],
                    "live_ready": bool(lv and lv.get("ok")), "live_checked": lv is not None, "live_note": (None if lv is None else ("ran live on the cloud VM" if lv.get("ok") else "replay only: did not run on the cloud VM (" + str(lv.get("error") or "a block failed; the VM lacks some emulator tools") + ")")),
                    "p10_ok": bool(p10) and any(x["ok"] for x in p10), "older_evidence": old.get(sid)})
dump("stories.json", stories)
dump("blocks.json", sorted(blocks.values(), key=lambda b: b["id"]))
nodes = yaml.safe_load((ROOT / "docs/nodes.yaml").read_text())
dump("nodes.json", [{"id": k, **v} for k, v in nodes.items() if isinstance(v, dict)])
feats = {}
for b in blocks.values():
    for x in b.get("features") or []:
        feats.setdefault(x, {"id": x, "blocks": [], "stories": set()})["blocks"].append(b["id"])
        feats[x]["stories"].update(b["used_by"])
dump("features.json", [{**v, "stories": sorted(v["stories"])} for _, v in sorted(feats.items())])
imgs = [json.loads(p.read_text()) for p in sorted((ROOT / "evidence/P10/images").glob("*/manifest.json"))]
dump("images.json", imgs)
dump("evidence-map.json", {s["id"]: {"status": s["evidence_status"], "p10_run_ids": [x["run_id"] for x in s["p10_runs"] if x["ok"]],
                                     "older_run_id": (s["older_evidence"] or {}).get("run_id")} for s in stories})
print(f"catalog: {len(stories)} stories, {len(blocks)} blocks, {len(feats)} features, {len(runs)} p10 runs, {len(imgs)} images")
