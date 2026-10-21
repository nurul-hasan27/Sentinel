"""shield/bad-image - unit test against a fake bench (the live proof is story E18)."""
import asyncio, importlib.util, sys
from pathlib import Path
from types import SimpleNamespace
import pytest

_P = Path(__file__).resolve().parents[1] / "block.py"
_spec = importlib.util.spec_from_file_location("bad_image_block", _P); blockmod = importlib.util.module_from_spec(_spec); _spec.loader.exec_module(blockmod)
from sentinel.shield import packages

pytestmark = pytest.mark.skipif(not (packages.OUR_PRIV.exists() and packages.UPSTREAM_PRIV.exists()), reason="bench keys not generated")


class Events(list):
    def __call__(self, **k): self.append(k)


class Client:
    def __init__(self, status, rf): self.status, self.rf = status, rf
    async def post(self, uri, files):
        self.rf.posted = True
        return SimpleNamespace(status_code=self.status)


class Redfish:
    def __init__(self, status, adds):
        self.posted, self.adds, self.marker = False, adds, None
        self.client = Client(status, self)
    async def get(self, uri):
        if uri.endswith("FirmwareInventory"):
            ids = ["base"] + (self.adds if self.posted else [])
            return {"status": 200, "body": {"Members": [{"@odata.id": f"/redfish/v1/UpdateService/FirmwareInventory/{i}"} for i in ids]}}
        if "FirmwareInventory/" in uri:
            vid = uri.rsplit("/", 1)[-1]
            return {"status": 200, "body": {"Version": f"sentinel-{FORM[0]}-1000" if (vid in self.adds and self.posted) else "running", "Status": {"Health": "OK"}}}
        return {"status": 200, "body": {}}


class Bench:
    def __init__(self, status=202, adds=("new1",), activation="Active", services="active\nactive\n"):
        self.redfish, self.conn, self.activation, self.services, self.sunk = Redfish(status, list(adds)), object(), activation, services, []
    def sink(self, r): self.sunk.append(r)
    async def ssh(self, cmd):
        if "Activation" in cmd and "systemctl" not in cmd:
            return (0, f's "xyz.openbmc_project.Software.Activation.Activations.{self.activation}"') if self.activation else (1, "Unknown object")
        return 0, self.services


FORM = ['bitflip']


def run(bench, params, monkeypatch=None):
    ctx = SimpleNamespace(bench=bench, emit=Events(), run_dir=Path("/tmp"), outputs={})
    p = {"form": "bitflip", "expect": "refused", "wait_s": 3, **params}
    FORM[0] = p["form"]
    blockmod.time.time = lambda: 1000.0
    blk = blockmod.Impl(); ctx.outputs = asyncio.run(blk.run(ctx, p))
    return ctx, asyncio.run(blk.verify(ctx, p))


def test_accepted_package_is_reported_as_accepted_with_its_activation_state():
    ctx, a = run(Bench(activation="Active"), {"expect": "accepted"})
    assert ctx.outputs["outcome"] == "accepted" and all(x.ok for x in a)


def test_failed_activation_counts_as_refused():
    ctx, a = run(Bench(activation="Failed"), {"expect": "refused"})
    assert ctx.outputs["outcome"] == "refused" and all(x.ok for x in a)


def test_upload_error_and_no_new_entry_are_refusals():
    ctx, a = run(Bench(status=500), {})
    assert ctx.outputs["outcome"] == "refused" and "HTTP 500" in ctx.outputs["reason"]
    ctx, a = run(Bench(adds=()), {})
    assert ctx.outputs["outcome"] == "refused" and "dropped" in ctx.outputs["reason"]


def test_wrong_expectation_and_unhealthy_service_fail():
    ctx, a = run(Bench(activation="Active"), {"expect": "refused"})
    assert not a[0].ok
    ctx, a = run(Bench(activation="Failed", services="active\ninactive\n"), {})
    assert not a[1].ok


def test_classify_reads_the_update_managers_own_lines():
    c = blockmod.classify
    assert c("x Signature Validation failed for image version.\n y image ready; need reboot")[0] == "refused"
    assert c("An error occurred during untar.")[0] == "refused"
    assert c("An error when reading the Manifest file.")[0] == "refused"
    assert c("BMC image ready; need reboot to get activated.")[0] == "accepted"
    assert c("nothing interesting")[0] == "unknown"
