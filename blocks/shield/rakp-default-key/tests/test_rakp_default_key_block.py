"""shield/rakp-default-key - unit test against a fake bench (the live proof is story E16)."""
import asyncio, importlib.util
from pathlib import Path
from types import SimpleNamespace

_P = Path(__file__).resolve().parents[1] / "block.py"
_spec = importlib.util.spec_from_file_location("rakp_block", _P); blockmod = importlib.util.module_from_spec(_spec); _spec.loader.exec_module(blockmod)
from sentinel.shield import secrets


_real_sleep = asyncio.sleep


async def fast_sleep(_s): await _real_sleep(0)


class Events(list):
    def __call__(self, **k): self.append(k)


class Bench:
    def __init__(self, open_before=True, closes_after_patch=True):
        self.open, self.closes, self.patched, self.sunk = open_before, closes_after_patch, False, []
        self.redfish = SimpleNamespace(get=self.get, client=SimpleNamespace(patch=self.patch))
    async def get(self, uri): return {"status": 200, "body": {"IPMI": {"ProtocolEnabled": self.open and not self.patched}}}
    async def patch(self, uri, json):
        return SimpleNamespace(status_code=405)
    async def ssh(self, cmd):
        self.patched = True
        return 0, "inactive"
    async def listening_ports(self):
        up = self.open and not (self.patched and self.closes)
        return [{"proto": "udp", "port": 623, "loopback": False}] if up else [{"proto": "tcp", "port": 22, "loopback": False}]
    def sink(self, r): self.sunk.append(r)


def run(bench, params, monkeypatch, const=True):
    monkeypatch.setattr(blockmod.secrets, "scan_rootfs", lambda t: [secrets.Hit("ipmi-default-key-constant", "/usr/bin/netipmid", "high", "x", "abc123")] if const else [])
    monkeypatch.setattr(blockmod, "rootfs_tar", lambda image: Path(__file__))          # any existing file
    ctx = SimpleNamespace(bench=bench, emit=Events(), run_dir=Path("/tmp"), outputs={})
    p = {"image": "default", "mitigate": "none", "expect_constant": True, "expect_port_open": True, "expect_port_open_after": "", **params}
    blk = blockmod.Impl(); ctx.outputs = asyncio.run(blk.run(ctx, p))
    return ctx, asyncio.run(blk.verify(ctx, p))


def test_default_image_shows_constant_and_open_port_without_touching_anything(monkeypatch):
    b = Bench(); ctx, a = run(b, {}, monkeypatch)
    assert all(x.ok for x in a) and not b.patched and ctx.outputs["fingerprint"] == "abc123"


def test_switching_ipmi_off_closes_the_port(monkeypatch):
    b = Bench(); monkeypatch.setattr(blockmod.asyncio, "sleep", fast_sleep)
    ctx, a = run(b, {"mitigate": "stop-units", "expect_port_open_after": "closed"}, monkeypatch)
    assert b.patched and ctx.outputs["port_open_after"] is False and all(x.ok for x in a)


def test_a_switch_that_does_not_close_the_port_fails_the_check(monkeypatch):
    b = Bench(closes_after_patch=False); monkeypatch.setattr(blockmod.asyncio, "sleep", fast_sleep)
    ctx, a = run(b, {"mitigate": "stop-units", "expect_port_open_after": "closed"}, monkeypatch)
    assert not all(x.ok for x in a)


def test_hardened_image_has_neither_constant_nor_port(monkeypatch):
    b = Bench(open_before=False); ctx, a = run(b, {"image": "hardened", "expect_constant": False, "expect_port_open": False}, monkeypatch, const=False)
    assert all(x.ok for x in a) and not b.patched
