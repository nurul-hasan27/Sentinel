"""test_witness.py — the off-box ledger witness: what it accepts, what it calls tampering, and that silence is not tampering.
Plain English: builds ledgers the way the BMC does (Python re-implementation of the same format) and shows the witness accepts an honest, growing ledger and raises a
lasting alarm when the BMC's ledger is deleted, cut short, rewritten, re-signed by another key or has a broken chain; a quiet BMC is only "silent". Test keys only.
Docs: docs/adr/0037-ledger-witness-and-checkpoints.md."""
import base64, json, hashlib
import pytest
from cryptography.hazmat.primitives.asymmetric import ed25519
from sentinel import ledger_verify as LV
from witness.witness import Witness


class Clock:
    t = 1000.0
    def __call__(self): return self.t


class Bmc:
    """A pretend BMC ledger in the real format (RFC 9162 leaves, C2SP signed note)."""
    def __init__(self, key=None):
        self.key = key or ed25519.Ed25519PrivateKey.generate(); self.entries = []
    @property
    def pub_hex(self): return self.key.public_key().public_bytes_raw().hex()
    def append(self, typ="event", body=None):
        prev = self.entries[-1]["hash"] if self.entries else LV.ZERO
        e = {"index": len(self.entries), "ts": "2026-10-22T10:00:00Z", "type": typ, "body": body or {"n": len(self.entries)}, "prev_hash": prev}
        e["hash"] = LV.entry_hash(e); self.entries.append(e); return e
    def note(self, n=None):
        n = len(self.entries) if n is None else n
        root = LV.merkle_root([bytes.fromhex(e["hash"]) for e in self.entries[:n]])
        text = f"sentinel-ledger\n{n}\n{base64.b64encode(root).decode()}\n"
        sig = self.key.sign(text.encode()); pub = self.key.public_key().public_bytes_raw()
        return text + "\n— sentinel-ledger " + base64.b64encode(LV.note_key_id("sentinel-ledger", pub) + sig).decode() + "\n"
    def submit_to(self, w, from_size=None, n=None):
        have = w.state()["size"] if from_size is None else from_size
        n = len(self.entries) if n is None else n
        return w.submit({"origin": "sentinel-ledger", "note": self.note(n), "from_size": have, "entries": self.entries[have:n]})


@pytest.fixture
def setup():
    clk = Clock(); b = Bmc()
    for _ in range(5): b.append()
    w = Witness(b.pub_hex, clock=clk, silence_limit_s=30)
    return b, w, clk


def kinds(w): return [a["kind"] for a in w.state()["alarms"]]


def test_an_honest_growing_ledger_is_accepted_and_cosigned(setup):
    b, w, clk = setup
    code, r = b.submit_to(w)
    assert code == 200 and r["size"] == 5 and w.state()["size"] == 5 and not w.state()["tamper"]
    b.append(); b.append(); clk.t += 5
    code, r = b.submit_to(w)
    assert code == 200 and r["size"] == 7
    code, r = b.submit_to(w)                                                  # a heartbeat with nothing new
    assert code == 200 and not kinds(w)
    cos = r["cosignature"]; assert cos.startswith("— sentinel-witness ")
    wpub = bytes.fromhex(w.state()["witness_key"])
    raw = base64.b64decode(cos.split(" ", 2)[2]); text = b.note().partition("\n\n")[0] + "\n"
    w.key.public_key().verify(raw[4:], text.encode())                          # raises if the witness signature is wrong


def test_silence_is_flagged_but_not_tampering_and_clears_when_the_bmc_returns(setup):
    b, w, clk = setup
    b.submit_to(w); clk.t += 100
    st = w.state(); assert st["silent"] and not st["tamper"]
    b.append(); code, _ = b.submit_to(w)                                       # an honest restart: the same ledger, continued
    assert code == 200 and not w.state()["silent"] and not kinds(w)


def test_a_deleted_and_recreated_ledger_is_a_lasting_alarm(setup):
    b, w, clk = setup
    b.submit_to(w)
    fresh = Bmc(b.key); fresh.append()                                          # same key, empty history
    code, r = fresh.submit_to(w)
    assert code == 422 and kinds(w) in (["history-rewritten"], ["rollback"])
    assert w.state()["tamper"] and w.state()["size"] == 5                      # the witness's copy is untouched
    clk.t += 1; code, _ = b.submit_to(w)
    assert w.state()["tamper"]                                                 # the original continues but the alarm stays until a person acknowledges


def test_cutting_off_the_tail_is_a_rollback(setup):
    b, w, clk = setup
    b.submit_to(w)
    cut = Bmc(b.key); cut.entries = b.entries[:3]
    code, r = cut.submit_to(w, from_size=5, n=3)
    assert code == 422 and kinds(w) == ["rollback"]


def test_rewriting_history_with_the_same_key_is_caught(setup):
    b, w, clk = setup
    b.submit_to(w)
    forged = Bmc(b.key)
    for i in range(5):
        forged.append(body={"n": i, "edited": i == 2})                         # entry 2 differs; everything after is re-hashed consistently
    forged.append()
    code, r = forged.submit_to(w, from_size=5, n=6)
    assert code == 422 and kinds(w)[0] in ("root-mismatch", "history-rewritten", "chain-break")
    assert w.state()["size"] == 5


