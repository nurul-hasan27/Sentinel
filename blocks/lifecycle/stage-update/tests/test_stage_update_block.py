"""lifecycle/stage-update — unit test with a fake bench: what the block uploads, what it starts, how it reads the outcome."""
import asyncio, importlib.util, json
from pathlib import Path
from types import SimpleNamespace

_P = Path(__file__).resolve().parents[1] / "block.py"
_spec = importlib.util.spec_from_file_location("lifecycle_stage_update", _P); blockmod = importlib.util.module_from_spec(_spec); _spec.loader.exec_module(blockmod)


class Events(list):
    def __call__(self, **k): self.append(k)


class FakeBench:
    def __init__(self, entries_after_start):
        self.uploads, self.cmds, self._after, self.started = {}, [], entries_after_start, False
        self.devices = {"serial-a": SimpleNamespace(banks=SimpleNamespace(version="1.0.0"), fw_events=[])}
        self.conn = SimpleNamespace(run=self._run)
    async def _run(self, cmd, input=None, encoding=None, check=False):
        self.uploads[cmd.split("/")[-1]] = input; return SimpleNamespace(exit_status=0, stderr=b"")
    async def ssh(self, cmd):
        self.cmds.append(cmd)
        if "start_update" in cmd: self.started = True; return 0, 'o "/xyz/openbmc_project/software/x"\n'
        if cmd.strip() == "date +%s": return 0, "2000000000\n"
        return 0, ""
    async def ledger_lines(self):
        base = [json.dumps({"index": 0, "type": "daemon_started", "body": {}})]
        return base + ([json.dumps(e) for e in self._after] if self.started else [])


def run(bench, params):
    ctx = SimpleNamespace(bench=bench, emit=Events(), outputs={})
    blk = blockmod.Impl(); ctx.outputs = asyncio.run(blk.run(ctx, params)); return ctx, asyncio.run(blk.verify(ctx, params))


P = {"version": "1.1.0", "form": "good", "staged": False, "wait_s": 5, "expect_outcome": "", "release": "signed", "payload_kib": 16, "force": False}


def test_uploads_new_and_rollback_packages_and_reports_activation():
    b = FakeBench([{"index": 1, "type": "update_activated", "body": {}}, {"index": 2, "type": "verdict", "body": {"kind": "attestation", "recommendation": "trusted"}}])
    ctx, a = run(b, {**P, "expect_outcome": "activated"})
    assert set(b.uploads) == {"incoming.pldm", "incoming.version", "rollback.pldm", "rollback.version", "release.json"}
    rel = json.loads(b.uploads["release.json"])                                                  # the signer listed the new package and the way back
    import hashlib
    assert {e["version"] for e in rel["releases"]} == {"1.1.0", "1.0.0"} and "signature" in rel
    assert {e["sha256"] for e in rel["releases"]} >= {hashlib.sha256(b.uploads["incoming.pldm"]).hexdigest()}
    assert b.uploads["incoming.version"] == b"1.1.0" and b.uploads["rollback.version"] == b"1.0.0"
    assert any("start_update /var/lib/sentinel/packages/incoming.pldm Immediate" in c for c in b.cmds)
    assert ctx.outputs["outcome"] == "activated" and all(x.ok for x in a if "outcome" in x.name)


def test_staged_uses_on_reset_and_gate_refusal_is_recognised():
    b = FakeBench([{"index": 1, "type": "update_failed", "body": {"stage": "gate", "verdict": "defer"}}])
    ctx, a = run(b, {**P, "staged": True, "expect_outcome": "refused_gate"})
    assert any(" OnReset" in c for c in b.cmds)
    assert ctx.outputs["outcome"] == "refused_gate" and all(x.ok for x in a)


def test_timeout_is_reported_and_fails_the_expectation():
    b = FakeBench([])
    ctx, a = run(b, {**P, "wait_s": 1, "expect_outcome": "activated"})
    assert ctx.outputs["outcome"] == "timeout" and not all(x.ok for x in a)


def test_release_forms_are_published_wrongly_on_purpose_and_a_release_refusal_is_recognised():
    b = FakeBench([{"index": 1, "type": "update_failed", "body": {"stage": "release", "reason": "unsigned"}}])
    ctx, a = run(b, {**P, "release": "unsigned", "expect_outcome": "refused_release"})
    assert "signature" not in json.loads(b.uploads["release.json"])
    assert ctx.outputs["outcome"] == "refused_release" and all(x.ok for x in a)


def test_a_modified_package_is_not_the_file_that_was_signed():
    import hashlib
    b = FakeBench([{"index": 1, "type": "update_failed", "body": {"stage": "release", "reason": "unlisted"}}])
    run(b, {**P, "release": "modified-package", "expect_outcome": "refused_release"})
    listed = {e["sha256"] for e in json.loads(b.uploads["release.json"])["releases"]}
    assert hashlib.sha256(b.uploads["incoming.pldm"]).hexdigest() not in listed


def test_release_none_publishes_nothing():
    b = FakeBench([{"index": 1, "type": "update_failed", "body": {"stage": "release", "reason": "bad-list"}}])
    run(b, {**P, "release": "none", "expect_outcome": "refused_release"})
    assert "release.json" not in b.uploads and any("rm -f /etc/sentinel/trust/release.json" in c for c in b.cmds)
