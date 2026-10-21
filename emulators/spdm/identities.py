"""identities.py — start a pretend SPDM device (DMTF spdm-emu responder) with one of the test identities, and run DMTF's
requester against it to see how it behaves. Plain English: lets the tests and the demo say "attach a stolen-cert device"
and see what an honest verifier concludes. Test certificates only; emulated, not real hardware.

The requester is started from the 'genuine' folder, i.e. it trusts only the genuine test CA — exactly like a BMC that was
given that one trust anchor."""
from __future__ import annotations
import os, re, shutil, signal, socket, subprocess, time
from dataclasses import dataclass, field
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
EMU = ROOT / "bench/.cache/spdm/spdm-emu/build/bin"
IDS = ROOT / "bench/.cache/spdm/identities"
IDENTITIES = ("genuine", "stolen-cert", "tampered-fw", "unknown", "pqc", "silent")   # silent = never answers (no responder is started)
TAMPER_XOR = "0x5a"


def available() -> bool:
    return (EMU / "spdm_responder_emu").exists() and (IDS / "genuine").exists()


def responder_cmd(identity: str, port: int, trans: str = "TCP", meas_xor: int | None = None) -> tuple[list[str], dict, Path]:
    """Command line, extra environment and working folder for the responder of one identity.
    trans TCP = DMTF's own TCP binding (used to probe a device directly); MCTP = bare MCTP message bodies in the
    emulator socket protocol (used by the lane bridge)."""
    base = [str(EMU / "spdm_responder_emu"), "--trans", trans, "--port", str(port)]
    env = {}
    if identity == "pqc":
        base += ["--ver", "1.4", "--pqc_asym", "ML_DSA_65", "--asym", "NONE"]
    if identity == "tampered-fw":
        env["SPDM_EMU_MEAS_XOR"] = TAMPER_XOR
    if meas_xor:                      # P07: the running firmware changes what the device measures (combined with the identity's own change, if any)
        env["SPDM_EMU_MEAS_XOR"] = hex((int(env.get("SPDM_EMU_MEAS_XOR", "0"), 0)) ^ (meas_xor & 0xFF))
    return base, env, IDS / identity


def free_port() -> int:
    with socket.socket() as s:
        s.bind(("127.0.0.1", 0)); return s.getsockname()[1]


@dataclass
class Result:
    identity: str
    chain_ok: bool = False            # certificate chain leads to the requester's trust anchor
    challenge_ok: bool = False        # the device signed the fresh nonce with the key in its certificate
    measurements_ok: bool = False     # measurement signature verified
    first_measurement_hash: str = ""  # hex of the first measurement block's hash (what a reference value would hold)
    measurements: dict = field(default_factory=dict)   # measurement block index -> hex value, from every MEASUREMENTS response seen
    failed_step: str = ""             # "", "GET_CERTIFICATE" or "CHALLENGE"
    error: str = ""
    log: str = field(default="", repr=False)


def parse(identity: str, log: str) -> Result:
    r = Result(identity, log=log)
    # DMTF's reference requester prints "matches no provisioned root (LIBSPDM_STATUS_VERIF_NO_AUTHORITY), continuing": the library
    # treats an unanchored chain as a WARNING and goes on. An honest verifier must treat it as a failure.
    unanchored = "all root cert hash mismatch" in log or "VERIF_NO_AUTHORITY" in log
    r.chain_ok = "verify_peer_cert_chain_buffer - PASS" in log and "VerifyCertificateChainBuffer - PASS" in log and not unanchored
    r.challenge_ok = "verify_challenge_signature - PASS" in log
    r.measurements_ok = "verify_measurement_signature - PASS" in log
    for m in re.finditer(r"msg SPDM_MEASUREMENTS\(0x60\), size \(0x[0-9a-f]+\):\s*\n((?:\d{4}: .*\n)+)", log):
        raw = bytes(int(b, 16) for line in m.group(1).splitlines() for b in line.split(": ", 1)[1].split())
        # ver(1) code(1) p1(1) p2(1) | numBlocks(1) recordLen(3, LE) | record ...
        if len(raw) < 8 or raw[4] == 0:
            continue
        rec = raw[8:8 + (raw[5] | raw[6] << 8 | raw[7] << 16)]
        k = 0
        while k + 7 <= len(rec):
            idx, size = rec[k], rec[k + 2] | rec[k + 3] << 8
            vsize = rec[k + 5] | rec[k + 6] << 8
            r.measurements[idx] = rec[k + 7:k + 7 + vsize].hex()
            k += 4 + size
    if r.measurements:
        r.first_measurement_hash = r.measurements[min(r.measurements)]
    if unanchored:
        r.failed_step = "GET_CERTIFICATE"; r.error = "certificate chain does not lead to a provisioned trust anchor"
    elif "verify_challenge_signature - FAIL" in log:
        r.failed_step = "CHALLENGE"; r.error = "challenge signature does not verify against the certificate"
    elif re.search(r"do_authentication_via_spdm - 8001000a", log) or ("do_authentication_via_spdm" in log and not r.chain_ok and not r.challenge_ok):
        r.failed_step = "GET_CERTIFICATE"; r.error = "certificate chain does not lead to a provisioned trust anchor"
    return r


def probe(identity: str, timeout: float = 60.0, meas_xor: int | None = None) -> Result:
    """Run one full requester session against the identity's responder and report what was verified."""
    port = free_port()
    cmd, env, cwd = responder_cmd(identity, port, meas_xor=meas_xor)
    resp = subprocess.Popen(cmd, cwd=cwd, env={**os.environ, **env}, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, start_new_session=True)
    try:
        time.sleep(1.0)   # the responder serves one connection; a readiness probe would use it up
        qcmd = [str(EMU / "spdm_requester_emu"), "--trans", "TCP", "--port", str(port)] + cmd[5:]
        q = subprocess.run(qcmd, cwd=IDS / "genuine", capture_output=True, text=True, timeout=timeout)
        return parse(identity, q.stdout + q.stderr)
    finally:
        try: os.killpg(resp.pid, signal.SIGTERM)
        except (ProcessLookupError, PermissionError): pass
        resp.wait(5)
