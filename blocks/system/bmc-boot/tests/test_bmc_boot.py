"""system/bmc-boot — unit test against a fake bench (the live proof is the story named in the block README)."""
import asyncio, importlib.util, itertools
from pathlib import Path
from types import SimpleNamespace

_P = Path(__file__).resolve().parents[1] / "block.py"
_spec = importlib.util.spec_from_file_location("bmc_boot", _P); blockmod = importlib.util.module_from_spec(_spec); _spec.loader.exec_module(blockmod)


class Events(list):
    def __call__(self, **k): self.append(k)


def run(bench, params, **ctx_extra):
    emitted = Events()
    ctx = SimpleNamespace(bench=bench, emit=emitted, emitter=SimpleNamespace(events=ctx_extra.get("events", [])), run_dir=Path("/tmp"), outputs={})
    blk = blockmod.Impl()
    ctx.outputs = asyncio.run(blk.run(ctx, params))
    return ctx, emitted, asyncio.run(blk.verify(ctx, params))

class Bench:
    def __init__(self): self.calls = []
    async def start_qemu(self, xip, lanes=False): self.calls.append(("start", xip, lanes))
    async def wait_redfish(self, t): self.calls.append(("wait", t))
    async def open_ssh_probes(self): self.calls.append(("ssh",))


def test_boot_starts_qemu_then_waits_for_redfish_then_opens_probes():
    b = Bench()
    ctx, em, a = run(b, {"timeout_s": 120, "execute_in_place": "off", "lanes": "serial"})
    assert [c[0] for c in b.calls] == ["start", "wait", "ssh"] and b.calls[0][2] == "serial" and b.calls[1][1] == 120
    assert ctx.outputs["redfish_ready"] is True and all(x.ok for x in a)
    assert em and em[0]["title_plain"] == "Starting the emulated BMC"
