"""test_witness_roundtrip.py — the real C++ witness client (what the Coordinator runs) against the real Python witness, over real HTTP.
Plain English: an honest ledger grows and is confirmed; then the ledger file is deleted and started again (an attacker with root on the BMC), or its signing key
is replaced, or the end is cut off; the witness raises a lasting alarm each time and keeps its own copy. A restart that continues the same ledger raises none.
Test keys only. Docs: docs/adr/0037-ledger-witness-and-checkpoints.md, story E33."""
import json, subprocess
from pathlib import Path
import pytest
from cryptography.hazmat.primitives.asymmetric import ed25519
from witness.witness import Witness, WitnessServer

TOOL = Path(__file__).resolve().parents[2] / "bench/.cache/daemons-build/sentinel-coordinator/sentinel-witness-send"
pytestmark = pytest.mark.skipif(not TOOL.exists(), reason="build the C++ tools first: make cpp-build")


@pytest.fixture
def rig(tmp_path):
    key = ed25519.Ed25519PrivateKey.generate()
    kf = tmp_path / "ledger.key"; kf.write_text(key.private_bytes_raw().hex())
    w = Witness(key.public_key().public_bytes_raw().hex(), silence_limit_s=30)
    srv = WitnessServer(w, port=0, host="127.0.0.1").start()
    yield dict(w=w, port=srv.port, key=kf, ledger=tmp_path / "ledger.jsonl", tmp=tmp_path)
    srv.stop()


def send(rig, append=None, ledger=None, key=None):
    cmd = [str(TOOL), str(ledger or rig["ledger"]), str(key or rig["key"]), f"127.0.0.1:{rig['port']}"] + ([str(append)] if append is not None else [])
    r = subprocess.run(cmd, capture_output=True, text=True, timeout=60)
    return r.stdout.strip().split(" ", 3)


def test_an_honest_ledger_is_confirmed_and_grows_and_survives_a_restart(rig):
    assert send(rig, 12)[:3] == ["ok", "12", "12"]
    assert send(rig, 5)[:3] == ["ok", "17", "17"]                                  # a restarted Coordinator reads the same file and continues
    assert send(rig)[:3] == ["ok", "17", "17"]                                     # a heartbeat
    st = rig["w"].state()
    assert st["size"] == 17 and not st["tamper"] and st["last_note"].startswith("sentinel-ledger\n17\n")


def test_a_large_backlog_arrives_in_chunks(rig):
    r = send(rig, 1300)
    assert r[:3] == ["ok", "1300", "1300"] and rig["w"].state()["size"] == 1300


def test_deleting_the_ledger_and_starting_again_is_a_lasting_alarm(rig):
    send(rig, 20)
    rig["ledger"].unlink()
    r = send(rig, 3)                                                               # a fresh ledger with the same key
    assert r[0] == "tamper"
    st = rig["w"].state()
    assert st["tamper"] and st["size"] == 20 and st["alarms"][0]["kind"] in ("rollback", "history-rewritten")


def test_replacing_the_signing_key_is_refused(rig):
    send(rig, 10)
    rig["ledger"].unlink()
    other = rig["tmp"] / "other.key"
    other.write_text(ed25519.Ed25519PrivateKey.generate().private_bytes_raw().hex())
    r = send(rig, 10, key=other)
    assert r[0] == "tamper" and rig["w"].state()["alarms"][0]["kind"] == "bad-signature"


def test_cutting_the_tail_off_the_ledger_file_is_caught(rig):
    send(rig, 15)
    lines = rig["ledger"].read_text().splitlines()
    rig["ledger"].write_text("\n".join(lines[:9]) + "\n")                          # an attacker removes the last entries
    r = send(rig)
    assert r[0] == "tamper" and rig["w"].state()["alarms"][0]["kind"] == "rollback"


def test_rewriting_an_old_entry_is_caught_even_if_it_is_rehashed(rig):
    send(rig, 8)
    from sentinel import ledger_verify as LV
    lines = [json.loads(l) for l in rig["ledger"].read_text().splitlines()]
    prev = LV.ZERO
    for e in lines:                                                                # edit entry 3 and recompute every hash after it so the chain looks fine
        if e["index"] == 3: e["body"] = {"n": "edited"}
        e["prev_hash"] = prev; e["hash"] = LV.entry_hash(e); prev = e["hash"]
    rig["ledger"].write_text("\n".join(LV.canonical(e) for e in lines) + "\n")
    r = send(rig, 2)
    assert r[0] in ("tamper", "error") and rig["w"].state()["size"] == 8           # the witness keeps its copy; the C++ side either sends the lie (and is caught) or refuses to open it
    if r[0] == "tamper": assert rig["w"].state()["tamper"]


def test_an_unreachable_witness_is_reported_not_crashed(rig):
    cmd = [str(TOOL), str(rig["ledger"]), str(rig["key"]), "127.0.0.1:1", "3"]
    r = subprocess.run(cmd, capture_output=True, text=True, timeout=60)
    assert r.stdout.startswith("unreachable")
