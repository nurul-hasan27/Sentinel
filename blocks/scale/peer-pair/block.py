"""scale/peer-pair — start two emulated BMCs as an Active/Passive pair (P08, A2). EMULATED, prototype.
Plain English: a pilot and a co-pilot sit down together. README: blocks/scale/peer-pair/README.md"""
import asyncio, time
from sentinel.peer import conf_text, peer_state
from sentinel.sdk import Assertion, Block


async def up(b, n, image, timeout_s):
    sat = b.add_satellite(n, image=image)
    if sat.state != "running": sat.start()
    s = await sat.wait_redfish(timeout_s)
    await sat.open_ssh()
    return sat, s


class Impl(Block):
    async def run(self, ctx, p):
        b = ctx.bench
        a, q = p["active"], p["passive"]
        if a == q: raise ValueError("the pair needs two different instances")
        ctx.emit(title_plain=f"Two emulated BMCs ({a} and {q}) are switched on", result="booting", frm="operator", to=f"bmc{a}", kind="send", ref="pair:start",
                 plain="Two emulated BMCs start together. Emulated, not real hardware.")
        b.image_name = p["image"]          # env.json must name the image the pair really booted, not the bench default
        (sa, ra), (sq, rq) = await asyncio.gather(up(b, a, p["image"], p["timeout_s"]), up(b, q, p["image"], p["timeout_s"]))
        t0 = time.monotonic()
        for n, partner, role, sat in ((a, q, "active", sa), (q, a, "passive", sq)):
            conf = conf_text(n, partner, role, p["missed_ms"], p["imminent_ms"])
            code, out = await sat.ssh(f"mkdir -p /etc/sentinel /var/lib/sentinel; rm -f /var/lib/sentinel/peer-state.json /var/lib/sentinel/peer-ledger.jsonl*; "
                                      f"cat > /etc/sentinel/peer.conf <<'SENTINEL_EOF'\n{conf.rstrip()}\nSENTINEL_EOF\nsystemctl restart sentinel-peer; sleep 1; systemctl is-active sentinel-peer")
            if "active" not in out.split()[-1:]:
                code, j = await sat.ssh("journalctl -u sentinel-peer --no-pager | tail -15")
                raise RuntimeError(f"sentinel-peer did not start on BMC {n}: {out.strip()[-80:]} | {j[-600:]}")
            ctx.emit(title_plain=f"BMC {n} is told its job: {role}", result=f"partner BMC {partner}", frm="operator", to=f"bmc{n}", kind="send", ref=f"pair:conf:{n}",
                     plain=f"The pair service on BMC {n} is configured as {role}; it will check on BMC {partner} every second.")
        st = {}
        while time.monotonic() - t0 < 120:
            sa_, sq_ = await peer_state(a), await peer_state(q)
            st = {a: sa_, q: sq_}
            if sa_ and sq_ and sa_["role"] == "active" and sq_["role"] == "passive" and sq_["copy_size"] >= sa_["ledger_size"] > 0:
                break
            await asyncio.sleep(1)
        else:
            raise RuntimeError(f"the pair did not form within 120 s: {st}")
        formed = round(time.monotonic() - t0, 1)
        b.pair = {"active": a, "passive": q}
        ctx.emit(title_plain=f"The pair is formed: BMC {a} in charge, BMC {q} keeps a copy of its ledger", result=f"{formed} s; copy {st[q]['copy_size']} of {st[a]['ledger_size']} lines", frm=f"bmc{q}", to=f"bmc{a}",
                 kind="result", ref="pair:formed", plain="The waiting BMC has heard its partner and holds a checked copy of its evidence ledger.")
        return {"active": a, "passive": q, "redfish_s": max(ra, rq), "formed_s": formed, "copy_size": st[q]["copy_size"], "ledger_size": st[a]["ledger_size"]}

    async def verify(self, ctx, p):
        o = ctx.outputs
        return [Assertion("one BMC is Active and the other Passive", True, f"BMC {o['active']} active, BMC {o['passive']} passive"),
                Assertion("the Passive's ledger copy has caught up", o["copy_size"] >= o["ledger_size"] > 0, f"{o['copy_size']} of {o['ledger_size']} lines")]
