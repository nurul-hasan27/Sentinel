"""test_lifecycle_common.py — helpers shared by the lifecycle blocks (outcome from the ledger, device lookup, binary upload). Docs: blocks/lifecycle/stage-update/README.md."""
import asyncio, json
from types import SimpleNamespace
from sentinel.lifecycle import common as C


def e(i, typ, body=None): return {"index": i, "type": typ, "body": body or {}}


def test_outcome_from_ledger_entries():
    assert C.outcome_from([]) is None
    assert C.outcome_from([e(1, "decision")]) is None
    assert C.outcome_from([e(1, "update_staged")]) == "staged"
    assert C.outcome_from([e(1, "update_activated")]) is None                       # not decided until the new firmware has been judged
    trusted = e(2, "verdict", {"kind": "attestation", "recommendation": "trusted"})
    assert C.outcome_from([e(1, "update_activated"), trusted]) == "activated"
    assert C.outcome_from([e(1, "update_activated"), e(2, "verdict", {"kind": "attestation", "recommendation": "quarantine"})]) is None
    assert C.outcome_from([e(1, "update_failed", {"stage": "gate"})]) == "refused_gate"
    assert C.outcome_from([e(1, "update_activated"), e(2, "update_failed", {"stage": "post"})]) == "failed"
    assert C.outcome_from([e(1, "update_failed", {"stage": "device"})]) == "failed"
    assert C.outcome_from([e(1, "update_activated"), e(2, "update_rolled_back")]) == "rolled_back"


def test_since_filters_by_index_and_type():
    es = [e(1, "a"), e(2, "update_staged"), e(3, "b")]
    assert [x["index"] for x in C.since(es, 2)] == [2, 3]
    assert [x["index"] for x in C.since(es, 0, "update_staged")] == [2]


def test_wait_for_returns_when_predicate_holds_and_times_out_otherwise():
    class B:
        def __init__(self): self.n = 0
        async def ledger_lines(self):
            self.n += 1
            return [json.dumps(e(0, "x"))] + ([json.dumps(e(1, "update_staged"))] if self.n >= 2 else [])
    r, mine = asyncio.run(C.wait_for(B(), 1, C.outcome_from, 5, every_s=0.01))
    assert r == "staged" and [x["index"] for x in mine] == [1]
    r, _ = asyncio.run(C.wait_for(B(), 5, C.outcome_from, 0.05, every_s=0.01))
    assert r is None


def test_device_of_requires_firmware_banks():
    import pytest
    with pytest.raises(RuntimeError):
        C.device_of(SimpleNamespace(devices={}, accel=None))
    acc = SimpleNamespace(banks=object())
    assert C.device_of(SimpleNamespace(devices={"a": acc}, accel=None)) is acc


def test_put_file_uses_binary_stdin_and_reports_failure():
    calls = []
    class Conn:
        async def run(self, cmd, input=None, encoding=None, check=False):
            calls.append((cmd, input, encoding)); return SimpleNamespace(exit_status=0, stderr=b"")
    asyncio.run(C.put_file(SimpleNamespace(conn=Conn()), "/x/y", b"\x00\xff"))
    assert calls == [("cat > /x/y", b"\x00\xff", None)]
    class Bad:
        async def run(self, *a, **k): return SimpleNamespace(exit_status=1, stderr=b"read-only")
    import pytest
    with pytest.raises(RuntimeError):
        asyncio.run(C.put_file(SimpleNamespace(conn=Bad()), "/x/y", b"1"))


def test_ledger_leaves_out_a_half_written_last_line_but_not_a_bad_line_elsewhere():
    import asyncio
    from sentinel.lifecycle import common as C
    good = '{"index": 0, "type": "a", "body": {}}'
    class B:
        def __init__(self, seq): self.seq = list(seq)
        async def ledger_lines(self): return self.seq.pop(0) if len(self.seq) > 1 else self.seq[0]
    # the second read is complete: both lines are returned
    assert len(asyncio.run(C.ledger(B([[good, '{"index": 1, "ty'], [good, good]])))) == 2
    # still half written on the second read: only that last line is left out
    assert len(asyncio.run(C.ledger(B([[good, '{"index": 1, "ty']])))) == 1
    # a bad line in the middle is a real error
    import pytest
    with pytest.raises(Exception):
        asyncio.run(C.ledger(B([['{"bad', good]])))
