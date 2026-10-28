"""scale/rack-holds — a satellite's leak response, read through the main BMC (P09). EMULATED. Plain English: read the other floor's incident book from the head desk.
README: blocks/scale/rack-holds/README.md"""
import asyncio, re, time
import httpx
from sentinel.sdk import Assertion, Block

COORD = "busctl call xyz.openbmc_project.Sentinel.Coordinator /xyz/openbmc_project/sentinel/coordinator xyz.openbmc_project.Sentinel.Coordinator1"
ENTRIES = "/redfish/v1/Systems/{sys}/LogServices/EventLog/Entries"


def has_message(js: dict, message_id: str) -> int:
    """How many entries of a LogEntryCollection carry a MessageId that contains `message_id`."""
    return sum(1 for m in (js or {}).get("Members", []) if message_id in str(m.get("MessageId", "")))


class Impl(Block):
    async def run(self, ctx, p):
        b = ctx.bench; n = p["n"]
        sat = b.satellites.get(n) if hasattr(b, "satellites") else None
        prefix = (getattr(b, "satellite_prefix", {}) or {}).get(n)
        if sat is None or not prefix: raise RuntimeError(f"satellite {n} is not registered: use scale/satellite first")
        code, out = await sat.ssh(f"{COORD} ReportFacility ssss leak {p['name']} critical asserted 2>&1")
        if code != 0: raise RuntimeError("the leak report to the satellite failed: " + out.strip()[:200])
        t0 = time.monotonic(); via = direct = 0; via_n = direct_n = 0
        base = dict(base_url=str(b.redfish.client.base_url), auth=b.redfish.client.auth, verify=False, timeout=90)
        async with httpx.AsyncClient(**base) as main:
            while time.monotonic() - t0 < p["wait_s"]:
                r = await main.get(ENTRIES.format(sys=f"{prefix}_system"))
                if r.status_code == 200:
                    js = r.json(); via = has_message(js, p["message_id"]); via_n = len(js.get("Members", []))
                    if via: break
                await asyncio.sleep(3)
        via_s = round(time.monotonic() - t0, 1)
        try:
            d = await sat.client.get(ENTRIES.format(sys="system"))
            if d.status_code == 200: direct = has_message(d.json(), p["message_id"]); direct_n = len(d.json().get("Members", []))
        except Exception: pass
        code, h = await sat.ssh(f"{COORD} Holds 2>&1")
        holds = re.findall(r'"([^"]+)"', h.split(" ", 2)[-1]) if h.strip().startswith("as") else []
        ctx.emit(title_plain=f"Through the main BMC: the satellite's log shows {via} '{p['message_id']}' entr{'y' if via == 1 else 'ies'} after {via_s} s", result=f"the satellite itself shows {direct}; its open holds: {', '.join(holds) or 'none'}",
                 frm="bmcweb", to=f"bmc{n}", kind="result", ref=f"rack-holds:{n}", plain="The main BMC lets a person read the satellite's event log under the satellite's prefix, so the leak and its response are visible in one place.")
        return {"n": n, "prefix": prefix, "via_found": via, "direct_found": direct, "via_s": via_s, "holds_on_satellite": holds, "via_entries": via_n, "direct_entries": direct_n}

    async def verify(self, ctx, p):
        o = ctx.outputs
        return [Assertion(f"the main BMC shows the satellite's '{p['message_id']}' event", o["via_found"] > 0, f"{o['via_found']} found through the main BMC after {o['via_s']} s"),
                Assertion("the satellite itself shows it too", o["direct_found"] > 0, f"{o['direct_found']} found directly"),
                Assertion("the satellite holds the hold", "leak-critical" in o["holds_on_satellite"], f"holds {o['holds_on_satellite']}")]
