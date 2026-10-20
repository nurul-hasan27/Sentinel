"""runner.py — run a story against a bench and write the run bundle.
Plain English: takes a checked story, runs each block in order, records every hop and
saves everything under runs/<run_id>/ so the run can be replayed later.
See docs/DEMO_SYSTEM.md sections 3 and 6."""
from __future__ import annotations
import asyncio, importlib.util, json, platform, subprocess, sys, time
from datetime import datetime, timezone
from pathlib import Path
from typing import Awaitable, Callable
import yaml
from .blocks import ROOT, Manifest, load_all
from .events import Emitter
from .render import CastWriter
from .sdk import Assertion, Block, Context
from . import story as story_mod


def load_impl(m: Manifest) -> Block:
    py = m.path.with_name("block.py")
    if not py.exists():
        raise FileNotFoundError(f"{m.id}: block.py missing next to block.yaml")
    spec = importlib.util.spec_from_file_location(f"sentinel_block_{m.id.replace('/', '_')}", py)
    mod = importlib.util.module_from_spec(spec); spec.loader.exec_module(mod)
    return mod.Impl()


def _git(*args: str) -> str:
    try:
        return subprocess.run(["git", "-C", str(ROOT), *args], capture_output=True, text=True, timeout=10).stdout.strip()
    except Exception:
        return ""


def env_info(bench) -> dict:
    return {
        "sentinel_git_sha": _git("rev-parse", "HEAD"), "sentinel_git_dirty": bool(_git("status", "--porcelain", "--", ".", ":!evidence")),
        "python": sys.version.split()[0], "host": platform.platform(), "machine": platform.machine(),
        "emulated": True, **(bench.env() if hasattr(bench, "env") else {}),
    }


def evaluate(ex: dict, outputs: dict) -> Assertion:
    key, val = ex["key"], outputs.get(ex["key"])
    if "equals" in ex: ok, want = val == ex["equals"], f"== {ex['equals']!r}"
    elif "contains" in ex: ok, want = (ex["contains"] in val) if val is not None else False, f"contains {ex['contains']!r}"
    else: ok, want = (val is not None and val >= ex["gte"]), f">= {ex['gte']!r}"
    return Assertion(f"expect {key} {want}", ok, f"got {val!r}")


