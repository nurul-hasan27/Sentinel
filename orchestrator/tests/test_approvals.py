"""test_approvals.py — P07a task 5: approvals signed in Python are judged by the C++ checker the BMC uses.
Plain English: proves both languages agree on every byte of a signed approval, and that each wrong approval (E32 forms) is refused with its own reason.
Test keys only, in a temporary directory. Docs: docs/adr/0036-two-person-hold-release.md."""
import json, subprocess, time
from pathlib import Path
import pytest
from sentinel.lifecycle import approvals as A

TOOL = A.ROOT / "bench/.cache/daemons-build/sentinel-coordinator/sentinel-approvals-tool"
pytestmark = pytest.mark.skipif(not TOOL.exists(), reason="build the C++ tools first: make cpp-build")
NOW = 1_700_000_000


@pytest.fixture
def env(tmp_path):
    prov = bytes(range(1, 33))
    pub = A._pub_hex(prov)
    d = tmp_path / "people"
    roster = A.sign_roster(A.roster_body(directory=d), prov)
    rf = tmp_path / "approvers.json"; rf.write_text(json.dumps(roster))
    return dict(tmp=tmp_path, dir=d, prov=prov, pub=pub, roster=rf)


def check(env, hold, set_at, approvals, now=NOW, roster=None, bmc="bmc-test"):
    f = env["tmp"] / "approvals.json"; f.write_text(json.dumps(approvals))
    r = subprocess.run([str(TOOL), str(roster or env["roster"]), env["pub"], hold, str(set_at), str(f), str(now), bmc], capture_output=True, text=True)
    reason, _, detail = r.stdout.strip().partition("|")
    return reason, detail


def two(env, hold="leak-critical", set_at=7):
    return A.approvals_for(hold, set_at, now=NOW, bmc="bmc-test", directory=env["dir"])


def test_the_roster_and_approvals_signed_in_python_are_accepted_by_the_cpp_checker(env):
    assert check(env, "leak-critical", 7, two(env)) == ("ok", "alice,carol")
    assert check(env, "device-untrusted:1_9", 3, two(env, "device-untrusted:1_9", 3))[0] == "ok"
    assert check(env, "update-rolled-back", 4, two(env, "update-rolled-back", 4))[0] == "ok"


def test_wrong_forms_are_refused_with_their_own_reason(env):
    d = env["dir"]
    good = two(env)
    assert check(env, "leak-critical", 7, [])[0] == "too-few"
    assert check(env, "leak-critical", 7, good[:1])[0] == "too-few"
    one = A.approval("leak-critical", 7, "alice", now=NOW, bmc="bmc-test", directory=d)
    assert check(env, "leak-critical", 7, [one, A.approval("leak-critical", 7, "alice", now=NOW, bmc="bmc-test", directory=d)])[0] == "same-person"
    assert check(env, "leak-critical", 7, [A.approval("leak-critical", 7, "bob", now=NOW, bmc="bmc-test", directory=d), A.approval("leak-critical", 7, "dave", now=NOW, bmc="bmc-test", directory=d)])[0] == "wrong-roles"
    assert check(env, "leak-critical", 8, good)[0] == "bad-signature"                       # signed for the earlier setting of the hold
    assert check(env, "device-untrusted:1_9", 7, good)[0] in ("bad-signature", "wrong-roles")
    assert check(env, "leak-critical", 7, good, now=NOW + 7200)[0] == "expired"
    assert check(env, "leak-critical", 7, [{**good[0], "approver": "mallory"}, good[1]])[0] == "unknown-approver"
    tampered = [{**good[0], "expires": good[0]["expires"] + 1}, good[1]]
    assert check(env, "leak-critical", 7, tampered)[0] == "bad-signature"


def test_approvals_for_another_bmc_or_valid_for_too_long_are_refused(env):
    good = two(env)
    assert check(env, "leak-critical", 7, good, bmc="another-bmc")[0] == "bad-signature"           # signed for bmc-test, presented to another BMC
    long_lived = [A.approval("leak-critical", 7, p, now=NOW, ttl_s=86400, bmc="bmc-test", directory=env["dir"]) for p in ("alice", "carol")]
    assert check(env, "leak-critical", 7, long_lived)[0] == "too-long"


def test_a_roster_with_a_wrong_signature_or_changed_content_is_refused(env):
    doc = json.loads(env["roster"].read_text()); doc["holds"]["leak-critical"] = ["operator"]       # lowers the bar after signing
    bad = env["tmp"] / "bad.json"; bad.write_text(json.dumps(doc))
    assert check(env, "leak-critical", 7, two(env), roster=bad)[0] == "bad-roster"
    other = A.sign_roster(A.roster_body(directory=env["dir"]), bytes(range(2, 34)))
    bad.write_text(json.dumps(other))
    assert check(env, "leak-critical", 7, two(env), roster=bad)[0] == "bad-roster"


def test_the_committed_roster_in_the_image_matches_the_test_people():
    committed = json.loads((A.ROOT / "meta-sentinel/recipes-sentinel/sentinel-trust/files/approvers.json").read_text())
    assert {a["id"] for a in committed["approvers"]} == {i for i, _ in A.PEOPLE} and "signature" in committed
