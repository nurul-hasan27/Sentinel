"""signal/accelerator — unit test against a fake bench (the live proof is the story named in the block README)."""
import asyncio, importlib.util
from pathlib import Path
from types import SimpleNamespace

_P = Path(__file__).resolve().parents[1] / "block.py"
_spec = importlib.util.spec_from_file_location("accelerator_block", _P); blockmod = importlib.util.module_from_spec(_spec); _spec.loader.exec_module(blockmod)


class Events(list):
    def __call__(self, **k): self.append(k)


def run(bench, params, **ctx_extra):
    emitted = Events()
    ctx = SimpleNamespace(bench=bench, emit=emitted, emitter=SimpleNamespace(events=ctx_extra.get("events", [])), run_dir=ctx_extra.get("run_dir", Path("/tmp")), outputs={})
    blk = blockmod.Impl()
    ctx.outputs = asyncio.run(blk.run(ctx, params))
    return ctx, emitted, asyncio.run(blk.verify(ctx, params))


class Terminus:
    seen = {(2, 0x51)}


import collections


class FakeLane:
    def __init__(self, discovered=True): self.pldm_requests = [(2, 0x51)] if discovered else []


class Acc:
    terminus = Terminus()
    def __init__(self, undiscovered=()): self.lanes = collections.defaultdict(FakeLane); [self.lanes.__setitem__(n, FakeLane(False)) for n in undiscovered]


class Bench:
    def __init__(self): self.started = None
    undiscovered = ()
    async def start_accelerator(self, lanes, vendor="amd"): self.started = (lanes, vendor); return Acc(self.undiscovered)
    async def bring_up_lanes(self, lanes): return {l: {"iface": "mctpserial0", "eid": 9} for l in lanes}
    def lane_notify(self, *a): pass


def params(**k):
    p = {"vendor": "amd", "primary_lane": "serial-a", "second_lane": "serial-b", "third_lane": "none", "retries": 1, "ack_timeout_s": 1.0, "require_discovery": True, "discovery_timeout_s": 3}
    p.update(k); return p


def test_lanes_keep_the_failover_order_and_drop_duplicates_and_none():
    b = Bench()
    ctx, em, a = run(b, params(primary_lane="serial-b", second_lane="serial-b", third_lane="none"))
    assert b.started[0] == ["serial-b"] and ctx.outputs["lanes"] == ["serial-b"]


def test_discovery_seen_when_the_bmc_asked_for_our_pdrs():
    ctx, em, a = run(Bench(), params())
    assert ctx.outputs["discovery_seen"] and all(x.ok for x in a) and ctx.bench.lane_manager is not None


def test_no_discovery_fails_unless_not_required():
    class Quiet(Bench):
        async def start_accelerator(self, lanes, vendor="amd"):
            acc = Acc(); acc.terminus = SimpleNamespace(seen=set()); return acc
    ctx, em, a = run(Quiet(), params(discovery_timeout_s=1))
    assert not ctx.outputs["discovery_seen"] and not all(x.ok for x in a)
    ctx, em, a = run(Quiet(), params(discovery_timeout_s=1, require_discovery=False))
    assert a == []


def test_a_second_lane_that_pldmd_has_not_discovered_is_waited_for_but_not_fatal():
    import time
    b = Bench(); b.undiscovered = ("serial-b",)
    t0 = time.monotonic()
    ctx, em, a = run(b, params(discovery_timeout_s=2))
    assert time.monotonic() - t0 >= 1.9, "it should wait for the other lane until the timeout"
    assert ctx.outputs["discovery_seen"] and all(x.ok for x in a)


def test_all_lanes_discovered_does_not_wait_the_full_timeout():
    import time
    t0 = time.monotonic()
    run(Bench(), params(discovery_timeout_s=30))
    assert time.monotonic() - t0 < 10
