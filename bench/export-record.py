#!/usr/bin/env python3
"""export-record.py — turn one raw run bundle into an organised, UI-ready record (P10).

Plain English: a run folder holds many raw files. This script reads them and writes `record.json` (the run as steps with a plain
sentence and an engineering sentence each, the events, the diagram nodes and edges, the numbers) and a `logs/` folder (the BMC
journal split per service, plus a plain and an engineering summary). Nothing is invented: every field comes from a file in the same
folder, the story file and the block manifests. `bench/check-records.py` recomputes it and fails on any difference.

Usage: export-record.py <bundle-dir> [--story-file stories/x.yaml] [--attempt N] [--image-name NAME] [--check]
Block README / data guide: docs/DATA-GUIDE-v2.md · ADR: docs/adr/0057-run-record-and-catalog.md
"""
import argparse, hashlib, json, re, sys
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parent.parent
SCHEMA = "sentinel.record/v1"
LABEL = "emulated, not real hardware"


def jl(path):
    if not path.exists():
        return []
    out = []
    for line in path.read_text().splitlines():
        line = line.strip()
        if line:
            try:
                out.append(json.loads(line))
            except ValueError:
                pass
    return out


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def load_blocks():
    m = {}
    for f in (ROOT / "blocks").glob("*/*/block.yaml"):
        try:
            d = yaml.safe_load(f.read_text())
        except Exception:
            continue
        if d and d.get("id"):
            m[d["id"]] = d
    return m


def load_nodes():
    d = yaml.safe_load((ROOT / "docs/nodes.yaml").read_text()) or {}
    return {k: v for k, v in d.items() if isinstance(v, dict)}


def story_steps(story):
    """Flat list of story steps in order, numbered the way the runner numbers them (a pause is a step)."""
    out, n = [], 0

    def add(s, parallel_of=None):
        nonlocal n
        n += 1
        if "pause" in s:
            out.append({"n": n, "kind": "pause", "text": s["pause"]})
        elif "parallel" in s:
            out.append({"n": n, "kind": "parallel", "count": len(s["parallel"])})
            for sub in s["parallel"]:
                add(sub, n)
        else:
            out.append({"n": n, "kind": "block", "block": s.get("use"), "with": s.get("with") or {}, "expect": s.get("expect") or [],
                        **({"after_s": s["after_s"]} if "after_s" in s else {}), **({"parallel_of": parallel_of} if parallel_of else {})})

    for s in story.get("steps") or []:
        add(s)
    return out


def unit_of(e):
    r = e.get("raw") or {}
    u = r.get("_SYSTEMD_UNIT") or r.get("SYSLOG_IDENTIFIER") or "unknown"
    return re.sub(r"[^A-Za-z0-9_.@-]+", "_", u)[:80]


