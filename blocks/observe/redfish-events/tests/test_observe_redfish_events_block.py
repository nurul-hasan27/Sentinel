"""observe/redfish-events — unit tests against a fake bench (the live proof is the story named in the block README)."""
import asyncio, importlib.util, json
from pathlib import Path
from types import SimpleNamespace

_P = Path(__file__).resolve().parents[1] / "block.py"
_spec = importlib.util.spec_from_file_location("observe_redfish_events", _P); blockmod = importlib.util.module_from_spec(_spec); _spec.loader.exec_module(blockmod)


class Events(list):
    def __call__(self, **k): self.append(k)


def run(bench, params, events=None):
    emitted = Events()
    ctx = SimpleNamespace(bench=bench, emit=emitted, emitter=SimpleNamespace(events=events or []), run_dir=Path("/tmp"), outputs={})
    blk = blockmod.Impl()
    asyncio.run(blk.setup(ctx, params))
    ctx.outputs = asyncio.run(blk.run(ctx, params))
    return ctx, emitted, asyncio.run(blk.verify(ctx, params))


def sse(seq, t_ms, mid):
    return {"seq": seq, "t_ms": t_ms, "source": {"probe": "redfish", "ref": f"sse:{seq}"}, "title_plain": "The BMC pushed an event", "result": f'{{"MessageId": "{mid}"}}', "detail_eng": ""}

def stim(seq, t_ms): return {"seq": seq, "t_ms": t_ms, "source": {"probe": "qmp", "ref": "q"}, "title_plain": "Sensor line gpioV4 driven active", "result": "", "detail_eng": ""}

P = {"message_id": "LeakDetectedCritical", "anchor": "Sensor line", "wait_s": 1, "within_s": 5, "min_count": 1}


def test_event_within_the_time_limit_passes_and_latency_is_measured():
    ctx, _, a = run(None, P, events=[stim(1, 1000), sse(2, 3500, "Environmental.1.1.LeakDetectedCritical")])
    assert ctx.outputs["latency_s"] == 2.5 and all(x.ok for x in a)


def test_event_that_comes_too_late_fails():
    ctx, _, a = run(None, P, events=[stim(1, 1000), sse(2, 9000, "Environmental.1.1.LeakDetectedCritical")])
    assert ctx.outputs["latency_s"] == 8.0 and not all(x.ok for x in a)


def test_no_event_fails_after_waiting():
    ctx, _, a = run(None, P, events=[stim(1, 1000), sse(2, 1500, "Environmental.1.1.LeakDetectedWarning")])
    assert ctx.outputs["events_seen"] == 0 and not a[0].ok


def test_other_probes_with_the_same_words_do_not_count():
    fake = {**sse(2, 1500, "Environmental.1.1.LeakDetectedCritical"), "source": {"probe": "journal", "ref": "j"}}
    ctx, _, a = run(None, P, events=[stim(1, 1000), fake])
    assert ctx.outputs["events_seen"] == 0


def test_min_count_is_respected():
    ev = [sse(1, 10, "Environmental.1.1.LeakDetectedCritical")]
    ctx, _, a = run(None, {**P, "anchor": "", "min_count": 2}, events=ev)
    assert not a[0].ok
