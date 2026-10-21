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
        if p["mitigate"] == "redfish-off" and before:
            r = await b.redfish.client.patch(NETPROTO, json={"IPMI": {"ProtocolEnabled": False}})
            b.sink({"probe": "redfish", "ref": "rakp:patch", "text": f"PATCH NetworkProtocol IPMI off -> {r.status_code}", "raw": {"status": r.status_code},
                    "event": {"plane": "shield", "block_id": "shield/rakp-default-key", "from": "operator", "to": "bmcweb", "kind": "send", "status": "ok" if r.status_code < 300 else "fail",
                              "title_plain": "IPMI over the network was switched off through the web interface", "result": f"HTTP {r.status_code}",
                              "plain": "The documented switch for this door was used.", "source": {"probe": "redfish", "ref": "rakp:patch"}}})
            for _ in range(12):
                await asyncio.sleep(2)
                after = ipmi_open(await b.listening_ports())
                if not after: break
            ctx.emit(title_plain=("Door closed after the switch" if not after else "Door STILL open after the switch"), result=f"UDP 623 listening: {after}",
                     frm="ipmi-net", to="operator", kind="decision", status="ok" if not after else "fail", ref="rakp:after",
                     plain="Switching IPMI off through the web interface stops the program from listening.", detail_eng="Redfish PATCH IPMI.ProtocolEnabled=false -> srvcfg stops phosphor-ipmi-net socket")
        return {"constant_found": bool(const), "port_open": before, "port_open_after": after, "fingerprint": const[0].fingerprint if const else "", "redfish_state": rf.get("ProtocolEnabled")}

    async def verify(self, ctx, p):
        o, a = ctx.outputs, []
        a.append(Assertion("the weak-default constant is as expected", o["constant_found"] == p["expect_constant"], f"found={o['constant_found']}, expected {p['expect_constant']}"))
        a.append(Assertion("the IPMI port state is as expected", o["port_open"] == p["expect_port_open"], f"open={o['port_open']}, expected {p['expect_port_open']}"))
        if p["expect_port_open_after"]:
            want = p["expect_port_open_after"] == "open"
            a.append(Assertion("after the switch the port state is as expected", o["port_open_after"] == want, f"open after={o['port_open_after']}"))
        return a
