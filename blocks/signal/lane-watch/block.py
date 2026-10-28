"""signal/lane-watch — the BMC sets a silent lane's endpoint up again by itself. Plain English: a guard who redials a dead phone.
README: blocks/signal/lane-watch/README.md"""
import asyncio, json, time
from sentinel.sdk import Assertion, Block

PHYS = {"i2c": "0x20", "i2c-b": "0x21"}


class Impl(Block):
    async def run(self, ctx, p):
        b = ctx.bench; mode = p["mode"]
        if mode == "start":
            line = f"{p['lane']} mctpi2c9 {PHYS[p['lane']]}"
            code, out = await b.ssh(f"mkdir -p /run/sentinel/lane-watch && printf '%s\\n' '{line}' > /etc/sentinel/lane-watch.conf && systemctl restart sentinel-lane-watch 2>&1; systemctl is-active sentinel-lane-watch")
            active = out.strip().splitlines()[-1] == "active" if out.strip() else False
            if not active: raise RuntimeError("the lane watcher did not start: " + out.strip()[:200])
            b._lane_watch_t0 = time.monotonic()
            ctx.emit(title_plain=f"The BMC now watches lane {p['lane']}", result="checks the device every 5 s", frm="operator", to="bmc-linux", kind="send", ref="lane-watch:start",
                     plain="A small watcher on the BMC asks the device 'who are you?' every few seconds and sets the endpoint up again if three asks in a row get no answer.")
            return {"mode": mode, "recovered": None, "outage_s": None, "new_eid": None, "failed_entries": 0, "seconds_to_recover": None}
        t0 = time.monotonic(); recovered = None; failed = 0
        while time.monotonic() - t0 < p["wait_s"]:
            code, out = await b.ssh("grep -h '\"type\":\"lane_recover' /var/lib/sentinel/ledger.jsonl; true")
            ents = []
            for ln in out.splitlines():
                try: ents.append(json.loads(ln))
                except ValueError: pass
            ok = [e for e in ents if e.get("type") == "lane_recovered" and (e.get("body") or e).get("lane") == p["lane"]]
            failed = len([e for e in ents if e.get("type") == "lane_recovery_failed"])
            if ok: recovered = (ok[-1].get("body") or ok[-1]); break
            await asyncio.sleep(3)
        took = round(time.monotonic() - t0, 1)
        if recovered:
            ctx.emit(title_plain=f"The BMC set lane {p['lane']} up again by itself", result=f"outage {recovered.get('outage_s')} s, EID {recovered.get('old_eid')} -> {recovered.get('new_eid')}", frm="bmc-linux", to="mctpd",
                     kind="result", ref="lane-watch:recovered", plain="The BMC noticed the silent device, forgot the endpoint, set it up again and wrote the outage in its ledger.")
        return {"mode": mode, "recovered": bool(recovered), "outage_s": (recovered or {}).get("outage_s"), "new_eid": (recovered or {}).get("new_eid"), "failed_entries": failed, "seconds_to_recover": took}

    async def verify(self, ctx, p):
        o = ctx.outputs
        if o["mode"] == "start": return [Assertion("the watcher is running on the BMC", True)]
        return [Assertion("the BMC recovered the lane by itself", bool(o["recovered"]), f"waited {o['seconds_to_recover']} s, {o['failed_entries']} failed attempts noted"),
                Assertion(f"within {p['max_outage_s']} s of the check starting (right after the cable was put back)", bool(o["recovered"]) and o["seconds_to_recover"] <= p["max_outage_s"], f"recovered after {o['seconds_to_recover']} s (the BMC counted an outage of {o['outage_s']} s since the device first went silent)")]
