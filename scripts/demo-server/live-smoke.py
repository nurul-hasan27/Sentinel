#!/usr/bin/env python3
"""live-smoke.py — one live run against a cloud bench, end to end (P10).
Plain English: asks the bench if it is awake, logs in, starts a story, listens to the event stream until the run ends, and prints what happened
(events, seconds, result, image). Use it through an SSH tunnel (http://127.0.0.1:18765) or the HTTPS address. The password is read from the
environment variable BENCH_PASSWORD, never from the command line. Exit 0 only if the run finished and passed.
Usage: BENCH_PASSWORD=... live-smoke.py <base-url> <user> <story-file e.g. hello-bmc.yaml> [--timeout 900]
Links: docs/DEMO-LIVE-SERVER.md, console/src/bench/status.ts"""
import asyncio, base64, json, os, sys, time, urllib.request
import websockets


def main():
    if len(sys.argv) < 4:
        sys.exit(__doc__)
    base, user, story = sys.argv[1].rstrip("/"), sys.argv[2], sys.argv[3]
    timeout = int(sys.argv[sys.argv.index("--timeout") + 1]) if "--timeout" in sys.argv else 900
    pw = os.environ.get("BENCH_PASSWORD", "")
    auth = "Basic " + base64.b64encode(f"{user}:{pw}".encode()).decode()
    t0 = time.time()
    h = json.load(urllib.request.urlopen(base + "/api/health", timeout=15))
    print(f"health: {h}")
    req = urllib.request.Request(base + "/api/run", data=json.dumps({"story": story, "vars": {}, "step": False}).encode(),
                                 headers={"Content-Type": "application/json", "Authorization": auth}, method="POST")
    run_id = json.load(urllib.request.urlopen(req, timeout=30))["run_id"]
    print(f"started {run_id} after {time.time() - t0:.1f}s")

    async def follow():
        url = base.replace("http", "ws", 1) + f"/ws/run/{run_id}"
        n = 0
        async with websockets.connect(url, additional_headers={"Authorization": auth}, max_size=None, open_timeout=30) as ws:
            first = None
            async for raw in ws:
                d = json.loads(raw)
                if d["type"] == "event":
                    n += 1
                    first = first or time.time() - t0
                elif d["type"] in ("done", "error"):
                    return n, first, d.get("error") or d.get("message")
        return n, first, "connection closed before the run finished"

    n, first, err = asyncio.run(asyncio.wait_for(follow(), timeout))
    print(f"events={n} first_event_after={first and round(first, 1)}s total={time.time() - t0:.0f}s error={err}")
    runs = json.load(urllib.request.urlopen(urllib.request.Request(base + "/api/runs", headers={"Authorization": auth}), timeout=30))
    mine = next((r for r in runs if r["run_id"] == run_id), None)
    print(f"run listed: {mine}")
    ok = bool(err is None and mine and mine.get("ok"))
    print("RESULT " + json.dumps({"story": story, "run_id": run_id, "ok": ok, "events": n, "first_event_s": first and round(first, 1), "total_s": round(time.time() - t0),
                                  "error": err, "image": h.get("image"), "git": h.get("git")}))
    sys.exit(0 if ok else 1)


if __name__ == "__main__":
    main()
