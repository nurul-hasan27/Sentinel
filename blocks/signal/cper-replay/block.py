"""signal/cper-replay — send CPER error reports over the lanes with failover. Plain English: report errors."""
import asyncio, hashlib, time
from sentinel.sdk import Assertion, Block


class Impl(Block):
    async def run(self, ctx, p):
        from accelerator import cper
        b = ctx.bench; lm = b.lane_manager
        if not hasattr(b, "sent_hashes"): b.sent_hashes, b.record_seq, b.sent_records = {}, 0, {}
        base = (lm.sent, lm.acked, lm.lost, lm.attempts_total, len(lm.switches))     # counters are cumulative: report this step's share
        sw = None; interval = 1.0 / p["rate_hz"] if p["rate_hz"] else 0
        restored = getattr(b, "lane_restored", None); first_back_s = None          # P09 deviation 15: time from a fault/restore-lane to the first acknowledged report
        for i in range(p["count"]):
            b.record_seq += 1
            rec = cper.build_record(p["record"], seq=b.record_seq)
            b.sent_hashes[b.record_seq] = hashlib.sha256(rec).hexdigest()
            b.sent_records[b.record_seq] = (p["record"], rec)
            r = await lm.send(rec)
            if r.ok and restored and first_back_s is None: first_back_s = round(time.monotonic() - restored[1], 2)
            if r.switched and sw is None: sw = r.switch_ms
            if p["count"] >= 100 and (i + 1) % 100 == 0:
                ctx.emit(title_plain="Progress", result=f"{i + 1} of {p['count']} reports sent", kind="process", ref=f"cper-replay:{i + 1}", frm="emu-gpu", to=lm.active)
            if interval: await asyncio.sleep(interval)
        return {"sent": lm.sent - base[0], "acked": lm.acked - base[1], "unconfirmed": lm.lost - base[2], "switched": len(lm.switches) > base[4],
                "active_lane": lm.active, "attempts": lm.attempts_total - base[3], "switch_ms": sw,
                "restored_lane": restored[0] if restored else None, "first_ack_after_restore_s": first_back_s}

    async def verify(self, ctx, p):
        # "unconfirmed" = the accelerator got no acknowledgement. That is NOT the same as lost: the report may be stored
        # with only the acknowledgement late (seen on the slow emulated BMC). Loss is decided by signal/cper-stored.
        a = [Assertion("all reports were sent", ctx.outputs["sent"] == p["count"], f"sent {ctx.outputs['sent']} of {p['count']}")]
        if p.get("traffic_within_s"):
            t = ctx.outputs.get("first_ack_after_restore_s")
            a.append(Assertion(f"reports flow again within {p['traffic_within_s']:g} s of the cable coming back", t is not None and t <= p["traffic_within_s"],
                               "no lane was restored before this step" if not ctx.outputs.get("restored_lane") else ("no report acknowledged in this step" if t is None else f"first acknowledged report {t} s after {ctx.outputs['restored_lane']} was reconnected")))
        return a
