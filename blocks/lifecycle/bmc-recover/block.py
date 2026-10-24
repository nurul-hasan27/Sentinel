"""lifecycle/bmc-recover — start the BMC from a damaged image and let the bench's watchdog fall back to the good one (BENCH-EMULATED).
Plain English: if the main lamp does not light in five minutes, switch to the spare and time it. README: blocks/lifecycle/bmc-recover/README.md"""
import asyncio, shutil, time
from sentinel.sdk import Assertion, Block
from sentinel import bench as B

DAMAGE = {"zero-boot": (0, 2 * 1024 * 1024), "zero-kernel": (0x100000, 2 * 1024 * 1024)}


class Impl(Block):
    async def run(self, ctx, p):
        b = ctx.bench; root = B.ROOT / "bench/.cache"
        good_name = p["good_image"]
        good_file = (root / (B.image_file(good_name) or "current.mtd")).resolve()
        tmp_name = f"p07a-damaged-{ctx.run_dir.name[-6:]}"
        a_file = root / f"{tmp_name}.static.mtd"
        try:
            shutil.copyfile(good_file, a_file)
            if p["corrupt"] != "none":
                off, length = DAMAGE[p["corrupt"]]
                with open(a_file, "r+b") as f:
                    f.seek(off); f.write(b"\0" * length)
            rack = {}
            svc = getattr(b, "thermal", None)
            if p["prepare"]:
                if svc is None or not getattr(b, "conn", None): raise RuntimeError("prepare needs a running BMC and the thermal model (start them first)")
                r = (await b.coord_call("PrepareBlindWindow", "s", "bmc-update"))[0]
                rack = {"prepare_verdict": r[0], "rack_armed": bool(r[4])}
                ctx.emit(title_plain=f"The Coordinator prepares before the damaged image is installed: {r[0]}", result="rack armed" if r[4] else "rack NOT armed", frm="coord", to="thermal-plant", kind="decision",
                         ref="bmc-recover:prepare", plain="Same preparation as before a normal BMC restart: safe fan setting and a watchdog on the host. Model rack, not hardware.", status="ok" if (r[0] == "allow" and r[4]) else "fail")
                await b.stop_qemu()
            t0 = time.monotonic(); used_fallback = False; primary_wait = None
            ctx.emit(title_plain=f"The BMC is switched on from image A ({'damaged: ' + p['corrupt'] if p['corrupt'] != 'none' else 'untouched'})", result=a_file.name, frm="operator", to="qemu-host",
                     kind="send", ref="bmc-recover:A", plain="The bench powers the emulated BMC on from its first image. Bench-emulated: a real BMC would have a hardware watchdog and a second flash copy.",
                     detail_eng=f"image A = copy of {good_file.name}, {p['corrupt']}")
            b.image_name = tmp_name
            await b.start_qemu("off", lanes=p["lanes"])
            try:
                await b.wait_redfish(p["timeout_s"])
                primary_wait = round(time.monotonic() - t0, 1)
            except TimeoutError:
                primary_wait = round(time.monotonic() - t0, 1)
                used_fallback = True
                ctx.emit(title_plain=f"Image A never answered within {p['timeout_s']} s: the bench's watchdog switches to image B", result=f"{primary_wait} s", frm="qemu-host", to="operator", kind="result",
                         ref="bmc-recover:timeout", plain="The web interface did not come up in time. The bench stops the emulated BMC and starts it from the other, good image (bench-emulated fallback).", status="fail")
                await b.stop_qemu()
                b.image_name = good_name
                await b.start_qemu("off", lanes=p["lanes"])
                await b.wait_redfish(p["timeout_s"])
            await b.open_ssh_probes()
            total = round(time.monotonic() - t0, 1)
            ctx.emit(title_plain=f"The BMC answers again {'from image B' if used_fallback else 'from image A'}", result=f"{total} s from power-on", frm="bmc", to="operator", kind="result",
                     ref="bmc-recover:up", plain="The management interface is back. Bench-emulated recovery time; real hardware numbers are exit criterion 6.", status="ok")
            out = {"corrupt": p["corrupt"], "used_fallback": used_fallback, "primary_wait_s": primary_wait, "total_s": total, "redfish_ready": True, **rack}
            if svc is not None:
                await asyncio.sleep(3)
                st = svc.state()
                out.update(max_temp_c=st["plant"]["max_temp_c"], host_tripped=st["host"]["tripped"], work_done_s=st["host"]["work_done_s"], alarm_after_s=(st["host"]["alarms"][0]["after_s"] if st["host"]["alarms"] else None), model=True)
                ctx.emit(title_plain=f"Blind window of {total} s: the model rack peaked at {out['max_temp_c']} C", result="host work " + ("LOST" if out["host_tripped"] else "kept"), frm="thermal-plant", to="operator", kind="result",
                         ref="bmc-recover:rack", status="fail" if out["host_tripped"] else "ok", plain="Model rack and pretend host (not hardware): how the long wait for the fallback looked from the rack's side.")
            return out
        finally:
            a_file.unlink(missing_ok=True)

    async def verify(self, ctx, p):
        o = ctx.outputs
        expect_fb = p["corrupt"] != "none"
        a = [Assertion("the BMC answers in the end", o["redfish_ready"] is True),
             Assertion("the fallback was used exactly when image A was damaged", o["used_fallback"] == expect_fb, f"used_fallback={o['used_fallback']}, image A {p['corrupt']}"),
             Assertion(f"recovered within {p['limit_s']} s of power-on", o["total_s"] <= p["limit_s"], f"{o['total_s']} s")]
        if p["prepare"]:
            a += [Assertion("the Coordinator allowed the restart and the rack was armed", o.get("prepare_verdict") == "allow" and o.get("rack_armed") is True, f"{o.get('prepare_verdict')}, armed {o.get('rack_armed')}"),
                  Assertion("the rack stayed below 70 C for the whole blind window", o["max_temp_c"] < 70, f"peak {o['max_temp_c']} C over {o['total_s']} s"),
                  Assertion("the host's work was not lost", not o["host_tripped"])]
        if expect_fb: a.append(Assertion(f"the watchdog waited the full {p['timeout_s']} s before it gave up on A", o["primary_wait_s"] >= p["timeout_s"], f"waited {o['primary_wait_s']} s"))
        else: a.append(Assertion("a good image is not abandoned: it answered before the watchdog time", o["primary_wait_s"] < p["timeout_s"], f"answered after {o['primary_wait_s']} s"))
        return a
