import json, textwrap
from pathlib import Path
from sentinel.blocks import load_all
from sentinel.runner import run_story
from sentinel.trace import validate_run

M = """
id: system/{n}
version: 1
plane: system
kind: system
status: built
features: [C1]
title_plain: Test {n}
summary_plain: plain
analogy: an analogy
summary_eng: eng
params: {{}}
outputs: [value]
requires: {req}
provides: {prov}
nodes: [qemu-host]
probes: [emulator]
"""
IMPL = "from sentinel.sdk import Block\nclass Impl(Block):\n    async def run(self, ctx, p):\n        ctx.emit(title_plain='doing it', result='ok')\n        return {{'value': {v}}}\n"

def make(tmp_path, n, req, prov, v):
    d = tmp_path / "blocks" / "system" / n; d.mkdir(parents=True)
    (d / "block.yaml").write_text(M.format(n=n, req=req, prov=prov))
    (d / "block.py").write_text(IMPL.format(v=v))

class FakeBench: pass

async def test_run_pass_and_bundle(tmp_path):
    make(tmp_path, "a", "[]", "[x]", 5)
    cat = load_all(tmp_path)
    s = tmp_path / "s.yaml"; s.write_text("story: t\ntitle: T\nsteps:\n  - use: system/a\n    expect: [{key: value, gte: 5}]\n  - pause: talk\n")
    rd = await run_story(s, FakeBench(), runs_dir=tmp_path / "runs", catalogue=cat, run_id="r1")
    res = json.loads((rd / "result.json").read_text())
    assert res["ok"] is True
    for f in ("trace.jsonl", "env.json", "story.resolved.yaml", "result.json", "summary.md"):
        assert (rd / f).exists()
    assert validate_run(rd / "trace.jsonl") == []

async def test_failed_expectation_stops_run(tmp_path):
    make(tmp_path, "a", "[]", "[x]", 1)
    cat = load_all(tmp_path)
    s = tmp_path / "s.yaml"; s.write_text("story: t\ntitle: T\nsteps:\n  - use: system/a\n    expect: [{key: value, equals: 2}]\n  - pause: never\n")
    rd = await run_story(s, FakeBench(), runs_dir=tmp_path / "runs", catalogue=cat, run_id="r2")
    res = json.loads((rd / "result.json").read_text())
    assert res["ok"] is False and len(res["steps"]) == 1
    last = json.loads((rd / "trace.jsonl").read_text().splitlines()[-1])
    assert last["status"] == "fail" and "got 1" in last["result"]


async def test_replay_equals_live_and_cast(tmp_path, capsys):
    from sentinel.render import print_event
    from sentinel.replay import load_events
    make(tmp_path, "a", "[]", "[x]", 5)
    cat = load_events and load_all(tmp_path)
    s = tmp_path / "s.yaml"; s.write_text("story: t\ntitle: T\nsteps:\n  - use: system/a\n  - pause: hi\n")
    rd = await run_story(s, FakeBench(), runs_dir=tmp_path / "runs", catalogue=cat, run_id="r3",
                         on_event=lambda e: print_event(e, eng=True))
    live = capsys.readouterr().out
    for e in load_events(rd): print_event(e, eng=True)
    replay = capsys.readouterr().out
    assert live == replay and live
    cast = (rd / "terminal.cast").read_text().splitlines()
    assert json.loads(cast[0])["version"] == 3 and json.loads(cast[1])[1] == "o"


def test_emitter_refuses_missing_probe_and_sample_in_live(tmp_path):
    import pytest
    from sentinel.events import Emitter, EmitError
    em = Emitter(tmp_path, "s", "r", live=True)
    base = dict(plane="system", block_id="system/x", title_plain="t", result="r", status="ok", kind="process", source={"probe": "orchestrator", "ref": "x"}, **{"from": "a", "to": "b"})
    with pytest.raises(EmitError, match="source"):
        em.emit(**{k: v for k, v in base.items() if k != "source"})
    with pytest.raises(EmitError, match="sample"):
        em.emit(sample=True, **base)
    assert em.emit(**base)["seq"] == 0   # a rejected event never consumes a sequence number


