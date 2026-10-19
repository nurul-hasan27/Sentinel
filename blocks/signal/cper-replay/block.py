"""signal/cper-replay — send CPER error reports over the lanes with failover. Plain English: report errors."""
import asyncio, hashlib, time
from sentinel.sdk import Assertion, Block


class Impl(Block):
    async def run(self, ctx, p):
        from accelerator import cper
        b = ctx.bench; lm = b.lane_manager
        if not hasattr(b, "sent_hashes"): b.sent_hashes, b.record_seq = {}, 0
        sw = None; interval = 1.0 / p["rate_hz"] if p["rate_hz"] else 0
        for i in range(p["count"]):
            b.record_seq += 1
            rec = cper.build_record(p["record"], seq=b.record_seq)
            b.sent_hashes[b.record_seq] = hashlib.sha256(rec).hexdigest()
            r = await lm.send(rec)
            if r.switched and sw is None: sw = r.switch_ms
            if p["count"] >= 100 and (i + 1) % 100 == 0:
                ctx.emit(title_plain="Progress", result=f"{i + 1} of {p['count']} reports sent", kind="process", ref=f"cper-replay:{i + 1}", frm="emu-gpu", to=lm.active)
            if interval: await asyncio.sleep(interval)
        return {"sent": lm.sent, "acked": lm.acked, "lost": lm.lost, "switched": bool(lm.switches), "active_lane": lm.active,
                "attempts": lm.attempts_total, "switch_ms": sw}

    async def verify(self, ctx, p):
        return [Assertion("every report acknowledged by the BMC", ctx.outputs["lost"] == 0, f"{ctx.outputs['lost']} report(s) never acknowledged")]
