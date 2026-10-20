"""The five pretend devices behave the way the demo says they do (needs: bench/build-spdm-emu.sh, emulators/spdm/make-identities.sh)."""
import sys
from pathlib import Path
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "emulators"))
from spdm import identities as I

pytestmark = pytest.mark.skipif(not I.available(), reason="build the SPDM emulator first: bench/build-spdm-emu.sh && emulators/spdm/make-identities.sh")


@pytest.fixture(scope="module")
def results():
    return {i: I.probe(i) for i in ("genuine", "stolen-cert", "tampered-fw", "unknown")}


def test_genuine_passes_every_check(results):
    r = results["genuine"]
    assert r.chain_ok and r.challenge_ok and r.measurements_ok and r.failed_step == ""
    assert len(r.first_measurement_hash) == 128 and {1, 2, 3, 4} <= set(r.measurements)


def test_stolen_certificate_has_a_good_chain_but_fails_the_challenge(results):
    r = results["stolen-cert"]
    assert r.chain_ok and not r.challenge_ok and r.failed_step == "CHALLENGE"


def test_unknown_maker_fails_at_the_certificate_step(results):
    r = results["unknown"]
    assert not r.chain_ok and r.failed_step == "GET_CERTIFICATE"


def test_tampered_firmware_passes_crypto_but_measurements_differ(results):
    g, t = results["genuine"], results["tampered-fw"]
    assert t.chain_ok and t.challenge_ok and t.measurements_ok
    assert t.first_measurement_hash and t.first_measurement_hash != g.first_measurement_hash


def test_post_quantum_device_signs_with_ml_dsa():
    r = I.probe("pqc")
    assert "pqc_asym - 0x00000002" in r.log          # ML-DSA-65 negotiated
    assert r.challenge_ok
