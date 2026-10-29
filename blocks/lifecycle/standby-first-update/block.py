"""lifecycle/standby-first-update — update the waiting BMC first (P09, E39b). EMULATED: a relaunch with another image file stands in for the update.
Plain English: change the co-pilot's seat while the pilot keeps flying. README: blocks/lifecycle/standby-first-update/README.md"""
import asyncio, re, time
from sentinel.peer import conf_text, peer_state
from sentinel.sdk import Assertion, Block


FINGERPRINT_CMD = "cat /etc/os-release; md5sum /usr/bin/sentinel-coordinator"


def version_of(text: str) -> str:
    """A name for the image from FINGERPRINT_CMD's output: VERSION_ID, plus the first 8 hex digits of the Coordinator program's checksum.
    Our builds all say VERSION_ID=none, so the checksum is what tells two of our images apart."""
    m = re.search(r'^VERSION_ID="?([^"\n]+)"?', text, re.M)
    c = re.search(r'^([0-9a-f]{32})\s+/usr/bin/sentinel-coordinator', text, re.M)
    return (m.group(1) if m else "") + (("-" + c.group(1)[:8]) if c else "") if (m or c) else ""


class Impl(Block):
    async def run(self, ctx, p):
        b = ctx.bench; n, other = p["instance"], p["partner"]
        sat = b.satellites[n]
        version_before = ""
        if sat.state in ("running", "paused"):
            try: version_before = version_of((await sat.ssh(FINGERPRINT_CMD))[1])
            except Exception: pass
        if version_before: b.__dict__.setdefault("_fp_old", version_before)      # the old image's fingerprint, kept for the second swap (its BMC is already dead when it starts)
        elif not version_before: version_before = b.__dict__.get("_fp_old", "")
        booted = b.__dict__.setdefault("_images_booted", [])      # env.json names every image this story booted; the newest is the main one
        for name in (sat.image, p["image"]):
            if name not in booted: booted.append(name)
        sat.kill(); await sat.close_connections(); sat.image = p["image"]; b.image_name = p["image"]
        t0 = time.monotonic()
        ctx.emit(title_plain=f"BMC {n} is switched to the new firmware image", result=p["image"], frm="operator", to=f"bmc{n}", kind="send", ref=f"standby:{n}:swap",
                 plain="The waiting BMC is restarted with the new firmware image while the other BMC stays in charge. (Emulated: the bench starts the emulator with another image file; this is not the real BMC update.)")
        sat.start(); await sat.wait_redfish(p["timeout_s"]); await sat.open_ssh()
        version_after = version_of((await sat.ssh(FINGERPRINT_CMD))[1])
        conf = conf_text(n, other, "passive")
        code, out = await sat.ssh(f"mkdir -p /etc/sentinel /var/lib/sentinel; rm -f /var/lib/sentinel/peer-state.json /var/lib/sentinel/peer-ledger.jsonl*; "
                                  f"cat > /etc/sentinel/peer.conf <<'SENTINEL_EOF'\n{conf.rstrip()}\nSENTINEL_EOF\nsystemctl restart sentinel-peer; sleep 1; systemctl is-active sentinel-peer")
        if out.split()[-1:] != ["active"]: raise RuntimeError(f"sentinel-peer did not start on BMC {n}: {out.strip()[-120:]}")
        st = {}
        while time.monotonic() - t0 < p["timeout_s"] + 120:
            me, them = await peer_state(n), await peer_state(other)
            st = {"me": me, "them": them}
            if me and them and me["role"] == "passive" and them["role"] == "active" and me["copy_size"] >= them["ledger_size"] > 0: break
            await asyncio.sleep(1)
        else:
            raise RuntimeError(f"BMC {n} did not rejoin as the waiting partner: {st}")
        rejoin = round(time.monotonic() - t0, 1)
        b.pair = {"active": other, "passive": n}
        ctx.emit(title_plain=f"BMC {n} runs the new image and is back as the waiting partner after {rejoin} s", result=f"{version_before or '?'} -> {version_after or '?'}; ledger copy {st['me']['copy_size']} of {st['them']['ledger_size']} lines",
                 frm=f"bmc{n}", to=f"bmc{other}", kind="result", ref=f"standby:{n}:back", plain="The updated BMC has heard its partner and holds a checked copy of the partner's evidence ledger. Only now would it be safe to let the other BMC go.")
        return {"instance": n, "version_before": version_before, "version_after": version_after, "role": st["me"]["role"], "copy_size": st["me"]["copy_size"], "ledger_size": st["them"]["ledger_size"], "rejoin_s": rejoin}

    async def verify(self, ctx, p):
        o = ctx.outputs
        a = [Assertion("the updated BMC is the waiting partner", o["role"] == "passive", f"role {o['role']}"),
             Assertion("it holds a copy of the partner's whole ledger", o["copy_size"] >= o["ledger_size"] > 0, f"{o['copy_size']} of {o['ledger_size']} lines")]
        if p["expect_version_change"]:
            a.append(Assertion("it runs a different firmware version than before", bool(o["version_after"]) and o["version_after"] != o["version_before"], f"{o['version_before'] or '?'} -> {o['version_after'] or '?'}"))
        return a
