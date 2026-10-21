#!/usr/bin/env python3
"""sse-restart-loop.py — does the BMC's live event stream still deliver after a restart? (P06 carried item, observed once in P05.)
Plain English: reboot the emulated BMC N times; after each reboot open the event stream, wait for the BMC to settle, trip the leak sensor and check
that the 'leak detected' event arrives within 20 s. Writes evidence/P06/sse-restart.jsonl. Uses the image in bench/.cache/current.mtd (default image)."""
import asyncio, json, subprocess, sys, time
from pathlib import Path
import asyncssh, httpx
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "orchestrator"))
from qemu.qmp import QMPClient
N = int(sys.argv[1]) if len(sys.argv) > 1 else 10
BASE, AUTH = "https://127.0.0.1:2443", ("root", "0penBmc")
OUT = ROOT / "evidence/P06/sse-restart.jsonl"


async def redfish_up(timeout=300):
    t0 = time.time()
    async with httpx.AsyncClient(verify=False, timeout=5) as c:
        while time.time() - t0 < timeout:
            try:
                if (await c.get(BASE + "/redfish/v1")).status_code == 200: return time.time() - t0
            except Exception: pass
            await asyncio.sleep(2)
    raise TimeoutError("redfish not up")


async def listen(events: list, stop: asyncio.Event):
    async with httpx.AsyncClient(verify=False, timeout=None, auth=AUTH) as c:
        async with c.stream("GET", BASE + "/redfish/v1/EventService/SSE", headers={"Accept": "text/event-stream"}) as r:
            events.append({"t": time.time(), "line": f"HTTP {r.status_code}"})
            async for line in r.aiter_lines():
                if line.startswith("data:") and "MessageId" in line:
                    events.append({"t": time.time(), "line": line.strip()})
                if stop.is_set(): return


async def qmp_gpio(value: bool):
    q = QMPClient("loop"); await q.connect("/tmp/sentinel/qmp.sock")
    try: await q.execute("qom-set", {"path": "/machine/soc/gpio", "property": "gpioV4", "value": value})
    finally: await q.disconnect()


async def main():
    subprocess.run([str(ROOT / "bench/qemu-local.sh"), "down"], capture_output=True)
    subprocess.run([str(ROOT / "bench/qemu-local.sh"), "up"], capture_output=True, env={**__import__("os").environ, "LANES": "0"})
    OUT.parent.mkdir(parents=True, exist_ok=True); OUT.write_text("")
    for i in range(1, N + 1):
        boot_s = await redfish_up()
        events, stop = [], asyncio.Event()
        task = asyncio.create_task(listen(events, stop))
        await asyncio.sleep(45)                                   # let the BMC settle (leak detector ready, services started)
        mark = time.time(); await qmp_gpio(True)
        got = None
        for _ in range(40):
            await asyncio.sleep(0.5)
            got = next((e for e in events if e["t"] > mark and "LeakDetectedCritical" in e["line"]), None)
            if got: break
        rec = {"cycle": i, "boot_to_redfish_s": round(boot_s, 1), "delivered": bool(got), "latency_s": round(got["t"] - mark, 2) if got else None,
               "events_seen_after_subscribe": [e["line"][:90] for e in events][:6]}
        OUT.write_text(OUT.read_text() + json.dumps(rec) + "\n"); print(rec, flush=True)
        await qmp_gpio(False); await asyncio.sleep(5)
        stop.set(); task.cancel()
        if i < N:
            async with asyncssh.connect("127.0.0.1", 2222, username="root", password="0penBmc", known_hosts=None) as c:
                await c.run("systemctl reboot", check=False)
            await asyncio.sleep(20)                                # let it go down
    subprocess.run([str(ROOT / "bench/qemu-local.sh"), "down"], capture_output=True)
    ok = sum(1 for l in OUT.read_text().splitlines() if json.loads(l)["delivered"])
    print(f"SSE-RESTART: {ok}/{N} cycles delivered the leak event")

asyncio.run(main())
