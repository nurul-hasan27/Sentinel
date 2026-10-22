"""test_fd.py — the accelerator as a PLDM firmware device: banks, update flow, faults, recovery mode (libpldm is the judge of every message). Docs: docs/adr/0028-device-side-firmware-and-banks.md."""
import pytest
from accelerator import banks, fd
from ua_model import Ua

pytestmark = pytest.mark.skipif(not fd.available(), reason="run bench/build-fd-lib.sh first")
UUID = bytes(range(16))


def mk(tmp_path, **kw):
    b = banks.Banks(tmp_path / "dev", version="1.0.0")
    activated = []
    d = fd.FirmwareDevice(b, UUID, on_activate=activated.append, **kw)
    return b, d, activated


def test_banks_image_format():
    img = banks.build_image("1.1.0", meas_xor=0x11)
    p = banks.parse_image(img)
    assert p["version"] == "1.1.0" and p["meas_xor"] == 0x11
    assert banks.parse_image(img[:-1] + b"\0") is None and banks.parse_image(img[:100]) is None


def test_full_update_then_boot_switches_bank(tmp_path):
    b, d, act = mk(tmp_path)
    img = banks.build_image("1.1.0", 0x11)
    out = Ua(d).update(img, "1.1.0", activate="self")
    assert out["results"] == {0x16: 0, 0x17: 0, 0x18: 0} and out["codes"]["activate"] == 0
    assert act and b.version == "1.0.0" and b.pending == "B"          # not running until the device boots
    info = b.boot(); d.sync()
    assert info["switched"] and b.version == "1.1.0" and b.active == "B" and b.info("A")["version"] == "1.0.0"


def test_staged_no_activation_keeps_old_firmware_and_pending_image(tmp_path):
    b, d, act = mk(tmp_path)
    out = Ua(d).update(banks.build_image("1.1.0", 0x11, needs_reset=True), "1.1.0", activate="manual")
    assert out["results"][0x18] == 0 and not act                       # manual activation: the device did not restart itself
    assert b.version == "1.0.0" and b.pending == "B"
    b.boot(activate_pending=False)                                     # a reboot that does not take the pending image
    assert b.version == "1.0.0" and b.pending == "B"
    b.boot(); assert b.version == "1.1.0"


def test_corrupt_transfer_is_refused_and_running_bank_untouched(tmp_path):
    b, d, _ = mk(tmp_path)
    img = bytearray(banks.build_image("1.1.0", 0x11)); img[200] ^= 0xFF
    out = Ua(d).update(bytes(img), "1.1.0")
    assert out["results"][0x17] == 0x01 and 0x18 not in out["results"]
    assert b.version == "1.0.0" and b.pending is None and any(e["kind"] == "refused" for e in b.events)


def test_older_version_needs_force(tmp_path):
    b, d, _ = mk(tmp_path)
    Ua(d).update(banks.build_image("1.1.0", 0x11), "1.1.0"); b.boot(); d.sync()
    old = banks.build_image("1.0.0")
    refused = Ua(d).update(old, "1.0.0")
    assert refused["codes"]["update_component"][1] != 0 and not refused["results"]      # UpdateComponent says: cannot be updated
    ok = Ua(d).update(old, "1.0.0", force=True)                         # rollback: same normal path with the force flag
    assert ok["results"][0x18] == 0
    b.boot(); assert b.version == "1.0.0"


def test_power_loss_mid_transfer_keeps_old_bank(tmp_path):
    b, d, _ = mk(tmp_path)
    img = banks.build_image("1.1.0", 0x11)
    ua = Ua(d); ua.call(0x10, __import__("struct").pack("<IHBH", 64, 1, 1, 0) + bytes([1, 5]) + b"1.1.0")
    b.begin(len(img)); b.write(0, img[:500]); b.power_loss()
    assert b.xfer is None and b.version == "1.0.0" and b.pending is None


def test_corrupt_active_bank_boots_other_bank(tmp_path):
    b, d, _ = mk(tmp_path)
    Ua(d).update(banks.build_image("1.1.0", 0x11), "1.1.0"); b.boot(); d.sync()   # now B=1.1.0 active, A=1.0.0 kept
    b.corrupt("B"); info = b.boot()
    assert info["healed"] and b.active == "A" and b.version == "1.0.0"
    assert any(e["kind"] == "healed" for e in b.events)


def test_state_survives_restart(tmp_path):
    b, d, _ = mk(tmp_path)
    Ua(d).update(banks.build_image("1.1.0", 0x11), "1.1.0"); b.boot()
    b2 = banks.Banks(tmp_path / "dev")
    assert b2.version == "1.1.0" and b2.active == "B"


def test_image_that_needs_reset_stays_pending_after_activate_command(tmp_path):
    b, d, act = mk(tmp_path)
    out = Ua(d).update(banks.build_image("1.1.0", 0x11, needs_reset=True), "1.1.0", activate="self")
    assert out["codes"]["activate"] == 0 and not act and b.version == "1.0.0" and b.pending == "B"


def test_hangs_flag_in_image_header():
    assert banks.parse_image(banks.build_image("1.1.0", hangs=True))["hangs"] is True
    assert banks.parse_image(banks.build_image("1.1.0"))["hangs"] is False


def test_bit_flipped_in_flight_fails_the_device_check_and_nothing_changes(tmp_path):
    b, d, _ = mk(tmp_path)
    d.flip_at = 4000
    out = Ua(d).update(banks.build_image("1.1.0", 0x11), "1.1.0")
    assert out["results"][0x17] == 0x01 and 0x18 not in out["results"]
    assert b.version == "1.0.0" and b.pending is None and d.flip_at is None


def test_image_damaged_at_rest_in_spare_bank_is_ignored_at_boot(tmp_path):
    b, d, _ = mk(tmp_path)
    Ua(d).update(banks.build_image("1.1.0", 0x11, needs_reset=True), "1.1.0", activate="manual")
    assert b.pending == "B"
    b.corrupt("B"); info = b.boot()
    assert not info["switched"] and b.version == "1.0.0" and b.pending is None
    assert any(e["kind"] == "refused" for e in b.events)


def test_unconfirmed_boot_leads_to_recovery_mode_and_an_update_clears_it(tmp_path):
    b, d, _ = mk(tmp_path)
    assert b.boot(activate_pending=False)["recovery"] is False       # first start: fine, but not yet confirmed
    assert b.boot(activate_pending=False)["recovery"] is True        # the firmware never confirmed itself: recovery mode
    Ua(d).update(banks.build_image("1.1.0", 0x11), "1.1.0", force=True)
    info = b.boot()                                                 # the update switched the bank: a fresh start
    assert info["switched"] and info["recovery"] is False
    b.confirm_boot(); assert b.boot(activate_pending=False)["recovery"] is False
