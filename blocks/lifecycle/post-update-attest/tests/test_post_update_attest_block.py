"""lifecycle/post-update-attest — unit tests of the ledger reading (the live proof is stories E20b and E22b)."""
import importlib.util
from pathlib import Path

_P = Path(__file__).resolve().parents[1] / "block.py"
_spec = importlib.util.spec_from_file_location("lifecycle_post_update_attest", _P); m = importlib.util.module_from_spec(_spec); _spec.loader.exec_module(m)


def ent(i, typ, body): return {"index": i, "type": typ, "body": body}


def test_latest_attestation_pairs_received_with_its_verdict():
    es = [ent(10, "attestation_received", {"measurements": "match", "matched_firmware_version": "1.1.0", "mismatched_blocks": []}),
          ent(11, "verdict", {"kind": "attestation", "recommendation": "trusted", "about": 10})]
    a = m.latest_attestation(es)
    assert a["found"] and a["verdict"] == "trusted" and a["matched_version"] == "1.1.0" and a["indexes"] == [10, 11]


def test_mismatch_is_quarantine_and_names_no_version():
    es = [ent(20, "attestation_received", {"measurements": "mismatch", "matched_firmware_version": "", "mismatched_blocks": [1, 2, 3, 4]}),
          ent(21, "verdict", {"kind": "attestation", "recommendation": "quarantine", "about": 20})]
    a = m.latest_attestation(es)
    assert a["verdict"] == "quarantine" and a["matched_version"] == "" and a["mismatched_blocks"] == [1, 2, 3, 4]


def test_not_found_until_the_verdict_exists():
    assert m.latest_attestation([])["found"] is False
    assert m.latest_attestation([ent(1, "attestation_received", {})])["found"] is False


def test_pick_finds_the_first_attestation_with_the_expected_verdict_even_if_a_later_one_differs():
    es = [ent(20, "attestation_received", {"measurements": "mismatch", "matched_firmware_version": ""}), ent(21, "verdict", {"kind": "attestation", "recommendation": "quarantine", "about": 20}),
          ent(30, "attestation_received", {"measurements": "match", "matched_firmware_version": "1.0.0"}), ent(31, "verdict", {"kind": "attestation", "recommendation": "trusted", "about": 30})]
    assert m.pick(es, "quarantine")["indexes"] == [20, 21]
    assert m.pick(es, "trusted")["matched_version"] == "1.0.0"
    assert m.pick(es, "any")["verdict"] == "trusted"
    assert m.pick(es[:1], "quarantine") is None
