#!/usr/bin/env python3
"""soak.py — the P09 soak: update and rollback cycles on one emulated BMC for many hours, with a recorder (observe/soak-record).
Plain English: keeps one emulated BMC busy with firmware updates and a bad update that must be rolled back, for hours, while a recorder measures its programs.
Usage: bench/soak.py <image-name> --cycles N [--idle-s S] [--bad-every K] [--out DIR] [--dry-run]
A segment is one story run. If a segment fails, the failure is kept (nothing is hidden) and the next segment starts with the cycles left.
Emulated BMC (QEMU), emulated timing: it cannot show real-hardware wear. See blocks/observe/soak-record/README.md, ADR 0050."""
import argparse, json, os, shutil, subprocess, sys, time
from datetime import datetime, timezone
from pathlib import Path
import yaml

ROOT = Path(__file__).resolve().parent.parent


VERSIONS = ("1.0.0", "1.1.0")      # the two firmware versions the emulated accelerator has signed known-good values for; good cycles alternate between them (a downgrade is forced), because the BMC remembers the version it last saw on the device


def cycle_steps(i: int, bad: bool, idle_s: int, cur: str, fresh: bool = False) -> tuple[list[dict], str]:
    """Steps of one cycle starting with the device at version `cur`; returns the steps and the version the device ends on."""
    other = VERSIONS[1] if cur == VERSIONS[0] else VERSIONS[0]; down = other < cur
    s = [{"pause": f"Cycle {i}: {'a bad firmware that must be rolled back' if bad else 'a good firmware ' + ('downgrade' if down else 'update')} ({cur} -> {other})."}]
    if not fresh:      # the BMC keeps what it learned about a lane until it restarts, so a new device needs an unplug and a graceful BMC restart first (as in bad-night-in-the-rack)
        s += [{"use": "fault/unplug-accelerator"}, {"use": "system/bmc-reboot", "with": {"mode": "graceful"}}]
    s += [{"use": "trust/attach-device", "with": {"identity": "genuine", "firmware": cur, "firmware_xfer": 128}},
          {"use": "trust/attestation-verdict", "with": {"expect_verdict": "trusted"}}]
    if not bad:
        s += [{"use": "lifecycle/stage-update", "with": {"version": other, "force": down, "wait_s": 240, "expect_outcome": "activated"}},
              {"use": "lifecycle/post-update-attest", "with": {"expect": "trusted", "expect_version": other}},
              {"use": "lifecycle/rollback-check", "with": {"expect": "confirmed", "expect_version": other}}]
        end = other
    else:
        s += [{"use": "lifecycle/stage-update", "with": {"version": other, "force": down, "form": "bad-firmware", "wait_s": 240, "expect_outcome": "failed"}},
              {"use": "lifecycle/post-update-attest", "with": {"expect": "quarantine"}},
              {"use": "lifecycle/rollback-check", "with": {"expect": "rolled_back", "expect_version": cur, "expect_hold": "update-rolled-back", "wait_s": 400}},
              {"use": "core/coordinator-decision", "with": {"release_hold": "update-rolled-back", "released_by": "operator", "expect_closed": "update-rolled-back"}},
              {"use": "core/coordinator-decision", "with": {"release_hold": "device-untrusted:1_9", "released_by": "operator", "expect_closed": "device-untrusted:1_9"}}]
        end = cur
    if idle_s: s.append({"use": "observe/soak-record", "with": {"action": "wait", "idle_s": idle_s}})
    return s, end


def segment(name: str, image: str, first: int, n: int, idle_s: int, bad_every: int, interval_s: int, tail_s: int = 0) -> dict:
    steps = [{"use": "system/bmc-boot", "with": {"lanes": "serial", "image": image}},
             {"use": "trust/provision-anchors", "with": {"expect": "provisioned"}},
             {"use": "observe/soak-record", "with": {"action": "start", "interval_s": interval_s}}]
    cur = VERSIONS[0]
    for i in range(first, first + n):
        st, cur = cycle_steps(i, bool(bad_every) and i % bad_every == 0, idle_s, cur, fresh=(i == first))
        steps += st
    if tail_s: steps += [{"pause": "The last cycle is done. The BMC now idles on one boot while the recorder keeps measuring (the long-boot growth check)."}, {"use": "observe/soak-record", "with": {"action": "wait", "idle_s": tail_s}}]
    steps += [{"use": "observe/soak-record", "with": {"action": "stop"}}, {"use": "core/ledger-verify", "with": {"expect": "ok"}}]
    return {"story": name, "title": f"Soak segment ({n} update and rollback cycles)", "audience_note": "One emulated BMC is kept busy with firmware updates and bad updates that must be rolled back, while a recorder measures its programs. EMULATED BMC (QEMU), emulated timing: not real hardware.", "steps": steps}


