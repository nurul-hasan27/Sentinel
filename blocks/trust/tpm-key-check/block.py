"""trust/tpm-key-check — move the ledger key into the (emulated) TPM and check what happens on restart, TPM clear and TPM removal.
Plain English: the stamp goes from the drawer into a safe; if the safe is emptied the guard says so and does not cut a new stamp.
README: blocks/trust/tpm-key-check/README.md"""
import asyncio, re, time
from sentinel.sdk import Assertion, Block

COORD = "busctl call xyz.openbmc_project.Sentinel.Coordinator /xyz/openbmc_project/sentinel/coordinator xyz.openbmc_project.Sentinel.Coordinator1"
KEYFILE = "/var/lib/sentinel/ledger.key"
BLOBS = "/var/lib/sentinel/keys/ledger-key.pub /var/lib/sentinel/keys/ledger-key.priv"


def quoted(out: str) -> str:
    m = re.search(r'"((?:[^"\\]|\\.)*)"', out)
    return m.group(1) if m else ""


async def read_key(b, wait_s):
    """PublicKey and KeySource once the Coordinator answers on D-Bus."""
    t0 = time.monotonic(); last = ""
    while time.monotonic() - t0 < wait_s:
        c1, o1 = await b.ssh(f"{COORD} PublicKey 2>&1"); c2, o2 = await b.ssh(f"{COORD} KeySource 2>&1")
        if c1 == 0 and c2 == 0 and o1.strip().startswith("s") and o2.strip().startswith("s"):
            return quoted(o1), quoted(o2)
        last = (o1 + o2).strip()[:120]
        await asyncio.sleep(2)
    raise RuntimeError(f"the Coordinator did not answer within {wait_s} s ({last})")


def permit_ok(pub_hex: str, token_hex: str, now: int) -> str:
    """'ok' or the device verifier's reason for this permit under this public key (P09 deviation 18: permits verify across restarts)."""
    import sys
    from pathlib import Path
    sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "emulators"))
    from accelerator import permit as PM
    try: pub, tok = bytes.fromhex(pub_hex), bytes.fromhex(token_hex)
    except ValueError: return "unreadable"
    return PM.check(pub, tok, float(now), [])[1]


async def issue_permit(b, pkg_sha: str) -> tuple[str, str, int]:
    """IssuePermit(firmware.activate) for a package on the release list -> (verdict, token hex, BMC epoch seconds)."""
    code, out = await b.ssh(f"{COORD} IssuePermit ss firmware.activate '{{\"package_sha256\":\"{pkg_sha}\"}}' 2>&1")
    q = re.findall(r'"((?:[^"\\]|\\.)*)"', out)
    _, now = await b.ssh("date +%s")
    return (q[0] if q else out.strip()[:80]), (q[2] if len(q) > 2 else ""), int(now.strip() or 0)


