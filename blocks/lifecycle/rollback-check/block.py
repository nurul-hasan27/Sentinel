"""lifecycle/rollback-check — did the update settle: confirmed, or rolled back? Plain English: the end of the trial period.
README: blocks/lifecycle/rollback-check/README.md"""
import time
from sentinel.sdk import Assertion, Block
from sentinel.lifecycle import common as C


class Impl(Block):
    async def run(self, ctx, p):
        b = ctx.bench; acc = C.device_of(b)
        mark = getattr(b, "_lc_mark", 0); t0 = time.monotonic()
        def settled(es):
            if any(e["type"] == "update_confirmed" for e in es): return "confirmed"
            if any(e["type"] == "update_rolled_back" for e in es): return "rolled_back"
            return None
        res, mine = await C.wait_for(b, mark, settled, p["wait_s"])
        holds = [x for x in (await b.coord_call("Holds"))[0]]
        conf = next((e for e in mine if e["type"] == "update_confirmed"), None)
        return {"outcome": res or "timeout", "version": acc.banks.version, "active_bank": acc.banks.active, "window_s": conf["body"].get("window_s") if conf else None,
                "time_to_settle_s": round(time.monotonic() - t0, 1), "holds": holds, "ledger_indexes": [e["index"] for e in mine if e["type"].startswith("update_")]}

    async def verify(self, ctx, p):
        o = ctx.outputs; a = [Assertion(f"the update was {p['expect'].replace('_', ' ')}", o["outcome"] == p["expect"], f"outcome {o['outcome']!r}; update records {o['ledger_indexes']}")]
        if p["expect_version"]:
            a.append(Assertion(f"the device runs {p['expect_version']}", o["version"] == p["expect_version"], f"device runs {o['version']} from bank {o['active_bank']}"))
        if p["expect_hold"]:
            a.append(Assertion(f"hold '{p['expect_hold']}' is open", p["expect_hold"] in o["holds"], f"open holds: {o['holds']}"))
        return a
