"""shield/exposure - unit test against a fake bench (the live proof is story E17)."""
import asyncio, importlib.util
from pathlib import Path
from types import SimpleNamespace

_P = Path(__file__).resolve().parents[1] / "block.py"
_spec = importlib.util.spec_from_file_location("exposure_block", _P); blockmod = importlib.util.module_from_spec(_spec); _spec.loader.exec_module(blockmod)

DOC = "22/tcp,443/tcp,2200/tcp,623/udp,5355/udp,5355/tcp,427/udp,427/tcp"


class Events(list):
    def __call__(self, **k): self.append(k)


def run(ports, expect="", looks=None):
    b = SimpleNamespace(listening_ports=None)
    seq = iter(looks or [ports])
    async def lp(): return next(seq)
    b.listening_ports = lp
    ctx = SimpleNamespace(bench=b, emit=Events(), outputs={})
    p = {"documented": DOC, "expect_undocumented": expect, "settle_s": 0, "samples": len(looks) if looks else 1, "gap_s": 0}
    blk = blockmod.Impl(); ctx.outputs = asyncio.run(blk.run(ctx, p))
    return ctx, asyncio.run(blk.verify(ctx, p))


def d(port, proto="tcp", loop=False): return {"proto": proto, "port": port, "addr": "x", "loopback": loop}


def test_undocumented_open_ports_are_listed_and_loopback_is_ignored():
    ctx, a = run([d(22), d(443), d(5900), d(53, loop=True), d(5353, "udp")], expect="5353/udp,5900/tcp")
    assert sorted(ctx.outputs["undocumented"]) == ["5353/udp", "5900/tcp"] and all(x.ok for x in a) and ctx.emit[0]["status"] == "fail"


def test_unexpected_extra_port_fails_the_check():
    ctx, a = run([d(22), d(8080)], expect="")
    assert not all(x.ok for x in a)


def test_clean_list_passes_and_reports_closed_documented_ports():
    ctx, a = run([d(22), d(443)])
    assert all(x.ok for x in a) and "623/udp" in ctx.outputs["documented_closed"] and ctx.emit[0]["status"] == "ok"


def test_a_socket_seen_in_only_one_look_is_transient_and_not_a_door():
    steady = [d(22), d(443)]
    ctx, a = run(None, looks=[steady, steady + [d(38512, "udp")], steady])
    assert ctx.outputs["undocumented"] == [] and ctx.outputs["transient"] == ["38512/udp"] and all(x.ok for x in a)


def test_a_socket_present_in_every_look_is_a_door():
    ctx, a = run(None, looks=[[d(22), d(8080)]] * 3)
    assert ctx.outputs["undocumented"] == ["8080/tcp"] and not all(x.ok for x in a)