class Impl(Block):
    async def run(self, ctx, p):
        b = ctx.bench; mode = p["mode"]
        before = getattr(b, "_tpm_pub_before", None)
        if mode == "enable":
            before = (await read_key(b, p["wait_s"]))[0]
            b._tpm_pub_before = before
            ctx.emit(title_plain="The ledger key before the move", result=before[:16] + "…", frm="coordinator", to="operator", kind="result", ref="tpm:before",
                     plain="The public half of the signing key. It must not change when the key moves into the TPM, or the old ledger could no longer be checked.")
            code, out = await b.ssh("echo 'mode=tpm' > /etc/sentinel/keystore.conf && systemctl start sentinel-tpm-attach && ls /dev/tpm0 && systemctl restart sentinel-coordinator 2>&1")
            if code != 0: raise RuntimeError("could not attach the TPM and restart the Coordinator: " + out.strip()[:200])
        elif mode == "restart":
            await b.ssh("systemctl restart sentinel-coordinator 2>&1")
        elif mode == "tpm-clear":
            await b.ssh("systemctl stop sentinel-coordinator; TPM2TOOLS_TCTI=device:/dev/tpmrm0; [ -c /dev/tpmrm0 ] || TPM2TOOLS_TCTI=device:/dev/tpm0; export TPM2TOOLS_TCTI; tpm2_clear 2>&1 | tail -2; systemctl start sentinel-coordinator 2>&1")
        elif mode == "tpm-removed":
            await b.ssh("systemctl stop sentinel-coordinator; echo 0x2e > /sys/bus/i2c/devices/i2c-12/delete_device; sleep 1; systemctl start sentinel-coordinator 2>&1")
        pub, src = await read_key(b, p["wait_s"])
        permit = {}
        if p.get("permit") and mode in ("enable", "restart"):
            import hashlib
            from sentinel.lifecycle import common as C
            pkg = hashlib.sha256(b"e42-permit-check package").hexdigest(); img = hashlib.sha256(b"e42-permit-check image").hexdigest()
            if mode == "enable":   # a TEST release list from the bench's test release signer, one entry, only so that a permit can be issued with the key now held in the TPM
                await C.publish_release(b, [{"version": "1.1.0", "sha256": pkg, "image_sha256": img}], "signed")
                verdict, tok, now = await issue_permit(b, pkg)
                b._tpm_permit = tok
                permit = {"permit_verdict": verdict, "permit_now": permit_ok(pub, tok, now) if tok else "no permit"}
            else:
                old = getattr(b, "_tpm_permit", "")
                _, now = await b.ssh("date +%s")
                verdict, tok, now2 = await issue_permit(b, pkg)
                permit = {"permit_verdict": verdict, "permit_before_restart": permit_ok(pub, old, int(now.strip() or 0)) if old else "no earlier permit",
                          "permit_now": permit_ok(pub, tok, now2) if tok else "no permit"}
            ctx.emit(title_plain=f"Activation permit with the TPM-held key ({mode}): " + ", ".join(f"{k.replace('permit_', '')} {v}" for k, v in permit.items()),
                     result="checked with the device's permit verifier and the Coordinator's public key", frm="coordinator", to="operator", kind="result", ref=f"tpm:{mode}:permit",
                     plain="Permits are signed with the same key as the ledger. A permit from before the restart, and a new one after it, must both check out with the key the Coordinator reports now. (Test release list from the bench's test signer.)")
        _, kf = await b.ssh(f"[ -e {KEYFILE} ] && echo present || echo absent"); key_file = kf.strip() == "present"
        _, bl = await b.ssh(f"ls {BLOBS} 2>/dev/null | wc -l"); blobs = int(bl.strip() or 0)
        _, lg = await b.ssh("grep -c '\"type\":\"ledger_key_unavailable\"' /var/lib/sentinel/ledger.jsonl; true"); unavailable = int(lg.split()[0]) if lg.split() and lg.split()[0].isdigit() else 0
        _, hd = await b.ssh(f"{COORD} Holds 2>&1"); hold_open = "ledger-key-unavailable" in hd
        ctx.emit(title_plain=f"Key source after '{mode}': {src}", result=f"public key {(pub[:16] + '…') if pub else 'none'}; key file {'present' if key_file else 'gone'}; {blobs} sealed files; hold {'open' if hold_open else 'not open'}",
                 frm="coordinator", to="operator", kind="result", ref=f"tpm:{mode}",
                 plain="Where the Coordinator got its key from this time, whether a clear key file still exists, and whether it raised its alarm.")
        return {"mode": mode, "key_source": src, "public_key": pub, "key_file_present": key_file, "sealed_blobs": blobs, "hold_open": hold_open,
                "unavailable_entry": unavailable, "before": before, **permit}

    async def verify(self, ctx, p):
        o = ctx.outputs; m = o["mode"]; a = []
        if m == "enable":
            a += [Assertion("the key was sealed into the TPM", o["key_source"] == "tpm-migrated", f"source {o['key_source']}"),
                  Assertion("no clear key file is left", not o["key_file_present"]),
                  Assertion("the public key did not change", o["public_key"] == o["before"] and bool(o["public_key"]), "same key" if o["public_key"] == o["before"] else "the key changed"),
                  Assertion("two sealed files exist", o["sealed_blobs"] == 2, f"{o['sealed_blobs']} files")]
            if p.get("permit"):
                a.append(Assertion("a permit signed with the TPM-held key verifies", o.get("permit_verdict") == "allow" and o.get("permit_now") == "ok", f"verdict {o.get('permit_verdict')}, check {o.get('permit_now')}"))
        elif m == "restart":
            if p.get("permit"):
                a += [Assertion("a permit issued before the restart still verifies with the key after it", o.get("permit_before_restart") == "ok", f"{o.get('permit_before_restart')}"),
                      Assertion("a new permit after the restart verifies", o.get("permit_verdict") == "allow" and o.get("permit_now") == "ok", f"verdict {o.get('permit_verdict')}, check {o.get('permit_now')}")]
            a += [Assertion("the key came from the TPM", o["key_source"] == "tpm-sealed", f"source {o['key_source']}"),
                  Assertion("the same key as before", o["public_key"] == o["before"] and bool(o["public_key"])),
                  Assertion("no clear key file", not o["key_file_present"])]
        else:
            a += [Assertion("the Coordinator has no key and made no new one", o["key_source"] == "none" and o["public_key"] in ("", o["before"]), f"source {o['key_source']}, public key {'unchanged' if o['public_key'] == o['before'] else 'none'}"),
                  Assertion("it did not make a new key file", not o["key_file_present"]),
                  Assertion("the sealed files were not replaced", o["sealed_blobs"] == 2, f"{o['sealed_blobs']} files"),
                  Assertion("the ledger says the key is unavailable", o["unavailable_entry"] >= 1, f"{o['unavailable_entry']} entries"),
                  Assertion("a hold keeps updates and permits stopped", o["hold_open"])]
        return a
