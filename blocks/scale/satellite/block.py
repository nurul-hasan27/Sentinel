"""scale/satellite — start another emulated BMC and register it with the main BMC (P08, A1). EMULATED.
Plain English: the head waiter is introduced to the waiters of another floor. README: blocks/scale/satellite/README.md"""
import asyncio, subprocess, time
import httpx
from sentinel.sdk import Assertion, Block

TRUST_DIR = "/etc/ssl/certs/authority"   # the folder bmcweb's aggregator client verifies against (found in P08: a file in /etc/ssl/certs is not used); read at connection time, no restart needed
TRUST_NAME = "testhost"      # the common name in every emulated BMC's self-signed certificate (the image makes it at first boot); bmcweb checks the host name against it


def subject_hash(pem: str) -> str:
    """OpenSSL subject hash of a PEM certificate: the file name the system trust folder needs (<hash>.0). Done on this machine; the BMC has no openssl."""
    r = subprocess.run(["openssl", "x509", "-noout", "-hash"], input=pem, capture_output=True, text=True)
    if r.returncode != 0 or not r.stdout.strip(): raise RuntimeError("could not hash the satellite certificate: " + r.stderr.strip()[:200])
    return r.stdout.strip()


def members_of(js: dict) -> list[str]:
    return [m["@odata.id"].rsplit("/", 1)[-1] for m in js.get("Members", [])]


async def put_file(b, path: str, text: str):
    """Write a small text file on the main BMC through its shell (BusyBox here has no base64 applet; a here-document is enough for a certificate)."""
    if "SENTINEL_EOF" in text: raise ValueError("text contains the here-document marker")
    code, out = await b.ssh(f"cat > {path} <<'SENTINEL_EOF'\n{text.rstrip()}\nSENTINEL_EOF\necho rc=$?")
    if "rc=0" not in out: raise RuntimeError(f"could not write {path} on the main BMC: {out.strip()[:150]}")


