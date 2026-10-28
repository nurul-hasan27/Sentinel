"""trust/tpm-key-check - unit test with a fake bench: each mode asks the right commands and the assertions follow the answers."""
import asyncio, importlib.util
from pathlib import Path
from types import SimpleNamespace

_P = Path(__file__).resolve().parents[1] / "block.py"
_spec = importlib.util.spec_from_file_location("trust_tpm_key_check", _P); blockmod = importlib.util.module_from_spec(_spec); _spec.loader.exec_module(blockmod)


class Events(list):
    def __call__(self, **k): self.append(k)


class FakeBench:
    def __init__(self, pub="aa" * 32, src="tpm-sealed", key_file="absent", blobs=2, unavailable=0, holds='as 0'):
        self.pub, self.src, self.key_file, self.blobs, self.unavailable, self.holds, self.cmds = pub, src, key_file, blobs, unavailable, holds, []
    async def ssh(self, cmd):
        self.cmds.append(cmd)
        if " PublicKey " in cmd: return 0, f's "{self.pub}"'
        if " KeySource " in cmd: return 0, f's "{self.src}"'
        if " Holds " in cmd: return 0, self.holds
        if "echo present" in cmd: return 0, self.key_file
        if "wc -l" in cmd: return 0, str(self.blobs)
        if "grep -c" in cmd: return 0, str(self.unavailable)
        return 0, ""


def run(bench, **params):
    p = {"mode": "enable", "wait_s": 10, **params}
    ctx = SimpleNamespace(bench=bench, emit=Events()); blk = blockmod.Impl()
    ctx.outputs = asyncio.run(blk.run(ctx, p))
    return ctx, asyncio.run(blk.verify(ctx, p))


def test_enable_passes_when_the_key_moved_and_the_public_key_is_the_same():
    ctx, a = run(FakeBench(src="tpm-migrated"), mode="enable")
    assert all(x.ok for x in a), [x for x in a if not x.ok]


def test_enable_fails_when_the_public_key_changed():
    b = FakeBench(src="tpm-migrated")
    ctx = SimpleNamespace(bench=b, emit=Events()); blk = blockmod.Impl()
    asyncio.run(blk.run(ctx, {"mode": "enable", "wait_s": 10}))
    b.pub = "bb" * 32
    ctx.outputs = asyncio.run(blk.run(ctx, {"mode": "restart", "wait_s": 10}))
    a = asyncio.run(blk.verify(ctx, {"mode": "restart", "wait_s": 10}))
    assert any(not x.ok and "same key" in x.name for x in a)


def test_tpm_clear_expects_no_key_an_entry_and_an_open_hold():
    ctx, a = run(FakeBench(src="none", pub="", unavailable=1, holds='as 1 "ledger-key-unavailable"'), mode="tpm-clear")
    assert all(x.ok for x in a), [x for x in a if not x.ok]
    assert any("tpm2_clear" in c for c in ctx.bench.cmds)


def test_a_new_key_file_or_replaced_blobs_fail_the_removal_check():
    ctx, a = run(FakeBench(src="none", pub="", key_file="present", blobs=0, unavailable=1, holds='as 1 "ledger-key-unavailable"'), mode="tpm-removed")
    failed = [x.name for x in a if not x.ok]
    assert "it did not make a new key file" in failed and "the sealed files were not replaced" in failed


def test_removed_mode_deletes_the_i2c_device():
    ctx, a = run(FakeBench(src="none", pub="", unavailable=1, holds='as 1 "ledger-key-unavailable"'), mode="tpm-removed")
    assert any("delete_device" in c for c in ctx.bench.cmds)
