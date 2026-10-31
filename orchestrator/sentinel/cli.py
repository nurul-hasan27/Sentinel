"""cli.py — the `sentinel` command.
Plain English: list blocks, check a story, run it, replay a saved run, validate a run.
See docs/DEMO_SYSTEM.md section 3."""
from __future__ import annotations
import argparse, asyncio, json, sys
from pathlib import Path
from .blocks import load_all, ROOT
from . import story as story_mod
from .trace import validate_run
from .replay import load_events


def cmd_blocks(a):
    cat = load_all()
    for bid, m in cat.items():
        d = m.data
        if a.plane and d["plane"] != a.plane: continue
        print(f"{bid:28} {d['status']:9} {d['kind']:9} {d['title_plain']}")
    return 0


def cmd_validate(a):
    try:
        s = story_mod.load(a.story, _sets(a.set))
    except (story_mod.StoryError, ValueError) as e:
        print(f"INVALID: {e}"); return 1
    print(f"OK: {s['story']} — {len(s['steps'])} steps")
    return 0


def cmd_validate_run(a):
    probs = validate_run(Path(a.run) / "trace.jsonl" if Path(a.run).is_dir() else a.run, live=not a.replay)
    for p in probs: print(p)
    print("VALID" if not probs else f"{len(probs)} problem(s)")
    return 1 if probs else 0


def _sets(items):
    out = {}
    for it in items or []:
        k, _, v = it.partition("=")
        if v.isdigit(): out[k] = int(v)
        else:
            try: out[k] = float(v)
            except ValueError: out[k] = {"true": True, "false": False}.get(v.lower(), v)
    return out


def cmd_run(a):
    from .runner import run_story
    from .bench import LocalBench
    from .render import print_event

    async def step_hook(i, step):
        if a.speed and not a.step:      # presenter pacing: a pause before each step, so a fast story can be followed; 1 = 2 s, 2 = 1 s. The pause is before the step, so no timer inside a block is stretched
            await asyncio.sleep(2.0 / a.speed)
        if a.step:
            label = step.get("use") or ("pause: " + step["pause"])
            await asyncio.get_running_loop().run_in_executor(None, input, f"\n-- next: step {i} ({label}) — press Enter --")
    rd = asyncio.run(run_story(a.story, LocalBench(), overrides=_sets(a.set), step_hook=step_hook,
                               on_event=lambda e: print_event(e, eng=a.eng)))
    res = json.loads((rd / "result.json").read_text())
    print(f"\nRUN {'PASSED' if res['ok'] else 'FAILED'} — bundle: {rd}")
    return 0 if res["ok"] else 2


def cmd_replay(a):
    from .render import print_event
    p = Path(a.run)
    trace = (p / "trace.jsonl") if p.is_dir() else p
    print(f"REPLAY of {p} (recorded run, not live)")
    import time
    for e in load_events(trace):
        print_event(e, eng=a.eng)
        if a.speed: time.sleep(0.1 / a.speed)
    return 0


def cmd_tui(a):
    from .tui import SentinelApp, live_feeder, replay_feeder
    if a.replay:
        SentinelApp("replay", replay_feeder(a.target, a.delay), a.target).run()
    else:
        SentinelApp("live", live_feeder(a.target, _sets(a.set)), step_mode=a.step).run()
    return 0


def cmd_corim(a):
    from . import corim
    if a.action == "keys":
        print(json.dumps(corim.init_keys(), indent=1)); return 0
    if a.action == "create":      # device maker: measurements.json {"1": "<hex>", ...} -> signed CoRIM
        m = {int(k): v for k, v in json.loads(Path(a.input).read_text()).items()}
        print(corim.create_corim(m, Path(a.output))); return 0
    if a.action == "compile":     # operator: signed CoRIM -> signed reference values for the BMC
        b = corim.compile_refvals(Path(a.input), Path(a.output))
        print(f"wrote {a.output}: {len(b['measurements'])} reference values, source {b['source'][:24]}…"); return 0


def cmd_serve(a):
    import os, uvicorn
    if a.host not in ("127.0.0.1", "localhost", "::1") and not os.environ.get("SENTINEL_DEMO_USERS"):
        print("refusing to listen beyond localhost without a login: set SENTINEL_DEMO_USERS (see docs/DEMO-LIVE-SERVER.md)", file=sys.stderr); return 2
    uvicorn.run("sentinel.server:create_demo_app", factory=True, host=a.host, port=a.port, log_level="warning")
    return 0


def main(argv=None):
    ap = argparse.ArgumentParser(prog="sentinel")
    sub = ap.add_subparsers(dest="cmd", required=True)
    b = sub.add_parser("blocks"); b.add_argument("--plane"); b.set_defaults(fn=cmd_blocks)
    v = sub.add_parser("validate"); v.add_argument("story"); v.add_argument("--set", action="append"); v.set_defaults(fn=cmd_validate)
    vr = sub.add_parser("validate-run"); vr.add_argument("run"); vr.add_argument("--replay", action="store_true"); vr.set_defaults(fn=cmd_validate_run)
    r = sub.add_parser("run"); r.add_argument("story"); r.add_argument("--set", action="append")
    r.add_argument("--step", action="store_true")
    r.add_argument("--speed", type=float, default=0, help="presenter pacing: wait 2/SPEED seconds before each step (0 = no waiting)")
    r.add_argument("--eng", action="store_true", help="show engineering lines"); r.set_defaults(fn=cmd_run)
    rp = sub.add_parser("replay"); rp.add_argument("run"); rp.add_argument("--eng", action="store_true"); rp.add_argument("--speed", type=float, default=0, help="0 = instant; 1 = about 10 events/s"); rp.set_defaults(fn=cmd_replay)
    t = sub.add_parser("tui"); t.add_argument("target", help="story.yaml (live) or run dir (with --replay)")
    t.add_argument("--replay", action="store_true"); t.add_argument("--set", action="append")
    t.add_argument("--step", action="store_true"); t.add_argument("--delay", type=float, default=0.15); t.set_defaults(fn=cmd_tui)
    co = sub.add_parser("corim", help="reference values: create / compile a CoRIM (needs bench/.cache/go/bin/cocli)")
    co.add_argument("action", choices=["keys", "create", "compile"]); co.add_argument("input", nargs="?"); co.add_argument("output", nargs="?"); co.set_defaults(fn=cmd_corim)
    sv = sub.add_parser("serve", help="web console API on localhost"); sv.add_argument("--port", type=int, default=8765); sv.add_argument("--host", default="127.0.0.1"); sv.set_defaults(fn=cmd_serve)
    a = ap.parse_args(argv)
    return a.fn(a)


if __name__ == "__main__":
    sys.exit(main())