def export(bundle, story_file=None, attempt=1, image_name=None):
    b = Path(bundle)
    result = json.loads((b / "result.json").read_text())
    env = json.loads((b / "env.json").read_text()) if (b / "env.json").exists() else {}
    trace = jl(b / "trace.jsonl")
    blocks, nodes_doc = load_blocks(), load_nodes()
    sid = result.get("story") or (trace[0]["scenario_id"] if trace else b.name)
    sf = Path(story_file) if story_file else ROOT / "stories" / f"{sid}.yaml"
    story = yaml.safe_load(sf.read_text()) if sf.exists() else {}
    sstep = story_steps(story)

    # --- events, assigned to the step that was open when they happened
    cur, events, bounds = 0, [], {}
    for e in trace:
        ref = (e.get("source") or {}).get("ref") or ""
        m = re.fullmatch(r"step:(\d+)", ref)
        if m:
            cur = int(m.group(1))
            bounds.setdefault(cur, {"t0": e["t_ms"], "seq0": e["seq"]})
            bounds[cur]["t1"], bounds[cur]["seq1"] = e["t_ms"], e["seq"]
        ev = {"seq": e["seq"], "t_ms": e["t_ms"], "step": cur, "plane": e.get("plane"), "block_id": e.get("block_id"), "kind": e.get("kind"),
              "status": e.get("status"), "from": e.get("from"), "to": e.get("to"), "title_plain": e.get("title_plain"), "plain": e.get("plain"),
              "detail_eng": e.get("detail_eng"), "result": e.get("result"), "source": e.get("source")}
        if e.get("metrics"):
            ev["metrics"] = e["metrics"]
        if e.get("fields"):
            ev["fields"] = e["fields"]
        if e.get("sample"):
            ev["sample"] = True
        if e.get("bytes_hex"):
            ev["has_bytes"] = True
        events.append(ev)

    # --- steps: story + block manifest + result + events
    rsteps = {s["step"]: s for s in result.get("steps", [])}
    steps = []
    for s in sstep:
        n = s["n"]
        r = rsteps.get(n, {})
        evs = [x for x in events if x["step"] == n]
        bk = blocks.get(s.get("block") or "", {})
        nodes = sorted({x for ev in evs for x in (ev["from"], ev["to"]) if x} | set(bk.get("nodes") or []))
        row = {"n": n, "kind": s["kind"], "block_id": s.get("block"), "plane": bk.get("plane"), "status": bk.get("status"),
               "title_plain": bk.get("title_plain"), "summary_plain": bk.get("summary_plain"), "analogy": bk.get("analogy"),
               "summary_eng": bk.get("summary_eng"), "with": s.get("with"), "ok": r.get("ok") if r else None,
               "assertions": r.get("assertions", []), "outputs": r.get("outputs", {}), "nodes": nodes, "probes": bk.get("probes") or [],
               "features": bk.get("features") or [], "event_seqs": [x["seq"] for x in evs]}
        if s["kind"] == "pause":
            row["pause_text"] = s["text"]
        if n in bounds:
            row["t_start_ms"], row["t_end_ms"] = bounds[n]["t0"], bounds[n]["t1"]
        steps.append(row)

    # --- flow: nodes and edges for the diagram
    edges = {}
    for ev in events:
        if ev["from"] and ev["to"]:
            k = (ev["from"], ev["to"])
            ed = edges.setdefault(k, {"from": k[0], "to": k[1], "count": 0, "first_seq": ev["seq"], "steps": set()})
            ed["count"] += 1
            ed["steps"].add(ev["step"])
    used = sorted({x for k in edges for x in k} | {n for s in steps for n in s["nodes"]})
    flow = {"nodes": [{"id": i, **{k: nodes_doc.get(i, {}).get(k) for k in ("label", "plane", "where", "icon")}} for i in used],
            "edges": [{**e, "steps": sorted(e["steps"])} for e in sorted(edges.values(), key=lambda e: e["first_seq"])]}

    failed = next((s for s in result.get("steps", []) if not s.get("ok")), None)
    ts = [e.get("ts") for e in trace if e.get("ts")]
    files = sorted(p.name for p in b.iterdir() if p.is_file() and p.name not in ("record.json",))
    rec = {
        "schema": SCHEMA, "label": LABEL,
        "run": {"id": result.get("run_id") or b.name, "story": sid, "title": story.get("title"), "audience_note": story.get("audience_note"),
                "ok": bool(result.get("ok")), "failed_step": failed["step"] if failed else None, "error": result.get("error"),
                "started": ts[0] if ts else None, "ended": ts[-1] if ts else None, "duration_s": round((trace[-1]["t_ms"] if trace else 0) / 1000, 1),
                "attempt": attempt, "emulated": True,
                "image": {"name": image_name or None, "sha256": env.get("image_sha256"), "note": env.get("image_note")},
                "git": {"sha": env.get("sentinel_git_sha"), "dirty": env.get("sentinel_git_dirty")},
                "host": env.get("host"), "qemu": env.get("qemu")},
        "story": {"id": sid, "file": f"stories/{sid}.yaml", "sha256": sha(sf) if sf.exists() else None, "vars": story.get("vars") or {}, "steps": sstep},
        "steps": steps, "events": events, "flow": flow,
        "metrics": [{"seq": ev["seq"], "step": ev["step"], "block_id": ev["block_id"], "metrics": ev["metrics"]} for ev in events if ev.get("metrics")],
        "files": {"raw": files, "logs": ["logs/summary.plain.md", "logs/summary.engineering.md", "logs/journal-by-unit/"]},
    }
    return rec, jl(b / "journal.jsonl")


def write_logs(b, rec, journal):
    L = b / "logs"
    (L / "journal-by-unit").mkdir(parents=True, exist_ok=True)
    by = {}
    for e in journal:
        by.setdefault(unit_of(e), []).append(e.get("text") or "")
    for u, lines in sorted(by.items()):
        (L / "journal-by-unit" / f"{u}.log").write_text("\n".join(lines) + "\n")
    r = rec["run"]
    p = [f"# {r['story']} — {'PASSED' if r['ok'] else 'FAILED'}", "", f"_{LABEL}_", "", r.get("audience_note") or "", ""]
    q = [f"# {r['story']} — engineering view ({'PASSED' if r['ok'] else 'FAILED'})", "", f"image sha256 {r['image']['sha256']} · git {r['git']['sha']} · {LABEL}", ""]
    for s in rec["steps"]:
        st = "n/a" if s["ok"] is None else ("ok" if s["ok"] else "FAILED")
        if s["kind"] == "pause":
            p.append(f"**{s['n']}. (pause)** {s['pause_text']}")
            continue
        p.append(f"**{s['n']}. {s['title_plain'] or s['block_id']}** [{st}] {s['summary_plain'] or ''}")
        q.append(f"## {s['n']}. {s['block_id']} [{st}]")
        q.append(s["summary_eng"] or "")
        for a in s["assertions"]:
            q.append(f"- {'ok' if a['ok'] else 'FAIL'}: {a['name']} {a.get('detail') or ''}")
        if s["outputs"]:
            q.append("- outputs: " + json.dumps(s["outputs"], sort_keys=True)[:400])
    (L / "summary.plain.md").write_text("\n".join(p) + "\n")
    (L / "summary.engineering.md").write_text("\n".join(q) + "\n")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("bundle")
    ap.add_argument("--story-file")
    ap.add_argument("--attempt", type=int, default=1)
    ap.add_argument("--image-name")
    ap.add_argument("--check", action="store_true", help="recompute and compare with the stored record.json; exit 1 on difference")
    a = ap.parse_args()
    rec, journal = export(a.bundle, a.story_file, a.attempt, a.image_name)
    text = json.dumps(rec, indent=1, sort_keys=True, ensure_ascii=False) + "\n"
    out = Path(a.bundle) / "record.json"
    if a.check:
        ok = out.exists() and out.read_text() == text
        print(("same: " if ok else "DIFFERENT: ") + str(out))
        sys.exit(0 if ok else 1)
    out.write_text(text)
    write_logs(Path(a.bundle), rec, journal)
    print(f"wrote {out} ({len(rec['steps'])} steps, {len(rec['events'])} events)")


if __name__ == "__main__":
    main()
