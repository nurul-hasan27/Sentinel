"""signal/cper-replay — unit test against a fake bench (the live proof is the story named in the block README)."""
import asyncio, importlib.util, itertools
from pathlib import Path
from types import SimpleNamespace

_P = Path(__file__).resolve().parents[1] / "block.py"
_spec = importlib.util.spec_from_file_location("cper_replay", _P); blockmod = importlib.util.module_from_spec(_spec); _spec.loader.exec_module(blockmod)


class Events(list):
    def __call__(self, **k): self.append(k)


def run(bench, params, **ctx_extra):
    emitted = Events()
    ctx = SimpleNamespace(bench=bench, emit=emitted, emitter=SimpleNamespace(events=ctx_extra.get("events", [])), run_dir=Path("/tmp"), outputs={})
    blk = blockmod.Impl()
    ctx.outputs = asyncio.run(blk.run(ctx, params))
    return ctx, emitted, asyncio.run(blk.verify(ctx, params))

class R:
    def __init__(self, switched=False, ms=None, ok=True): self.switched, self.switch_ms, self.ok = switched, ms, ok


class LM:
    active = "serial-a"
    def __init__(self): self.sent = self.acked = self.lost = self.attempts_total = 0; self.switches = []
    async def send(self, rec):
        self.sent += 1; self.acked += 1; self.attempts_total += 1
        return R()


def test_sends_count_reports_remembers_each_and_reports_this_steps_share():
    lm = LM(); b = SimpleNamespace(lane_manager=lm)
    ctx, em, a = run(b, {"record": "hbm_uncorrectable", "count": 3, "rate_hz": 0})
    assert ctx.outputs["sent"] == 3 and ctx.outputs["acked"] == 3 and len(b.sent_hashes) == 3 and set(b.sent_records) == {1, 2, 3}
    assert all(x.ok for x in a)
    ctx, em, a = run(b, {"record": "cache_corrected", "count": 2, "rate_hz": 0})        # counters are cumulative: this step reports 2, record ids continue
    assert ctx.outputs["sent"] == 2 and max(b.sent_records) == 5


def test_progress_events_every_hundred():
    b = SimpleNamespace(lane_manager=LM())
    ctx, em, a = run(b, {"record": "hbm_uncorrectable", "count": 200, "rate_hz": 0})
    assert [e["result"] for e in em] == ["100 of 200 reports sent", "200 of 200 reports sent"]


def test_time_to_traffic_after_a_restore_is_asserted_when_asked():
    import time
    lm = LM(); b = SimpleNamespace(lane_manager=lm, lane_restored=("i2c", time.monotonic() - 2.0))
    ctx, em, a = run(b, {"record": "hbm_uncorrectable", "count": 2, "rate_hz": 0, "traffic_within_s": 60})
    assert ctx.outputs["restored_lane"] == "i2c" and 1.9 <= ctx.outputs["first_ack_after_restore_s"] < 10 and all(x.ok for x in a)
    b.lane_restored = ("i2c", time.monotonic() - 120.0)
    ctx, em, a = run(b, {"record": "hbm_uncorrectable", "count": 1, "rate_hz": 0, "traffic_within_s": 60})
    assert not all(x.ok for x in a)


def test_time_to_traffic_fails_when_no_lane_was_restored():
    lm = LM(); b = SimpleNamespace(lane_manager=lm)
    ctx, em, a = run(b, {"record": "hbm_uncorrectable", "count": 1, "rate_hz": 0, "traffic_within_s": 60})
    assert ctx.outputs["first_ack_after_restore_s"] is None and not all(x.ok for x in a)
