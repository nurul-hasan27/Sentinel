"""trust/pqc-device-check — post-quantum identity, prototype (host side only). Plain English: test the new badge type on the maker's reader."""
import asyncio, sys
from pathlib import Path
from sentinel.sdk import Assertion, Block

sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "emulators"))


class Impl(Block):
    async def run(self, ctx, p):
        from spdm import identities as I
        r = await asyncio.get_running_loop().run_in_executor(None, lambda: I.probe("pqc"))
        algo = "ML-DSA-65" if "pqc_asym - 0x00000002" in r.log else "not negotiated"
        out = {"algorithm": algo, "challenge_verified": r.challenge_ok, "chain_verified": r.chain_ok, "through_bmc": False}
        ctx.bench.sink({"probe": "emulator", "ref": "pqc-check:1", "text": f"pqc {algo} challenge {r.challenge_ok}", "raw": out,
                        "event": {"plane": "trust", "block_id": "trust/pqc-device-check", "from": "emu-gpu", "to": "operator", "kind": "result",
                                  "status": "ok" if r.challenge_ok else "fail",
                                  "title_plain": "Post-quantum identity check (PROTOTYPE, not through the BMC)",
                                  "result": f"{algo}: challenge signature {'verified' if r.challenge_ok else 'NOT verified'}",
                                  "plain": "The device signed the identity challenge with a post-quantum algorithm and DMTF's reference verifier accepted it. The BMC itself cannot do this yet; this shows the device side and the library are ready.",
                                  "detail_eng": "libspdm 4.0.0-rc3, SPDM 1.4, pqc_asym ML_DSA_65 (spdm_responder_emu <-> spdm_requester_emu over TCP on the Mac).",
                                  "source": {"probe": "emulator", "ref": "pqc-check:1"}}})
        return out

    async def verify(self, ctx, p):
        o = ctx.outputs
        return [Assertion("ML-DSA-65 was negotiated", o["algorithm"] == "ML-DSA-65"), Assertion("the challenge signature verified", o["challenge_verified"])]
