"""SPDM through the accelerator emulator's MCTP lane: DMTF's requester → (MCTP packets over serial framing) → emulator →
bridge → DMTF's responder with one test identity. Proves fragmentation/reassembly of long SPDM messages (certificates) and the
whole CHALLENGE/MEASUREMENTS flow cross our lane code. The BMC's own spdmd is exercised on the image, not here."""
import asyncio, os, signal, socket, subprocess, sys
from pathlib import Path
import pytest

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "emulators")); sys.path.insert(0, str(ROOT / "emulators/accelerator/tests"))
from spdm import identities as I
from accelerator import device as D, mctp
from accelerator.spdm_bridge import SpdmBridge
from spdm_shim import BmcShim

pytestmark = pytest.mark.skipif(not I.available(), reason="build the SPDM emulator first: bench/build-spdm-emu.sh && emulators/spdm/make-identities.sh")
BMC_EID, DEV_EID = 8, 9


async def run_identity(identity: str) -> tuple[I.Result, BmcShim, list]:
    taps: list = []
    rport, qport = I.free_port(), I.free_port()
    cmd, env, cwd = I.responder_cmd(identity, rport, trans="MCTP")
    resp = subprocess.Popen(cmd, cwd=cwd, env={**os.environ, **env}, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, start_new_session=True)
    await asyncio.sleep(1.0)
    # the "serial cable": a socketpair; the emulator holds one end, the shim (standing in for the BMC) the other
    a, b = socket.socketpair()
    er, ew = await asyncio.open_connection(sock=a); br, bw = await asyncio.open_connection(sock=b)
    bridge = SpdmBridge("127.0.0.1", rport, identity, tap=taps.append)
    acc = D.Accelerator(DEV_EID, BMC_EID, taps.append, spdm=bridge)
    acc.add_lane(D.Lane("serial-a", er, ew, taps.append, "serial"))
    shim = BmcShim(br, bw, BMC_EID, DEV_EID)
    server = await shim.serve_requester(qport)
    try:
        qcmd = [str(I.EMU / "spdm_requester_emu"), "--trans", "MCTP", "--port", str(qport), "--exe_conn", "DIGEST,CERT,CHAL,MEAS", "--exe_session", "NO_END"] + cmd[5:]
        q = await asyncio.get_running_loop().run_in_executor(None, lambda: subprocess.run(qcmd, cwd=I.IDS / "genuine", capture_output=True, text=True, timeout=60))
        return I.parse(identity, q.stdout + q.stderr), shim, taps
    finally:
        server.close(); acc.close(); await bridge.close()
        try: os.killpg(resp.pid, signal.SIGTERM)
        except (ProcessLookupError, PermissionError): pass
        resp.wait(5)


async def test_genuine_device_attests_through_the_mctp_lane():
    r, shim, taps = await run_identity("genuine")
    assert r.chain_ok and r.challenge_ok and r.measurements_ok, r.log[-600:]
    assert shim.max_fragments > 5, "certificate messages must have been split into several MCTP packets"
    assert shim.packets_in > 20 and any(t.get("dir") == "spdm" and t["outcome"] == "ok" for t in taps)


async def test_stolen_cert_fails_at_challenge_through_the_lane():
    r, _, _ = await run_identity("stolen-cert")
    assert r.chain_ok and not r.challenge_ok and r.failed_step == "CHALLENGE"
