"""core/enforcement-check — does the BMC itself refuse a risky action while a hold is open? Plain English: press the lift button."""
import asyncio, json
from sentinel.sdk import Assertion, Block

RESET = "/redfish/v1/Systems/system/Actions/ComputerSystem.Reset"
WAIT_FOR_STATE_MANAGER_S = 90


class Impl(Block):
    async def run(self, ctx, p):
        b = ctx.bench
        before = len(await b.ledger_lines())
        # The BMC's host state manager starts late in the boot. Until it is on the bus bmcweb answers 404 ("resource of type Set named Reset not
        # found"): nothing was asked of the power manager yet, so the request is simply made again (found in P07: it failed 3 runs of 8 when the
        # earlier steps of the story were quick). Any other answer, including the refusal this block is about, is final.
        waited = 0.0
        r = await b.redfish_post(RESET, {"ResetType": "GracefulRestart"})
        while r["status"] == 404 and waited < WAIT_FOR_STATE_MANAGER_S:
            await asyncio.sleep(3); waited += 3
            before = len(await b.ledger_lines())
            r = await b.redfish_post(RESET, {"ResetType": "GracefulRestart"})
        lines = [json.loads(l) for l in (await b.ledger_lines())[before:]]
        dec = next((e for e in lines if e["type"] == "decision" and e["body"].get("action") == "host.power_cycle"), None)
        verdict = dec["body"]["verdict"] if dec else None
        blocked = verdict in ("defer", "deny")      # the Coordinator's answer is what the BMC power manager obeyed
        out = {"http_status": r["status"], "blocked": blocked, "ledger_decision": verdict}
        b.ssh_event(f"enforce:{r['status']}", "Host restart REFUSED by the BMC" if blocked else "Host restart not vetoed by the Coordinator",
                    f"Redfish answered HTTP {r['status']}; Coordinator ledger says {out['ledger_decision']}",
                    plain=("The BMC's own power manager asked the Safety Coordinator first and refused, because a hold is open." if blocked else
                           "No hold is open, so the Coordinator did not object. (The emulated BMC never reaches its Ready state, so it may still decline for that unrelated reason.)"),
                    eng=f"POST ComputerSystem.Reset -> {r['status']}; ledger decision entry: {dec['index'] if dec else 'none'}",
                    status="ok", frm="operator", to="bmcweb", kind="decision", probe="redfish", block="core/enforcement-check",
                    corr={"ledger_index": dec["index"], "ledger_hash": dec["hash"][:16]} if dec else None, raw=out | {"response": r["text"]})
        return out

    async def verify(self, ctx, p):
        o = ctx.outputs
        want = p["expect"] == "blocked"
        return [Assertion(f"the restart is {p['expect']}", o["blocked"] == want, f"HTTP {o['http_status']}"),
                Assertion("a blocked restart is refused by the BMC", (o["http_status"] >= 400) if want else True, f"HTTP {o['http_status']}"),
                Assertion("the decision is in the evidence ledger", o["ledger_decision"] == ("defer" if want else "allow"), f"ledger says {o['ledger_decision']!r}")]
