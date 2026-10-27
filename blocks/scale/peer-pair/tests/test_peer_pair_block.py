"""scale/peer-pair - unit test with a fake pair: both BMCs are configured with the right roles and partners, and the pair counts as formed only when the copy caught up."""
import asyncio, importlib.util
from pathlib import Path
from types import SimpleNamespace

_P = Path(__file__).resolve().parents[1] / "block.py"
_spec = importlib.util.spec_from_file_location("scale_peer_pair", _P); blockmod = importlib.util.module_from_spec(_spec); _spec.loader.exec_module(blockmod)


class Events(list):
    def __call__(self, **k): self.append(k)


class FakeSat:
    def __init__(self, n, active_reply="active\n"): self.n, self.state, self.cmds, self.reply = n, "stopped", [], active_reply
    def start(self): self.state = "running"
    async def wait_redfish(self, t): return 100
    async def open_ssh(self): pass
    async def ssh(self, cmd): self.cmds.append(cmd); return 0, self.reply


def run(monkeypatch, states, sats=None):
    sats = sats or {1: FakeSat(1), 2: FakeSat(2)}
    seq = {1: list(states[1]), 2: list(states[2])}
    async def peer_state(n, timeout_s=2.0): return seq[n].pop(0) if len(seq[n]) > 1 else seq[n][0]
    async def sleep(s): pass
    monkeypatch.setattr(blockmod, "peer_state", peer_state); monkeypatch.setattr(blockmod.asyncio, "sleep", sleep)
    b = SimpleNamespace(add_satellite=lambda n, image="current": sats[n])
    ctx = SimpleNamespace(bench=b, emit=Events(), outputs={})
    p = {"active": 1, "passive": 2, "image": "x", "missed_ms": 5000, "imminent_ms": 10000, "timeout_s": 60}
    blk = blockmod.Impl(); ctx.outputs = asyncio.run(blk.run(ctx, p)); return sats, b, ctx, asyncio.run(blk.verify(ctx, p))


def test_roles_and_partners_are_written_and_the_pair_forms_when_the_copy_caught_up(monkeypatch):
    s = {1: [{"role": "active", "ledger_size": 4, "copy_size": 0}], 2: [{"role": "passive", "ledger_size": 2, "copy_size": 1}, {"role": "passive", "ledger_size": 2, "copy_size": 4}]}
    sats, b, ctx, a = run(monkeypatch, s)
    assert "role=active" in sats[1].cmds[0] and "id=bmc1" in sats[1].cmds[0] and "peer=10.0.2.2:8102" in sats[1].cmds[0]
    assert "role=passive" in sats[2].cmds[0] and "peer=10.0.2.2:8101" in sats[2].cmds[0] and "missed_ms=5000" in sats[2].cmds[0]
    assert b.pair == {"active": 1, "passive": 2} and ctx.outputs["copy_size"] == 4 and all(x.ok for x in a)


def test_a_service_that_does_not_start_is_an_error(monkeypatch):
    sats = {1: FakeSat(1, "failed\n"), 2: FakeSat(2)}
    s = {1: [{"role": "active", "ledger_size": 4}], 2: [{"role": "passive", "ledger_size": 2, "copy_size": 4}]}
    try:
        run(monkeypatch, s, sats)
        assert False
    except RuntimeError as e:
        assert "did not start" in str(e)
