"""test_permit.py — the activation permit: a stored firmware image is started only on a valid, fresh, single-use permit from the Coordinator.
Plain English: proves each way of restarting the device (the BMC's reset line, a power cycle, a stray activation command, the self-repair of a damaged
bank) starts the stored image only when a valid permit was handed over first, and that forged, expired, replayed and wrong-kind permits are refused.
A design demonstration on a pretend device we wrote; real hardware needs its own policy. Docs: docs/adr/0035-activation-permit.md, docs/security/reset-paths.md."""
import os, time
import pytest
from cryptography.hazmat.primitives.asymmetric import ed25519
from accelerator import banks, fd, permit
from ua_model import Ua

pytestmark = pytest.mark.skipif(not fd.available(), reason="run bench/build-fd-lib.sh first")
UUID = bytes(range(16))
KEY = ed25519.Ed25519PrivateKey.generate()
PUB = KEY.public_key().public_bytes_raw()


def sign(msg): return KEY.sign(msg)


def token(kind=1, issued=None, ttl=300, nonce=None, key=None):
    k = key or KEY
    return permit.make(k.sign, kind, nonce or os.urandom(8), int(time.time()) if issued is None else issued, ttl)


def mk(tmp_path, policy=True):
    b = banks.Banks(tmp_path / "dev", version="1.0.0")
    if policy:
        b.permit_pub = PUB
    d = fd.FirmwareDevice(b, UUID, on_activate=lambda info: None)
    return b, d


def stage(b, d, version="1.1.0", needs_reset=True):
    Ua(d).update(banks.build_image(version, 0x11, needs_reset=needs_reset), version, activate="manual" if needs_reset else "self")
    assert b.pending == b.other()


def test_without_a_permit_a_restart_does_not_start_the_stored_image(tmp_path):
    b, d = mk(tmp_path); stage(b, d)
    info = b.boot()
    assert not info["switched"] and b.version == "1.0.0" and b.pending == "B"             # still waiting, not lost
    assert any(e["kind"] == "permit-missing" for e in b.events)


def test_a_valid_permit_lets_exactly_one_start_up_switch(tmp_path):
    b, d = mk(tmp_path); stage(b, d)
    assert b.receive_permit(token()) == (True, "ok")
    info = b.boot(); d.sync()
    assert info["switched"] and b.version == "1.1.0" and any(e["kind"] == "permit-used" for e in b.events)
    stage(b, d, "1.2.0")
    assert not b.boot()["switched"] and b.version == "1.1.0"                               # the permit was used up


def test_an_unused_permit_does_not_carry_over_to_a_later_start_up(tmp_path):
    b, d = mk(tmp_path)
    b.receive_permit(token()); b.boot()                                                    # a start-up with nothing stored uses it up
    stage(b, d)
    assert not b.boot()["switched"]


def test_permit_given_before_the_image_arrives_is_used_by_the_next_start_up_only(tmp_path):
    b, d = mk(tmp_path)
    b.receive_permit(token()); stage(b, d)                                                 # the gate sends the permit first, then the update runs
    assert b.boot()["switched"]


@pytest.mark.parametrize("name,make,why", [
    ("forged: signed by another key", lambda: token(key=ed25519.Ed25519PrivateKey.generate()), "signature"),
    ("expired", lambda: token(issued=int(time.time()) - 5000), "expired"),
    ("dated in the future", lambda: token(issued=int(time.time()) + 5000), "future"),
    ("one bit changed", lambda: bytearray(token()), "signature"),
    ("too short", lambda: token()[:-1], "length"),
])
def test_bad_permits_are_refused_and_the_image_stays_pending(tmp_path, name, make, why):
    b, d = mk(tmp_path); stage(b, d)
    t = make()
    if isinstance(t, bytearray): t[12] ^= 1; t = bytes(t)
    ok, reason = b.receive_permit(t)
    assert not ok and reason == why, name
    assert not b.boot()["switched"] and b.pending == "B"


def test_a_used_permit_cannot_be_replayed(tmp_path):
    b, d = mk(tmp_path); stage(b, d)
    t = token(); b.receive_permit(t); b.boot(); d.sync()
    stage(b, d, "1.2.0")
    assert b.receive_permit(t) == (False, "replayed") and not b.boot()["switched"]


