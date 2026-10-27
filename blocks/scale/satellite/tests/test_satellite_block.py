"""scale/satellite - unit test with a fake bench: the satellite is started, the certificate and host name are installed on the main BMC, the source is registered and the prefix is found."""
import asyncio, importlib.util
from pathlib import Path
from types import SimpleNamespace

_P = Path(__file__).resolve().parents[1] / "block.py"
_spec = importlib.util.spec_from_file_location("scale_satellite", _P); blockmod = importlib.util.module_from_spec(_spec); _spec.loader.exec_module(blockmod)

PEM = "-----BEGIN CERTIFICATE-----\nMIIB\n-----END CERTIFICATE-----\n"


class Events(list):
    def __call__(self, **k): self.append(k)


class Resp:
    def __init__(self, status=200, js=None, headers=None): self.status_code, self._js, self.headers, self.text = status, js or {}, headers or {}, ""
    def json(self): return self._js


class FakeAgg:
    def __init__(self): self.managers = [{"@odata.id": "/redfish/v1/Managers/bmc"}]; self.posted = None
    async def get(self, path):
        if path == "/redfish/v1/Managers": return Resp(js={"Members": list(self.managers)})
        return Resp(js={"Members": []})
    async def post(self, path, json=None):
        self.posted = (path, json); self.managers.append({"@odata.id": "/redfish/v1/Managers/AbCd1234_bmc"})
        return Resp(201, headers={"Location": "/redfish/v1/AggregationService/AggregationSources/xyz"})
    async def delete(self, path): return Resp()


class FakeSat:
    p = {"ssh": 2232, "https": 2453}; state = "stopped"
    def start(self): self.state = "running"
    async def wait_redfish(self, t): return 77
    async def open_ssh(self): pass
    async def ssh(self, cmd): return 0, PEM


class FakeClient(FakeAgg):
    base_url = 'https://x'; auth = ('root', 'pw')
    async def aclose(self): pass


class FakeBench:
    c = {"bmc_user": "root", "bmc_password": "pw"}
    def __init__(self): self.redfish = SimpleNamespace(client=FakeClient()); self.sat = FakeSat(); self.cmds = []; self.events = []
    def add_satellite(self, n, image="current"): return self.sat
    async def ssh(self, cmd): self.cmds.append(cmd); return 0, "rc=0\n"
    def ssh_event(self, *a, **k): self.events.append(a)


def run(monkeypatch, **params):
    monkeypatch.setattr(blockmod, "subject_hash", lambda pem: "ac37a255")
    b = FakeBench()
    monkeypatch.setattr(blockmod.httpx, "AsyncClient", lambda **k: b.redfish.client); ctx = SimpleNamespace(bench=b, emit=Events(), outputs={})
    p = {"n": 1, "image": "current", "register": True, "replace_source": False, "timeout_s": 60, **params}
    blk = blockmod.Impl(); ctx.outputs = asyncio.run(blk.run(ctx, p)); return b, ctx, asyncio.run(blk.verify(ctx, p))


def test_certificate_and_host_name_are_installed_and_the_source_is_registered(monkeypatch):
    b, ctx, a = run(monkeypatch)
    assert any("/etc/ssl/certs/authority/ac37a255.0" in c for c in b.cmds) and any("10.0.2.2 testhost" in c for c in b.cmds)
    assert b.redfish.client.posted[1]["HostName"] == "https://testhost:2453" and b.redfish.client.posted[0].endswith("/AggregationSources")
    assert ctx.outputs["prefix"] == "AbCd1234" and ctx.outputs["source_id"] == "xyz" and ctx.outputs["registered"] and all(x.ok for x in a)


def test_without_register_nothing_is_installed(monkeypatch):
    b, ctx, a = run(monkeypatch, register=False)
    assert b.cmds == [] and b.redfish.client.posted is None and ctx.outputs["registered"] is False


def test_a_second_certificate_with_the_same_hash_gets_the_next_index(monkeypatch):
    monkeypatch.setattr(blockmod, "subject_hash", lambda pem: "ac37a255")
    b = FakeBench()
    monkeypatch.setattr(blockmod.httpx, "AsyncClient", lambda **k: b.redfish.client)
    async def ssh(cmd):
        b.cmds.append(cmd)
        return (0, "ac37a255.0\n") if cmd.startswith("ls /etc/ssl/certs/authority") else (0, "rc=0\n")
    b.ssh = ssh
    ctx = SimpleNamespace(bench=b, emit=Events(), outputs={})
    asyncio.run(blockmod.Impl().run(ctx, {"n": 2, "image": "current", "register": True, "replace_source": False, "timeout_s": 60}))
    assert any("/etc/ssl/certs/authority/ac37a255.1" in c for c in b.cmds)
