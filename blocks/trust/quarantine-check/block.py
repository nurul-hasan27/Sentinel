"""trust/quarantine-check — may the device be used? Plain English: ask the guard about this visitor."""
import json
from sentinel.sdk import Assertion, Block


class Impl(Block):
    async def run(self, ctx, p):
        b = ctx.bench
        device = p["device"]
        if not device:
            vers = [json.loads(l) for l in await b.ledger_lines()]
            names = [e["body"]["device"] for e in vers if e["type"] == "verdict" and e["body"].get("kind") == "attestation"]
            device = names[-1] if names else ""     # no verdict at all (an unprovisioned BMC): ask without a device
        if p["release_hold"]:
            from sentinel.lifecycle import common as LC
            rel = await LC.release_hold(b, f"device-untrusted:{device}", "valid")
            ok = rel["released"]
            b.ssh_event(f"release-device:{device}", f"Quarantine of {device} lifted by two people", "released by " + " and ".join(rel["approvers"]) if ok else f"refused: {rel['reason']}", plain="Two different people, in the roles the roster asks for, decided the device may be used again.",
                        frm="operator", to="coord", kind="process", plane="trust", block="trust/quarantine-check", raw={"released": ok, "reason": rel["reason"], "approvers": rel["approvers"]})
        verdict, rule, text, idx = (await b.coord_call("Decide", "ss", p["action"], json.dumps({"device": device, "asked_by": "sentinel story"})))[0]
        holds = (await b.coord_call("Holds"))[0]
        b.ssh_event(f"quarantine:{idx}", f"{p['action']} on {device or 'the device'} is {verdict.upper()}", text, plain=text, eng=f"Decide({p['action']}, device={device}) -> {verdict} by rule {rule}; ledger entry {idx}",
                    status="ok", kind="decision", frm="operator", to="coord", plane="trust", block="trust/quarantine-check", corr={"ledger_index": idx},
                    raw={"device": device, "action": p["action"], "verdict": verdict, "rule": rule, "holds": holds})
        return {"device": device, "verdict": verdict, "rule": rule, "holds": holds}

    async def verify(self, ctx, p):
        o = ctx.outputs
        return [Assertion(f"{p['action']} on {o['device']} is {p['expect']}", o["verdict"] == p["expect"], f"got {o['verdict']!r} by rule {o['rule']}")]