def main():
    ap = argparse.ArgumentParser(); ap.add_argument("image"); ap.add_argument("--cycles", type=int, required=True); ap.add_argument("--idle-s", type=int, default=300)
    ap.add_argument("--bad-every", type=int, default=4); ap.add_argument("--interval-s", type=int, default=60); ap.add_argument("--tail-h", type=float, default=0.0); ap.add_argument("--out", default=str(ROOT / "evidence/P09/soak"))
    ap.add_argument("--max-segment-failures", type=int, default=3); ap.add_argument("--dry-run", action="store_true"); a = ap.parse_args()
    out = Path(a.out); out.mkdir(parents=True, exist_ok=True); done = 0; seg_n = 0; fails = 0; log = out / "soak-log.txt"
    def note(m):
        with log.open("a") as f: f.write(f"{datetime.now(timezone.utc).strftime('%FT%TZ')} {m}\n")
        print(m, flush=True)
    while done < a.cycles and fails < a.max_segment_failures:
        seg_n += 1; n = a.cycles - done; name = f"soak-segment-{seg_n}"
        path = ROOT / "stories" / f"{name}.yaml"; path.write_text(yaml.safe_dump(segment(name, a.image, done + 1, n, a.idle_s, a.bad_every, a.interval_s, int(a.tail_h * 3600) if done + n >= a.cycles else 0), sort_keys=False))
        if a.dry_run: note(f"dry run: wrote {path} ({n} cycles)"); return 0
        for pat in ("qemu-system-arm", "spdm_responder_emu"): subprocess.run(["pkill", "-f", pat], capture_output=True)      # a failed segment can leave its emulators running; the next one needs the ports and sockets
        time.sleep(3)
        t0 = time.time(); note(f"segment {seg_n}: cycles {done + 1}..{done + n}")
        r = subprocess.run([str(ROOT / ".venv/bin/sentinel"), "run", str(path)], env={**os.environ, "SENTINEL_IMAGE_DEFAULT": a.image}, capture_output=True, text=True)
        (out / f"segment-{seg_n}.out").write_text(r.stdout[-200000:] + r.stderr[-20000:])
        runs = sorted(r for r in (ROOT / "runs").glob(f"*-{name}") if r.stat().st_mtime >= t0)      # only a bundle this segment made: never read an old one
        rd = runs[-1] if runs else None
        if rd is None: note("segment made no run bundle: " + (r.stderr.strip().splitlines() or ["?"])[-1][:300])
        res = json.loads((rd / "result.json").read_text()) if rd and (rd / "result.json").exists() else {"ok": False, "steps": []}
        if rd:
            for f in ("soak.jsonl", "soak-summary.json", "result.json", "env.json", "trace.jsonl"):
                if (rd / f).exists(): shutil.copy(rd / f, out / f"segment-{seg_n}-{f}")
        # cycles completed = those whose last step passed: count the 'cycle' pauses reached before the failure
        completed = n if res["ok"] else max(0, sum(1 for s in res["steps"] if s.get("block") == "trust/attach-device") - 1)
        note(f"segment {seg_n}: {'OK' if res['ok'] else 'FAILED'} after {(time.time() - t0) / 3600:.2f} h, cycles completed {completed}")
        if not res["ok"]:
            fails += 1; bad = [s for s in res["steps"] if not s.get("ok")]; note("failure: " + json.dumps([(b['block'], [x['detail'][:200] for x in b['assertions'] if not x['ok']]) for b in bad])[:600])
        done += max(completed, 0 if not res["ok"] else n)
        if not res["ok"] and completed == 0: done += 0
    note(f"finished: {done} of {a.cycles} cycles in {seg_n} segment(s), {fails} failed segment(s)")
    return 0 if done >= a.cycles else 2


if __name__ == "__main__":
    sys.exit(main())
