"""Cross-language proof: the ledger written by the C++ code is verified by independent Python code, and every kind of
tampering is caught at the right entry. Needs the C++ tool (make cpp-build)."""
import json, shutil, subprocess
from pathlib import Path
import pytest
from sentinel import ledger_verify as LV

ROOT = Path(__file__).resolve().parents[2]
TOOL = ROOT / "bench/.cache/coord-build/sentinel-ledger-tool"
pytestmark = pytest.mark.skipif(not TOOL.exists(), reason="build the C++ tool first: make cpp-build")


def run(*args):
    return subprocess.run([str(TOOL), *map(str, args)], capture_output=True, text=True, check=True).stdout


@pytest.fixture
def ledger(tmp_path):
    f, k = tmp_path / "l.jsonl", tmp_path / "key"
    run(f, k, "append", "cper_received", json.dumps({"severity": "fatal", "section_type": "AMD GPU non-standard error", "fields": {"é": "ü"}}))
    run(f, k, "append", "verdict", json.dumps({"recommendation": "drain", "n": 1}))
    run(f, k, "append", "hold_set", json.dumps({"hold": "drain-recommended"}))
    run(f, k, "checkpoint")                       # entry 3 (covers 0..2)
    run(f, k, "append", "decision", json.dumps({"verdict": "defer"}))
    run(f, k, "append", "decision", json.dumps({"verdict": "allow"}))
    pub = run(f, k, "pubkey").strip()
    return f, pub


def lines(f): return f.read_text().splitlines()
def write(f, ls): f.write_text("\n".join(ls) + "\n")


def test_cpp_written_ledger_verifies_in_python(ledger):
    f, pub = ledger
    r = LV.verify(lines(f), pub)
    assert r.ok and r.entries == 6 and r.checkpoints_ok == 1, r.summary()


def test_python_hash_equals_cpp_hash_for_every_entry(ledger):
    f, _ = ledger
    for l in lines(f):
        e = json.loads(l)
        assert LV.entry_hash(e) == e["hash"]


def test_edit_one_entry_is_flagged_at_that_entry(ledger):
    f, pub = ledger
    ls = lines(f); e = json.loads(ls[1]); e["body"]["recommendation"] = "ignore"; ls[1] = LV.canonical(e); write(f, ls)
    r = LV.verify(lines(f), pub)
    assert (r.ok, r.first_bad_index) == (False, 1) and "edited" in r.reason


def test_delete_an_entry_is_flagged_where_the_gap_is(ledger):
    f, pub = ledger
    ls = lines(f); del ls[1]; write(f, ls)
    r = LV.verify(lines(f), pub)
    assert (r.ok, r.first_bad_index) == (False, 1) and "removed" in r.reason


def test_reorder_two_entries_is_flagged(ledger):
    f, pub = ledger
    ls = lines(f); ls[4], ls[5] = ls[5], ls[4]; write(f, ls)
    r = LV.verify(lines(f), pub)
    assert not r.ok and r.first_bad_index == 4


def test_forger_who_rewrites_every_hash_is_caught_by_the_signed_checkpoint(ledger):
    f, pub = ledger
    es = [json.loads(l) for l in lines(f)]
    es[1]["body"]["recommendation"] = "ignore"
    prev = LV.ZERO
    for e in es:                                   # recompute the whole chain consistently
        e["prev_hash"] = prev; e["hash"] = LV.entry_hash(e); prev = e["hash"]
    write(f, [LV.canonical(e) for e in es])
    r = LV.verify(lines(f), pub)
    assert not r.ok and "signed checkpoint" in r.reason and r.first_bad_index == 3


def test_witness_locates_the_exact_entry_even_after_a_consistent_rewrite(ledger):
    f, pub = ledger
    witness = LV.make_witness(lines(f))
    es = [json.loads(l) for l in lines(f)]
    es[4]["body"]["verdict"] = "allow"             # after the checkpoint, so only the witness can tell
    prev = LV.ZERO
    for e in es:
        e["prev_hash"] = prev; e["hash"] = LV.entry_hash(e); prev = e["hash"]
    write(f, [LV.canonical(e) for e in es])
    assert LV.verify(lines(f), pub).ok               # internally consistent: nothing but the witness can see it
    r = LV.verify(lines(f), pub, witness)
    assert not r.ok and r.first_bad_index == 4 and "witness" in r.reason


def test_truncation_needs_the_witness(ledger):
    f, pub = ledger
    witness = LV.make_witness(lines(f))
    write(f, lines(f)[:5])
    assert LV.verify(lines(f), pub).ok               # stated limit: invisible without an outside copy
    r = LV.verify(lines(f), pub, witness)
    assert not r.ok and r.first_bad_index == 5 and "truncated" in r.reason


def test_forged_checkpoint_signature_is_rejected(ledger):
    f, pub = ledger
    ls = lines(f); e = json.loads(ls[3]); note = e["body"]["note"]; i = note.rindex(" ") + 1
    e["body"]["note"] = note[:i] + ("A" if note[i] != "A" else "B") + note[i + 1:]
    e["hash"] = LV.entry_hash(e); ls[3] = LV.canonical(e)
    prev = None
    es = [json.loads(l) for l in ls]
    for j in range(4, len(es)):
        es[j]["prev_hash"] = es[j - 1]["hash"]; es[j]["hash"] = LV.entry_hash(es[j])
    write(f, [LV.canonical(x) for x in es])
    r = LV.verify(lines(f), pub)
    assert not r.ok and r.first_bad_index == 3 and "signature" in r.reason


def test_wrong_public_key_is_rejected(ledger):
    f, _ = ledger
    other = "00" * 32
    r = LV.verify(lines(f), other)
    assert not r.ok and r.first_bad_index == 3


@pytest.mark.parametrize("bad", ['[1,2]', '"text"', '{"index":2}', '{"index":2,"prev_hash":null}', '5'])
def test_malformed_lines_name_the_entry_instead_of_crashing(ledger, bad):
    f, pub = ledger
    ls = lines(f); ls[2] = bad; write(f, ls)
    r = LV.verify(lines(f), pub)
    assert not r.ok and r.first_bad_index == 2


def test_checkpoint_with_garbage_note_is_flagged_not_a_crash(ledger):
    f, pub = ledger
    ls = lines(f); e = json.loads(ls[3]); e["body"]["note"] = "x\n\ny"; ls[3] = json.dumps(e); write(f, ls)
    r = LV.verify(lines(f), pub)
    assert not r.ok and r.first_bad_index == 3