class Impl(Block):
    async def run(self, ctx, p):
        b = ctx.bench
        n = p["n"]
        t_start = time.monotonic()      # P09: counted from the switch-on, so the boot is inside total_s
        sat = b.add_satellite(n, image=p["image"])
        ctx.emit(title_plain=f"Another emulated BMC (number {n}) is switched on next to the main one", result=f"ports ssh {sat.p['ssh']}, https {sat.p['https']}", frm="operator", to=f"bmc{n}", kind="send",
                 ref=f"satellite:{n}:start", plain="A second emulated BMC, a copy of the same image, starts on its own ports on this Mac. Emulated, not real hardware.")
        if sat.state != "running": sat.start()
        redfish_s = await sat.wait_redfish(p["timeout_s"])
        await sat.open_ssh()
        out = {"n": n, "listed_s": None, "total_s": None, "https_port": sat.p["https"], "ssh_port": sat.p["ssh"], "redfish_s": redfish_s, "registered": False, "source_id": None, "prefix": None, "members_before": None, "members_after": None}
        if not p["register"]: return out
        # the main BMC is slow while other emulated BMCs boot on the same CPU: a client with a long timeout for these calls
        agg = httpx.AsyncClient(base_url=str(b.redfish.client.base_url), auth=b.redfish.client.auth, verify=False, timeout=90)
        if p["replace_source"] and getattr(b, "satellite_sources", {}).get(n):
            await agg.delete(f"/redfish/v1/AggregationService/AggregationSources/{b.satellite_sources[n]}")
        before = members_of((await agg.get("/redfish/v1/Managers")).json())
        out["members_before"] = len(before)
        # 1. the main BMC must trust the satellite's certificate and reach it under the name in the certificate
        code, pem = await sat.ssh("sed -n '/BEGIN CERTIFICATE/,/END CERTIFICATE/p' /etc/ssl/certs/https/server.pem")
        if "BEGIN CERTIFICATE" not in pem: raise RuntimeError("the satellite has no server certificate yet: " + pem.strip()[:120])
        h = subject_hash(pem)
        code, listing = await b.ssh(f"ls {TRUST_DIR}/ | grep '^{h}\\.' ; true")
        idx = 0
        while f"{h}.{idx}" in listing.split(): idx += 1
        await put_file(b, f"{TRUST_DIR}/{h}.{idx}", pem)
        await b.ssh(f"grep -q ' {TRUST_NAME}$' /etc/hosts || echo '10.0.2.2 {TRUST_NAME}' >> /etc/hosts")
        b.ssh_event(f"satellite:{n}:trust", f"The main BMC is told to trust satellite {n}'s certificate", f"{h}.{idx}", frm="operator", to="bmcweb", plane="scale", block="scale/satellite",
                    plain="Each emulated BMC makes its own self-signed web certificate. The main BMC only talks to a satellite whose certificate it has been given, and under the name written in it.",
                    eng=f"{TRUST_DIR}/{h}.{idx}; /etc/hosts: 10.0.2.2 {TRUST_NAME}")
        # 2. register
        body = {"HostName": f"https://{TRUST_NAME}:{sat.p['https']}", "UserName": b.c["bmc_user"], "Password": b.c["bmc_password"]}
        r = await agg.post("/redfish/v1/AggregationService/AggregationSources", json=body)
        if r.status_code not in (200, 201): raise RuntimeError(f"registering satellite {n} failed: HTTP {r.status_code} {r.text[:200]}")
        loc = r.headers.get("Location") or ""
        out["source_id"] = loc.rsplit("/", 1)[-1] or None
        if out["source_id"] is None:
            lst = (await agg.get("/redfish/v1/AggregationService/AggregationSources")).json()
            out["source_id"] = members_of(lst)[-1] if members_of(lst) else None
        b.satellite_sources = getattr(b, "satellite_sources", {}); b.satellite_sources[n] = out["source_id"]
        # 3. wait until the satellite's manager shows up with a prefix
        t0 = time.monotonic()
        while time.monotonic() - t0 < 90:
            now = members_of((await agg.get("/redfish/v1/Managers")).json())
            new = [m for m in now if m not in before and "_" in m]
            if new:
                out["prefix"] = new[0].split("_", 1)[0]; out["members_after"] = len(now); out["registered"] = True
                out["listed_s"] = round(time.monotonic() - t0, 1); out["total_s"] = round(time.monotonic() - t_start, 1)      # P09: recorded for E24b
                break
            await asyncio.sleep(3)
        b.satellite_prefix = getattr(b, "satellite_prefix", {}); b.satellite_prefix[n] = out["prefix"]
        ctx.emit(title_plain=f"The main BMC lists satellite {n} under the prefix {out['prefix']}" if out["registered"] else f"The main BMC does not list satellite {n}", result=f"source {out['source_id']}",
                 frm="bmcweb", to=f"bmc{n}", kind="result", status="ok" if out["registered"] else "fail", ref=f"satellite:{n}:registered",
                 plain="The main BMC now answers for the satellite too: its chassis, system and manager appear in the main BMC's lists with a short prefix. (Emulated.)")
        await agg.aclose()
        return out

    async def verify(self, ctx, p):
        o = ctx.outputs
        a = [Assertion("the satellite answers on Redfish", o["redfish_s"] is not None, f"after {o['redfish_s']} s")]
        if p["register"]:
            a += [Assertion("the main BMC lists the satellite under a prefix", o["registered"] and bool(o["prefix"]), f"prefix {o['prefix']}, source {o['source_id']}"),
                  Assertion("the main BMC's manager list grew", (o["members_after"] or 0) > (o["members_before"] or 0), f"{o['members_before']} -> {o['members_after']}")]
            if p.get("max_listed_s"):
                a.append(Assertion(f"listed within {p['max_listed_s']} s of the registration", o["listed_s"] is not None and o["listed_s"] <= p["max_listed_s"], f"listed after {o['listed_s']} s"))
            if p.get("max_total_s"):
                a.append(Assertion(f"back within {p['max_total_s']} s of switching the satellite on", o["total_s"] is not None and o["total_s"] <= p["max_total_s"], f"total {o['total_s']} s (boot {o['redfish_s']} s + listing {o['listed_s']} s)"))
        return a
