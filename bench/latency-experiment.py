#!/usr/bin/env python3
"""latency-experiment.py — which factor makes some error-report acknowledgements late?
Plain English: sends N reports over lane A under one chosen condition and records how long each
acknowledgement took. Used for P05 task 5 (docs/phases/P05-facility/LATENCY.md). Emulated, not real hardware.
Usage: .venv/bin/python bench/latency-experiment.py --name base --count 1000 [--no-probes] [--stop unit,unit] [--load N] [--ack-timeout 1.0]"""
import argparse, asyncio, hashlib, json, subprocess, sys, tempfile, time, statistics
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "orchestrator")); sys.path.insert(0, str(ROOT / "emulators"))
from sentinel.bench import LocalBench


class StubEm:
    def emit(self, **kw): pass


async def main(a):
    run_dir = Path(tempfile.mkdtemp(prefix="lat-")); (run_dir / "wire").mkdir()
    b = LocalBench(); await b.attach(StubEm(), run_dir)
    loads = [subprocess.Popen(["python3", "-c", "while True: pass"]) for _ in range(a.load)]
    try:
        await b.start_qemu("off", lanes="serial"); await b.wait_redfish(300)
        if a.no_probes:
            import asyncssh
            b.conn = await asyncssh.connect("127.0.0.1", b.c["ssh_port"], username=b.c["bmc_user"], password=b.c["bmc_password"], known_hosts=None)
        else:
            await b.open_ssh_probes()
        await asyncio.sleep(a.settle)
        for u in filter(None, a.stop.split(",")):
            code, out = await b.ssh(f"systemctl stop {u}"); print("stop", u, code, out.strip())
        acc = await b.start_accelerator(["serial-a"])
        from accelerator.lanemanager import LaneManager
        from accelerator import cper
        lm = LaneManager(acc, ["serial-a"], retries=2, ack_timeout_s=a.ack_timeout, notify=b.lane_notify)
        await b.bring_up_lanes(["serial-a"])
        t0 = time.monotonic()
        while time.monotonic() - t0 < 60 and (2, 0x51) not in acc.terminus.seen: await asyncio.sleep(0.5)
        quiet, last = time.monotonic(), len(acc.terminus.seen)
        while time.monotonic() - quiet < 1.5:
            await asyncio.sleep(0.25)
            if len(acc.terminus.seen) != last: last, quiet = len(acc.terminus.seen), time.monotonic()
        lat, tries, when = [], 0, []
        tstart = time.monotonic()
        for i in range(a.count):
            rec = cper.build_record("hbm_uncorrectable", seq=i + 1)
            t = time.monotonic(); r = await lm.send(rec); dt = time.monotonic() - t
            lat.append(dt); tries += r.attempts - 1
            if dt > 0.95: when.append([i + 1, round(t - tstart, 1), round(dt, 2)])
        late = sum(1 for x in lat if x > 0.95)
        s = sorted(lat)
        out = {"name": a.name, "count": a.count, "probes": not a.no_probes, "stopped": a.stop, "mac_load": a.load, "ack_timeout_s": a.ack_timeout,
               "median_s": round(statistics.median(lat), 3), "p95_s": round(s[int(.95 * len(s)) - 1], 3), "p99_s": round(s[int(.99 * len(s)) - 1], 3), "max_s": round(s[-1], 3),
               "late_over_0_95s": late, "late_at": when, "resends": tries, "late_per_1000": round(late * 1000 / a.count, 1)}
        print("RESULT", json.dumps(out))
        Path(a.out).parent.mkdir(parents=True, exist_ok=True)
        with open(a.out, "a") as f: f.write(json.dumps(out) + "\n")
    finally:
        for p in loads: p.kill()
        await b.detach(); subprocess.run([str(ROOT / "bench/qemu-local.sh"), "down"], capture_output=True)

if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--name", required=True); ap.add_argument("--count", type=int, default=1000)
    ap.add_argument("--no-probes", action="store_true"); ap.add_argument("--stop", default=""); ap.add_argument("--load", type=int, default=0)
    ap.add_argument("--ack-timeout", type=float, default=1.0); ap.add_argument("--settle", type=float, default=20)
    ap.add_argument("--out", default=str(ROOT / "evidence/P05/latency/results.jsonl"))
    asyncio.run(main(ap.parse_args()))
