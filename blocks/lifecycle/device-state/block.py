"""lifecycle/device-state — what runs, what waits, what the BMC sees. Plain English: read the shelf labels and the stock-keeper's list.
README: blocks/lifecycle/device-state/README.md"""
import asyncio, time
from sentinel.sdk import Assertion, Block
from sentinel.lifecycle import common as C


class Impl(Block):
    async def run(self, ctx, p):
        b = ctx.bench; acc = C.device_of(b); bk = acc.banks
        banks = {n: (bk.info(n) or {}).get("version") or ("empty" if not bk._get(n) else "damaged") for n in ("A", "B")}
        pend = (bk.pending_info() or {}).get("version") if bk.pending else None
        t0 = time.monotonic()
        while True:            # after a BMC reboot the update agent needs a while to find the device again
            code, out = await b.ssh(". /usr/lib/sentinel/lifecycle.sh; if device_alive; then echo ALIVE; fi; echo VERSION=$(device_version)")
            alive = "ALIVE" in out; ver = out.split("VERSION=")[-1].strip() if "VERSION=" in out else ""
            if alive or time.monotonic() - t0 >= p["alive_wait_s"]: break
            await asyncio.sleep(3)
        ctx.emit(title_plain=f"Device runs {bk.version} from bank {bk.active}" + (f"; {pend} waits in the spare bank" if pend else ""), result=f"A={banks['A']} B={banks['B']}; BMC sees {ver or 'nothing'}",
                 frm="fw-device", to="operator", kind="result", ref="device-state",
                 plain="The device's two banks and the version the BMC reads from it over the management link.", detail_eng=f"banks {banks}, active {bk.active}, pending {bk.pending}; BMC: alive={alive} version={ver!r}")
        seen = None
        if p["expect_record"]:
            seen, _ = await C.wait_for(b, getattr(b, "_lc_mark", 0), lambda es: any(e["type"] == p["expect_record"] for e in es), p["record_wait_s"], every_s=3)
        return {"version": bk.version, "active_bank": bk.active, "banks": banks, "pending": pend, "bmc_alive": alive, "bmc_version": ver, "record_seen": bool(seen)}

    async def verify(self, ctx, p):
        o = ctx.outputs; a = []
        if p["expect_version"]: a.append(Assertion(f"the device runs {p['expect_version']}", o["version"] == p["expect_version"], f"runs {o['version']} from bank {o['active_bank']} {o['banks']}"))
        if p["expect_pending"]: a.append(Assertion("what waits in the spare bank" if p["expect_pending"] != "none" else "nothing waits in the spare bank",
                                                   (o["pending"] or "none") == p["expect_pending"], f"pending {o['pending']!r}"))
        if p["expect_bmc_version"]: a.append(Assertion(f"the BMC reads {p['expect_bmc_version']} from the device", o["bmc_version"] == p["expect_bmc_version"], f"BMC reads {o['bmc_version']!r}"))
        if p["expect_record"]: a.append(Assertion(f"the BMC recorded {p['expect_record']}", o["record_seen"], f"no {p['expect_record']} entry within {p['record_wait_s']} s"))
        if p["expect_alive"]: a.append(Assertion("the device answers the BMC", o["bmc_alive"]))
        return a