def test_replay_protection_survives_a_restart_of_the_emulator(tmp_path):
    b, d = mk(tmp_path); stage(b, d)
    t = token(); b.receive_permit(t); b.boot(); d.sync()
    b2 = banks.Banks(tmp_path / "dev"); b2.permit_pub = PUB                                # a new process reads the same state
    assert b2.receive_permit(t) == (False, "replayed")


def test_self_repair_never_starts_an_image_nobody_allowed(tmp_path):
    b, d = mk(tmp_path); stage(b, d)
    b.corrupt("A")                                                                         # the running bank is damaged; the other holds the stored image
    info = b.boot()
    assert not info["healed"] and b.pending == "B" and b.active == "A" and info["recovery"]
    assert any(e["kind"] == "heal-refused" for e in b.events)


def test_self_repair_to_a_confirmed_older_image_still_works(tmp_path):
    b, d = mk(tmp_path); stage(b, d)
    b.receive_permit(token()); b.boot(); d.sync()                                          # 1.1.0 runs from B, 1.0.0 stays in A (was running, confirmed)
    b.corrupt("B"); info = b.boot()
    assert info["healed"] and b.version == "1.0.0"


def test_without_a_policy_nothing_changes(tmp_path):
    b, d = mk(tmp_path, policy=False); stage(b, d)
    assert b.boot()["switched"] and b.receive_permit(token()) == (False, "no-policy")


def test_power_loss_boot_also_uses_up_a_permit_but_never_switches(tmp_path):
    b, d = mk(tmp_path); stage(b, d)
    b.receive_permit(token()); b.boot(activate_pending=False)                              # a power-loss start-up does not start the stored image
    assert b.pending == "B" and not b.boot()["switched"]


def test_token_fields_are_checked_before_use():
    assert permit.check(PUB, b"", 0, [])[1] == "length"
    t = bytearray(token()); t[0] = 9
    assert permit.check(PUB, bytes(t), time.time(), [])[1] == "kind"
    with pytest.raises(ValueError):
        permit.make(sign, 1, b"short", 1, 1)
    with pytest.raises(ValueError):
        permit.make(sign, 1, os.urandom(8), 1, permit.MAX_TTL_S + 1)


TOOL = __import__("pathlib").Path(__file__).resolve().parents[3] / "bench/.cache/daemons-build/sentinel-coordinator/sentinel-permit-tool"


@pytest.mark.skipif(not TOOL.exists(), reason="build the C++ tools first: make cpp-build")
def test_a_permit_signed_by_the_c_plus_plus_side_is_accepted_by_the_device(tmp_path):
    """The BMC signs in C++, the pretend device checks in Python: both sides must agree on every byte."""
    import subprocess
    seed = tmp_path / "coordinator.key"; seed.write_text(KEY.private_bytes_raw().hex())
    out = subprocess.run([str(TOOL), str(seed), "1", str(int(time.time())), "300"], capture_output=True, text=True, check=True).stdout.strip()
    b, d = mk(tmp_path); stage(b, d)
    assert b.receive_permit(bytes.fromhex(out)) == (True, "ok") and b.boot()["switched"]
    bad = subprocess.run([str(TOOL), str(seed), "1", str(int(time.time())), "300"], capture_output=True, text=True, check=True).stdout.strip()
    tampered = bytearray(bytes.fromhex(bad)); tampered[2] ^= 1
    b2, d2 = mk(tmp_path / "second"); stage(b2, d2)
    assert b2.receive_permit(bytes(tampered)) == (False, "signature")


def test_a_damaged_running_bank_has_no_version_and_the_device_can_still_restart_into_recovery(tmp_path):
    from accelerator import banks as bk
    assert bk.stamp_of("") == 0 and bk.stamp_of("1.x.0") == 0 and bk.stamp_of("1.1.0") == 10100
    b, d = mk(tmp_path); stage(b, d)
    b.corrupt("A"); info = b.boot()
    assert b.version == "" and info["recovery"]
    d.sync()                                     # used to raise ValueError on the empty version (found by story E31d)
