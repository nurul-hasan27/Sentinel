"""trust/attach-device: lane choices, silent devices and the expectation modes, against a fake bench."""
import asyncio
from pathlib import Path
from types import SimpleNamespace
import importlib.util

P = Path(__file__).resolve().parents[1] / "block.py"
spec = importlib.util.spec_from_file_location("attach_block", P); m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m)


class FakeAcc:
    def __init__(self, requests): self.spdm = SimpleNamespace(requests=requests)


class FakeBench:
    def __init__(self, asked): self.asked, self.started, self.lane_map = asked, [], {}
    async def start_spdm_device(self, ident, lane, eid=9):
        self.started.append((ident, lane, eid)); return FakeAcc(self.asked.get(lane, 0))
    async def bring_up_lanes(self, lanes): return {l: {"iface": "x", "eid": 9 + i} for i, l in enumerate(lanes)}


def run(asked, **params):
    p = {"identity": "genuine", "second_identity": "none", "lane": "serial-a", "second_lane": "serial-b", "wait_s": 1, "expect_asks": "yes"}
    p.update(params)
    ctx = SimpleNamespace(bench=FakeBench(asked), emit=lambda **k: None)
    blk = m.Impl(); ctx.outputs = asyncio.run(blk.run(ctx, p))
    return ctx, asyncio.run(blk.verify(ctx, p))


def test_one_device_that_was_asked():
    ctx, a = run({"serial-a": 11})
    assert ctx.bench.started == [("genuine", "serial-a", 9)] and all(x.ok for x in a)


def test_two_devices_get_two_endpoint_ids():
    ctx, a = run({"serial-a": 11, "serial-b": 11}, second_identity="genuine")
    assert [s[2] for s in ctx.bench.started] == [9, 10] and all(x.ok for x in a)


def test_a_silent_device_is_not_expected_to_be_asked():
    ctx, a = run({"serial-a": 11}, second_identity="silent")
    assert all(x.ok for x in a)


def test_a_bmc_that_never_asks_fails_the_default_but_passes_expect_no():
    ctx, a = run({})
    assert not all(x.ok for x in a)
    ctx, a = run({}, expect_asks="no")
    assert all(x.ok for x in a)


def test_first_only_wants_exactly_one_device_reached():
    ctx, a = run({"serial-b": 11}, second_identity="genuine", expect_asks="first_only")
    assert all(x.ok for x in a)
    ctx, a = run({"serial-a": 11, "serial-b": 11}, second_identity="genuine", expect_asks="first_only")
    assert not all(x.ok for x in a)


def test_two_devices_on_one_lane_are_refused():
    import pytest
    with pytest.raises(RuntimeError):
        run({}, second_identity="genuine", second_lane="serial-a")
