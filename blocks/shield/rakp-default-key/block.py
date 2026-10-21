"""shield/rakp-default-key — IPMI door and the known weak default, without attacking. Plain English: is the side door open and does it use the factory key?
README: blocks/shield/rakp-default-key/README.md"""
import asyncio
from pathlib import Path
from sentinel.sdk import Assertion, Block
from sentinel.shield import secrets

ROOT = Path(__file__).resolve().parents[3]
NETPROTO = "/redfish/v1/Managers/bmc/NetworkProtocol"


def rootfs_tar(image: str) -> Path:
    return ROOT / "bench/.cache/p06/export" / f"rootfs-{image}.tar.gz"


def ipmi_open(ports) -> bool:
    return any(p["port"] == 623 and p["proto"] == "udp" for p in ports)


class Impl(Block):
    async def run(self, ctx, p):
        b = ctx.bench
        tar = rootfs_tar(p["image"])
        hits = await asyncio.to_thread(secrets.scan_rootfs, str(tar)) if tar.exists() else []
        const = [h for h in hits if h.rule == "ipmi-default-key-constant"]
        ctx.emit(title_plain=("The IPMI daemon in this image contains the known weak default" if const else "No IPMI daemon with the known weak default in this image"),
                 result=(f"{const[0].path} (fingerprint {const[0].fingerprint})" if const else "not present"),
                 frm="operator", to="ipmi-net", kind="decision", status="fail" if const else "ok", ref="rakp:static",
                 plain=("Public advisory CVE-2026-16141 describes a fixed initial secret in this program. We only note that it is there; nothing is sent to it." if const else
                        "The program that carries it is not installed, so this door does not exist."),
                 detail_eng="static scan of the image rootfs (shield/secrets.py rule ipmi-default-key-constant); no network traffic to port 623.")
        ports = await b.listening_ports()
        before = ipmi_open(ports)
        rf = (await b.redfish.get(NETPROTO))["body"].get("IPMI", {})
        ctx.emit(title_plain=("IPMI over the network is OPEN (UDP 623)" if before else "IPMI over the network is closed (UDP 623 not listening)"),
                 result=f"UDP 623 listening: {before}; Redfish IPMI.ProtocolEnabled: {rf.get('ProtocolEnabled', 'not offered')}",
                 frm="ipmi-net", to="operator", kind="result", status="fail" if before else "ok", ref="rakp:port",
                 plain="Read from the BMC's own socket table, not guessed from outside.", detail_eng="cat /proc/net/udp6 over SSH (dev only)")
        after = None
        if p["mitigate"] == "stop-units" and before:
            code, out = await b.ssh("systemctl disable --now phosphor-ipmi-net@eth0.socket phosphor-ipmi-net@eth0.service 2>&1; systemctl is-active phosphor-ipmi-net@eth0.socket")
            b.sink({"probe": "ssh", "ref": "rakp:stop", "text": f"systemctl disable --now phosphor-ipmi-net@eth0 -> {code}: {out.strip()[:120]}", "raw": {"rc": code, "out": out},
                    "event": {"plane": "shield", "block_id": "shield/rakp-default-key", "from": "operator", "to": "ipmi-net", "kind": "send", "status": "ok" if code == 0 else "fail",
                              "title_plain": "The IPMI-over-network service was stopped and disabled", "result": out.strip().splitlines()[-1] if out.strip() else f"rc {code}",
                              "plain": "There is no working switch for this in the web interface on this build (it is read-only), so the service itself is stopped, as an administrator would on the BMC's shell.",
                              "detail_eng": "systemctl disable --now phosphor-ipmi-net@eth0.socket phosphor-ipmi-net@eth0.service (dev SSH). Redfish IPMI.ProtocolEnabled is read-only at this bmcweb pin; srvcfg-manager exposes no objects here.",
                              "source": {"probe": "ssh", "ref": "rakp:stop"}}})
            for _ in range(8):
                await asyncio.sleep(2)
                after = ipmi_open(await b.listening_ports())
                if not after: break
            ctx.emit(title_plain=("Door closed after stopping the service" if not after else "Door STILL open after stopping the service"), result=f"UDP 623 listening: {after}",
                     frm="ipmi-net", to="operator", kind="decision", status="ok" if not after else "fail", ref="rakp:after",
                     plain="Stopping the service (and its socket) stops the listening.", detail_eng="read back from /proc/net/udp6")
        return {"constant_found": bool(const), "port_open": before, "port_open_after": after, "fingerprint": const[0].fingerprint if const else "", "redfish_state": rf.get("ProtocolEnabled")}

    async def verify(self, ctx, p):
        o, a = ctx.outputs, []
        a.append(Assertion("the weak-default constant is as expected", o["constant_found"] == p["expect_constant"], f"found={o['constant_found']}, expected {p['expect_constant']}"))
        a.append(Assertion("the IPMI port state is as expected", o["port_open"] == p["expect_port_open"], f"open={o['port_open']}, expected {p['expect_port_open']}"))
        if p["expect_port_open_after"]:
            want = p["expect_port_open_after"] == "open"
            a.append(Assertion("after the switch the port state is as expected", o["port_open_after"] == want, f"open after={o['port_open_after']}"))
        return a
