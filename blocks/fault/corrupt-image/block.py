"""fault/corrupt-image — damage firmware in the emulated accelerator. Plain English: drop the parcel, spoil the fridge, break the shelf, cut the power.
README: blocks/fault/corrupt-image/README.md"""
from sentinel.sdk import Assertion, Block
from sentinel.lifecycle import common as C


class Impl(Block):
    async def run(self, ctx, p):
        acc = C.device_of(ctx.bench); w = p["where"]; armed = False; bank = None
        if w == "transfer":
            acc.corrupt_in_flight(p["offset"]); armed = True
            what, plain = f"one bit of the next image will flip at offset {p['offset']}", "A single bit of the firmware image is flipped while it travels to the device, the way a bad cable or memory error would."
        elif w == "power-loss":
            acc.cut_power_after(p["after_chunks"], p["dark_s"]); armed = True
            what, plain = f"power fails after {p['after_chunks']} data chunks of the next transfer", "The power to the device will fail in the middle of the next update."
        else:
            which = "inactive" if w == "spare-bank" else "active"
            bank = acc.banks.other() if which == "inactive" else acc.banks.active
            acc.corrupt_bank(which)
            what, plain = f"bank {bank} ({'spare' if which == 'inactive' else 'running'}) damaged at rest", "The stored firmware in one bank is damaged, as a flash error would do."
        ctx.emit(title_plain=f"Fault: {what}", result=w, frm="operator", to="fw-device", kind="send", ref=f"corrupt-image:{w}", plain=plain,
                 detail_eng=f"emulators/accelerator: where={w}", status="ok")
        return {"where": w, "armed": armed, "applied_to_bank": bank, "running_version": acc.banks.version, "pending": acc.banks.pending}

    async def verify(self, ctx, p):
        o = ctx.outputs
        if p["where"] in ("transfer", "power-loss"):
            return [Assertion("the fault is armed for the next update", o["armed"])]
        return [Assertion("a bank was damaged", o["applied_to_bank"] in ("A", "B"))]
