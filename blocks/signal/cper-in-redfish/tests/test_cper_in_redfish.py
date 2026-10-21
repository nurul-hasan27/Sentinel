"""signal/cper-in-redfish — unit test against a fake bench (the live proof is the story named in the block README)."""
import asyncio, importlib.util
from pathlib import Path
from types import SimpleNamespace

_P = Path(__file__).resolve().parents[1] / "block.py"
_spec = importlib.util.spec_from_file_location("cper_in_redfish", _P); blockmod = importlib.util.module_from_spec(_spec); _spec.loader.exec_module(blockmod)


class Events(list):
    def __call__(self, **k): self.append(k)


def run(bench, params, **ctx_extra):
    emitted = Events()
    ctx = SimpleNamespace(bench=bench, emit=emitted, emitter=SimpleNamespace(events=ctx_extra.get("events", [])), run_dir=ctx_extra.get("run_dir", Path("/tmp")), outputs={})
    blk = blockmod.Impl()
    ctx.outputs = asyncio.run(blk.run(ctx, params))
    return ctx, emitted, asyncio.run(blk.verify(ctx, params))


from accelerator import cper


class Client:
    def __init__(self, raw): self.raw = raw
    async def get(self, uri): return SimpleNamespace(status_code=200, content=self.raw)


class Redfish:
    def __init__(self, entry, raw): self.entry, self.client = entry, Client(raw)
    async def get(self, uri):
        members = [self.entry] if self.entry else []
        return {"status": 200, "latency_ms": 5, "body": {"Members": members}}


def entry_for(rec, seq, severity="Critical", amd_ok=True):
    fields = {f.name: f.value for f in cper.decode_record(rec)}
    s = {"FirmwareId": fields["section[0].firmware_id"], "AcaStatus": fields["section[0].aca_status"], "StatusValid": fields["section[0].status.valid"],
         "StatusUncorrected": fields["section[0].status.uncorrected"], "Address": fields["section[0].address"], "Ipid": fields["section[0].ipid"],
         "Syndrome": fields["section[0].syndrome"] if amd_ok else "0xbad", "SectionType": fields["section[0].type"]}
    hdr = {"recordID": seq, "notificationType": {"type": fields["notification_type"]}, "recordLength": fields["record_length"]}
    return {"@odata.id": "/redfish/v1/x/Entries/2", "Severity": severity, "CPER": {"Oem": {"OpenBMC": {"header": hdr}, "SentinelAmd": {"Sections": [s]}}},
            "Links": {"RelatedLogEntries": [{"@odata.id": "/redfish/v1/x/Raw/2"}]}}


class Bench:
    def __init__(self, entry, raw, rec):
        self.sent_records = {77: ("hbm_uncorrectable", rec)}; self.redfish = Redfish(entry, raw); self.events = []
    def ssh_event(self, *a, **k): self.events.append((a, k))


def go(entry_kwargs=None, raw=None, none=False):
    rec = cper.build_record("hbm_uncorrectable", 77)
    entry = None if none else entry_for(rec, 77, **(entry_kwargs or {}))
    ctx, em, a = run(Bench(entry, rec if raw is None else raw, rec), {"wait_s": 1, "record_id": 0})
    return ctx, a


def test_everything_equal_passes():
    ctx, a = go()
    assert ctx.outputs["fields_match"] and ctx.outputs["raw_identical"] and all(x.ok for x in a)


def test_a_decoded_field_that_differs_fails():
    ctx, a = go({"amd_ok": False})
    assert not ctx.outputs["fields_match"] and not all(x.ok for x in a)


def test_wrong_severity_and_changed_raw_bytes_fail():
    ctx, a = go({"severity": "OK"})
    assert not ctx.outputs["severity_match"] and not all(x.ok for x in a)
    ctx, a = go(raw=b"tampered")
    assert not ctx.outputs["raw_identical"] and not all(x.ok for x in a)


def test_no_entry_at_all():
    ctx, a = go(none=True)
    assert not ctx.outputs["entry_found"] and not all(x.ok for x in a)