def test_another_key_is_refused(setup):
    b, w, clk = setup
    other = Bmc(); 
    for _ in range(5): other.append()
    code, r = other.submit_to(w)
    assert code == 422 and kinds(w) == ["bad-signature"] and w.state()["size"] == 0


def test_broken_chains_and_bad_lines_are_refused(setup):
    b, w, clk = setup
    b.submit_to(w); b.append()
    e = dict(b.entries[-1]); e["prev_hash"] = "00" * 32
    code, _ = w.submit({"origin": "sentinel-ledger", "note": b.note(), "from_size": 5, "entries": [e]})
    assert code == 422 and kinds(w) == ["chain-break"]
    w.ack()
    e2 = dict(b.entries[-1]); e2["body"] = {"n": "edited"}                      # content no longer matches its hash
    code, _ = w.submit({"origin": "sentinel-ledger", "note": b.note(), "from_size": 5, "entries": [e2]})
    assert code == 422 and kinds(w) == ["chain-break"]


def test_missing_lines_make_the_witness_ask_again_not_alarm(setup):
    b, w, clk = setup
    b.submit_to(w); b.append(); b.append()
    code, r = w.submit({"origin": "sentinel-ledger", "note": b.note(), "from_size": 5, "entries": b.entries[5:6]})   # one line short
    assert code == 409 and r["need_from"] == 5 and not kinds(w)
    code, r = b.submit_to(w, from_size=0)                                       # an out-of-date starting point
    assert code == 409 and not kinds(w)


def test_a_person_can_acknowledge_alarms(setup):
    b, w, clk = setup
    b.submit_to(w); cut = Bmc(b.key); cut.entries = b.entries[:2]; cut.submit_to(w, from_size=5, n=2)
    assert w.state()["tamper"]
    assert w.ack()["acknowledged"] == 1 and not w.state()["tamper"]


@pytest.mark.parametrize("junk", [{}, {"origin": "sentinel-ledger"}, {"origin": "sentinel-ledger", "note": 5, "from_size": "x", "entries": None}, {"origin": "x"},
                                  {"origin": "sentinel-ledger", "note": "garbage", "from_size": 0, "entries": []}])
def test_garbage_never_crashes_the_witness(setup, junk):
    b, w, clk = setup
    code, r = w.submit(junk)
    assert code in (409, 422) and w.state()["size"] == 0


def test_the_same_complaint_repeated_every_few_seconds_is_counted_not_listed_again(setup):
    b, w, clk = setup
    b.submit_to(w); cut = Bmc(b.key); cut.entries = b.entries[:2]
    for _ in range(4):
        cut.submit_to(w, from_size=5, n=2)
    al = w.state()["alarms"]
    assert len(al) == 1 and al[0]["count"] == 4 and al[0]["kind"] == "rollback"


def test_silence_beyond_a_restart_becomes_a_lasting_alarm_that_an_honest_return_does_not_clear(setup):
    b, w, clk = setup
    b.submit_to(w); clk.t += 100
    assert w.state()["silent"] and not w.state()["tamper"]                       # a restart: silent, no alarm
    clk.t += 400                                                                  # 500 s without a word: not a restart any more
    st = w.state()
    assert st["tamper"] and [a["kind"] for a in st["alarms"]] == ["heartbeat-lost"]
    b.append(); code, _ = b.submit_to(w)                                          # the BMC returns and continues honestly
    assert code == 200 and w.state()["tamper"]                                    # the alarm stays until a person acknowledges it
    assert w.ack()["acknowledged"] == 1 and not w.state()["tamper"]


def test_alarms_cannot_grow_without_limit(setup):
    b, w, clk = setup
    for i in range(w.MAX_ALARMS + 50):
        w.submit({"origin": f"other-{i}"})
    st = w.state()
    assert len(st["alarms"]) == w.MAX_ALARMS and st["alarm_overflow"] == 50


def test_there_is_no_network_endpoint_to_clear_alarms_and_a_bad_content_length_does_not_hang():
    import http.client
    from witness.witness import WitnessServer
    b = Bmc(); w = Witness(b.pub_hex); srv = WitnessServer(w, port=0, host="127.0.0.1").start()
    try:
        w.submit({"origin": "x"})
        assert w.state()["tamper"]
        c = http.client.HTTPConnection("127.0.0.1", srv.port, timeout=3); c.request("POST", "/ack", body=b"{}"); r = c.getresponse(); r.read()
        assert r.status == 404 and w.state()["tamper"]                             # the party the alarm is about cannot clear it
        c = http.client.HTTPConnection("127.0.0.1", srv.port, timeout=3)
        c.putrequest("POST", "/submit"); c.putheader("Content-Length", "-5"); c.endheaders()
        r = c.getresponse(); r.read()
        assert r.status == 400
    finally:
        srv.stop()