async def test_wait_until_found_and_timeout(tmp_path):
    make(tmp_path, "a", "[]", "[x]", 5)
    cat = load_all(tmp_path)
    class Bench:
        async def attach(self, em, run_dir):
            self.em = em
        async def detach(self): pass
    # a probe-sourced event appears 0.3 s after the wait begins
    import asyncio
    b = Bench()
    s = tmp_path / "s.yaml"; s.write_text("story: t\ntitle: T\nsteps:\n  - wait_until: {contains: hello probe, timeout_s: 3}\n")
    async def emit_later():
        await asyncio.sleep(0.3)
        b.em.emit(plane="system", block_id="x/y", title_plain="from a probe", result="hello probe line", status="ok", kind="process",
                  source={"probe": "journal", "ref": "j:1"}, **{"from": "a", "to": "b"})
    t = asyncio.create_task(emit_later())
    rd = await run_story(s, b, runs_dir=tmp_path / "runs", catalogue=cat, run_id="w1")
    await t
    assert json.loads((rd / "result.json").read_text())["ok"] is True
    s.write_text("story: t\ntitle: T\nsteps:\n  - wait_until: {contains: never appears, timeout_s: 0.5}\n")
    rd = await run_story(s, Bench(), runs_dir=tmp_path / "runs", catalogue=cat, run_id="w2")
    r = json.loads((rd / "result.json").read_text()); assert r["ok"] is False
    assert "timed out" in json.loads((rd / "trace.jsonl").read_text().splitlines()[-1])["result"]

def test_wait_until_shape_rejected(tmp_path):
    import pytest
    from sentinel import story as S
    cat = load_all(tmp_path)
    p = tmp_path / "s.yaml"; p.write_text("story: t\ntitle: T\nsteps:\n  - wait_until: {bogus: 1}\n")
    with pytest.raises(S.StoryError, match="wait_until"):
        S.load(p, None, cat)


async def test_parallel_steps_run_concurrently_and_provides_apply_after(tmp_path):
    import time
    for n in ("a", "b"):
        d = tmp_path / "blocks" / "system" / n; d.mkdir(parents=True)
        (d / "block.yaml").write_text(M.format(n=n, req="[]", prov=f"[{n}.done]"))
        (d / "block.py").write_text("import asyncio\nfrom sentinel.sdk import Block\nclass Impl(Block):\n    async def run(self, ctx, p):\n        await asyncio.sleep(0.3)\n        return {'value': 1}\n")
    cat = load_all(tmp_path)
    s = tmp_path / "s.yaml"
    s.write_text("story: t\ntitle: T\nsteps:\n  - parallel:\n      - use: system/a\n      - use: system/b\n        after_s: 0.1\n  - use: system/a\n")
    t0 = time.monotonic()
    rd = await run_story(s, FakeBench(), runs_dir=tmp_path / "runs", catalogue=cat, run_id="p1")
    assert json.loads((rd / "result.json").read_text())["ok"] is True
    assert time.monotonic() - t0 < 0.3 + 0.1 + 0.3 + 0.25            # a and b overlapped (serial would be 0.9+)

def test_parallel_substep_requires_checked_against_snapshot(tmp_path):
    import pytest
    from sentinel import story as S
    d = tmp_path / "blocks" / "system"
    for n, req, prov in (("a", "[]", "[x]"), ("b", "[x]", "[y]")):
        (d / n).mkdir(parents=True)
        (d / n / "block.yaml").write_text(M.format(n=n, req=req, prov=prov)); (d / n / "block.py").write_text("")
    cat = load_all(tmp_path)
    p = tmp_path / "s.yaml"
    p.write_text("story: t\ntitle: T\nsteps:\n  - parallel:\n      - use: system/a\n      - use: system/b\n")
    with pytest.raises(S.StoryError, match="needs"):                    # b cannot rely on a running at the same moment
        S.load(p, None, cat)