async def run_story(path: Path | str, bench, *, overrides: dict | None = None, runs_dir: Path | None = None,
                    step_hook: Callable[[int, dict], Awaitable[None]] | None = None,
                    run_id: str | None = None, on_event: Callable[[dict], None] | None = None,
                    catalogue: dict | None = None) -> Path:
    catalogue = catalogue if catalogue is not None else load_all()
    story = story_mod.load(path, overrides, catalogue)
    run_id = run_id or datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%S") + "-" + story["story"]
    run_dir = (runs_dir or ROOT / "runs") / run_id
    em = Emitter(run_dir, story["story"], run_id, live=True)
    if on_event: em.listeners.append(on_event)
    cast = CastWriter(run_dir / "terminal.cast"); em.listeners.append(cast)
    (run_dir / "story.resolved.yaml").write_text(yaml.safe_dump(story, sort_keys=False))
    (run_dir / "env.json").write_text(json.dumps(env_info(bench), indent=2))
    caps: set[str] = set()
    results: list[dict] = []
    ok_all = True
    if hasattr(bench, "attach"): await bench.attach(em, run_dir)
    try:
        async def exec_block(i, step, label=None):
            """Run one block step; returns (ok, result record). Used for sequential and parallel steps."""
            m = catalogue[step["use"]]; impl = load_impl(m)
            ctx = Context(em, bench, story["vars"], run_dir, caps, m.id, m.data["plane"])
            params = step["with"]
            em.emit(plane=m.data["plane"], block_id=m.id, **{"from": "operator", "to": m.data["nodes"][0] if m.data["nodes"] else "operator"},
                    kind="send", title_plain=m.data["title_plain"], result=f"step {i} started", status="ok",
                    source={"probe": "orchestrator", "ref": f"step:{i}"}, plain=m.data["summary_plain"],
                    detail_eng=m.data["summary_eng"], analogy=m.data["analogy"])
            assertions: list[Assertion] = []
            try:
                await impl.setup(ctx, params)
                ctx.outputs = await impl.run(ctx, params) or {}
                assertions += await impl.verify(ctx, params)
                assertions += [evaluate(ex, ctx.outputs) for ex in step.get("expect") or []]
            except Exception as e:  # a block failure is a result, not a crash
                assertions.append(Assertion("block ran", False, f"{type(e).__name__}: {e}"))
            finally:
                try: await impl.teardown(ctx, params)
                except Exception as e: assertions.append(Assertion("teardown", False, str(e)))
            step_ok = all(a.ok for a in assertions)
            if step_ok: caps.update(m.data["provides"])
            em.emit(plane=m.data["plane"], block_id=m.id, **{"from": m.data["nodes"][0] if m.data["nodes"] else "operator", "to": "operator"},
                    kind="result" if step_ok else "error", title_plain=m.data["title_plain"],
                    result="passed" if step_ok else "; ".join(a.detail or a.name for a in assertions if not a.ok),
                    status="ok" if step_ok else "fail", source={"probe": "orchestrator", "ref": f"step:{i}"},
                    metrics={"outputs": {k: v for k, v in ctx.outputs.items() if isinstance(v, (int, float, str, bool))}})
            return step_ok, {"step": label or i, "block": m.id, "ok": step_ok,
                             "assertions": [a.__dict__ for a in assertions], "outputs": _jsonable(ctx.outputs)}

        for i, step in enumerate(story["steps"], 1):
            if step_hook: await step_hook(i, step)
            if "pause" in step:
                em.emit(plane="core", block_id="core/pause", **{"from": "operator", "to": "operator"}, kind="process",
                        title_plain="Presenter pause", result=step["pause"], status="ok",
                        source={"probe": "orchestrator", "ref": f"step:{i}"}, plain=step["pause"])
                continue
            if "wait_until" in step:
                w = step["wait_until"]; timeout = float(w.get("timeout_s", 30)); needle = w["contains"].lower(); probe = w.get("probe")
                start_seq = em.seq
                def matches(e):
                    return needle in (e["result"] + " " + e["title_plain"] + " " + e.get("detail_eng", "")).lower() and (not probe or e["source"]["probe"] == probe) and e["source"]["probe"] != "orchestrator"
                t_end = time.monotonic() + timeout
                while time.monotonic() < t_end and not any(matches(e) for e in em.events[:] if e["seq"] >= 0):
                    await asyncio.sleep(0.2)
                found = any(matches(e) for e in em.events)
                em.emit(plane="core", block_id="core/wait-until", **{"from": "operator", "to": "operator"}, kind="result" if found else "error",
                        title_plain="Waited for a real event", result=f"saw '{w['contains']}'" if found else f"timed out after {timeout:g}s waiting for '{w['contains']}'",
                        status="ok" if found else "fail", source={"probe": "orchestrator", "ref": f"step:{i}"})
                results.append({"step": i, "block": "wait_until", "ok": found, "assertions": [], "outputs": {}})
                ok_all &= found
                if not found: break
                continue
            if "parallel" in step:
                async def delayed(j, sub):
                    await asyncio.sleep(float(sub.get("after_s", 0)))
                    return await exec_block(i, sub, label=f"{i}.{j}")
                outs = await asyncio.gather(*(delayed(j, sub) for j, sub in enumerate(step["parallel"], 1)))
                for ok, rec in outs:
                    results.append(rec); ok_all &= ok
                if not all(ok for ok, _ in outs): break
                continue
            ok, rec = await exec_block(i, step)
            results.append(rec); ok_all &= ok
            if not ok: break
    finally:
        (run_dir / "env.json").write_text(json.dumps(env_info(bench), indent=2))  # again: BMC clock offset is known now
        if hasattr(bench, "detach"): await bench.detach()
        em.close(); cast.close()
    (run_dir / "result.json").write_text(json.dumps({"run_id": run_id, "story": story["story"], "ok": ok_all, "steps": results}, indent=2, default=str))
    (run_dir / "summary.md").write_text(summarise(em.events, ok_all))
    return run_dir


def _jsonable(d: dict) -> dict:
    return json.loads(json.dumps(d, default=str))


def summarise(events: list[dict], ok: bool) -> str:
    lines = [f"# Run {events[0]['run_id'] if events else '?'} — {'PASSED' if ok else 'FAILED'}", "",
             "Emulated BMC, not real hardware. Every line below is an event recorded in trace.jsonl.", ""]
    for e in events:
        lines.append(f"- [{e['t_ms']} ms] **{e['title_plain']}** ({e['source']['probe']}): {e['result']}")
    return "\n".join(lines) + "\n"
