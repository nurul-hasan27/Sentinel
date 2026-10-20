"""trust/attestation-verdict against a fake bench that serves a recorded-shape ledger (the live proof is stories E06–E09)."""
import asyncio, json, sys
from pathlib import Path
from types import SimpleNamespace
import importlib.util

P = Path(__file__).resolve().parents[1] / "block.py"
spec = importlib.util.spec_from_file_location("verdict_block", P); m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m)


def entry(i, typ, body):
    return json.dumps({"index": i, "type": typ, "body": body, "hash": "ab" * 32, "prev_hash": "00" * 32, "ts": "2026-10-21T00:00:00Z"})


class FakeBench:
    def __init__(self, ledger, seen=(), devices=("serial-a",)):
        self._ledger, self._spdm_seen, self.devices, self.events = ledger, set(seen), {d: None for d in devices}, []
    async def ledger_lines(self): return self._ledger
    def ssh_event(self, *a, **k): self.events.append((a, k))


def run(ledger, params, seen=(), devices=("serial-a",), tmp=Path("/tmp")):
    p = {"expect_verdict": "", "expect_failed_step": "", "expect_mismatched": "", "expect_count": 1, "expect_verdicts": "", "expect_verdict_set": "", "expect_max_trusted": -1, "journal_contains": "", "wait_s": 2}
    p.update(params)
    ctx = SimpleNamespace(bench=FakeBench(ledger, seen, devices), run_dir=tmp)
    blk = m.Impl(); ctx.outputs = asyncio.run(blk.run(ctx, p))
    return ctx.outputs, asyncio.run(blk.verify(ctx, p))


def led(device, identity, measurements, verdict, rule, mism=()):
    return [entry(0, "attestation_received", {"device": device, "identity": identity, "measurements": measurements, "mismatched_blocks": list(mism), "refvals_sha256": "x" * 64}),
            entry(1, "verdict", {"kind": "attestation", "about": 0, "device": device, "recommendation": verdict, "rule": rule, "text": "t", "identity": identity, "measurements": measurements})]


def test_trusted_device():
    o, a = run(led("1_9", "success", "match", "trusted", "attest-trusted"), {"expect_verdict": "trusted"})
    assert all(x.ok for x in a) and o["verdicts"][0]["verdict"] == "trusted"


def test_stolen_certificate_is_refused_at_the_challenge_when_the_device_signed_something():
    o, a = run(led("1_9", "failed", "missing", "rejected", "attest-identity-failed"), {"expect_verdict": "rejected", "expect_failed_step": "CHALLENGE"}, seen={("serial-a", True, 0x03)})
    assert o["failed_step"] == "CHALLENGE" and all(x.ok for x in a)


def test_unknown_maker_is_refused_at_the_certificate_step_when_no_challenge_was_ever_reached():
    o, a = run(led("1_9", "failed", "missing", "rejected", "attest-identity-failed"), {"expect_verdict": "rejected", "expect_failed_step": "GET_CERTIFICATE"}, seen={("serial-a", True, 0x02)})
    assert o["failed_step"] == "GET_CERTIFICATE" and all(x.ok for x in a)


def test_tampered_firmware_names_the_changed_blocks():
    o, a = run(led("1_9", "success", "mismatch", "quarantine", "attest-measurements-mismatch", mism=(1, 2, 3, 4)), {"expect_verdict": "quarantine", "expect_mismatched": "1,2,3,4"})
    assert all(x.ok for x in a)
    o2, a2 = run(led("1_9", "success", "mismatch", "quarantine", "attest-measurements-mismatch", mism=(1, 2)), {"expect_mismatched": "1,2,3,4"})
    assert not all(x.ok for x in a2)


def test_no_verdict_is_what_an_unfixed_bmc_produces():
    o, a = run([], {"expect_verdict": "none", "wait_s": 1})
    assert all(x.ok for x in a) and o["verdicts"] == []
    o2, a2 = run(led("1_9", "success", "match", "trusted", "attest-trusted"), {"expect_verdict": "none", "wait_s": 1})
    assert not all(x.ok for x in a2)


def test_two_devices_are_judged_in_endpoint_order():
    ledger = led("1_9", "success", "match", "trusted", "attest-trusted") + [entry(2, "attestation_received", {"device": "1_10", "identity": "failed", "measurements": "missing", "mismatched_blocks": []}),
        entry(3, "verdict", {"kind": "attestation", "about": 2, "device": "1_10", "recommendation": "rejected", "rule": "attest-identity-failed", "text": "t", "identity": "failed", "measurements": "missing"})]
    o, a = run(ledger, {"expect_verdicts": "trusted,rejected", "expect_count": 2}, devices=("serial-a", "serial-b"))
    assert all(x.ok for x in a)
    o2, a2 = run(ledger, {"expect_verdicts": "rejected,trusted", "expect_count": 2}, devices=("serial-a", "serial-b"))
    assert not all(x.ok for x in a2)
