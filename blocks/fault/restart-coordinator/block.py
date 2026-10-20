"""fault/restart-coordinator — restart the Coordinator and see what it remembers. Plain English: change of shift."""
import asyncio, json, time
from sentinel.sdk import Assertion, Block


class Impl(Block):
    async def run(self, ctx, p):
        b = ctx.bench
        before = len(await b.ledger_lines())
        code, out = await b.ssh("systemctl restart sentinel-coordinator")
        if code != 0: raise RuntimeError("restart failed: " + out.strip())
        holds, t0 = None, time.monotonic()
        while time.monotonic() - t0 < p["wait_s"]:
            try:
                holds = (await b.coord_call("Holds"))[0]; break
            except Exception:
                await asyncio.sleep(1)
        if holds is None: raise RuntimeError("Coordinator did not come back")
        _, mode = await b.ssh("stat -c %a /var/lib/sentinel/ledger.key")
        lines = await b.ledger_lines()
        started = [json.loads(l) for l in lines[before:] if '"daemon_started"' in l]
        out = {"holds_after": holds, "key_mode": mode.strip(), "restarted_entries": started[-1]["body"]["entries_on_start"] if started else None, "ledger_ok_after": bool(started)}
        b.ssh_event("coordinator-restart", "Coordinator restarted", f"open holds after restart: {holds or 'none'}; key file mode {out['key_mode']}",
                    plain="The Coordinator was restarted. A new instance read the ledger and remembered which holds were still open.",
                    eng=f"daemon_started entries_on_start={out['restarted_entries']}; Holds={holds}; stat ledger.key = {out['key_mode']}",
                    frm="bmc-ssh", to="coord", kind="process", block="fault/restart-coordinator", raw=out)
        return out

    async def verify(self, ctx, p):
        o = ctx.outputs
        return [Assertion("the Coordinator came back and wrote daemon_started", o["ledger_ok_after"]),
                Assertion("the signing key file is private (mode 600)", o["key_mode"] == "600", f"mode {o['key_mode']}")]
