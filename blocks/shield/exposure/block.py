"""shield/exposure — which doors are open. Plain English: walk round the building and try every door against the plan.
README: blocks/shield/exposure/README.md"""
import asyncio
from sentinel.sdk import Assertion, Block

NAMES = {22: "ssh", 443: "https (web interface)", 2200: "host console over ssh", 623: "IPMI over LAN", 5353: "mDNS (avahi)", 5900: "remote console (VNC)", 5355: "name resolution (LLMNR)", 427: "service discovery (SLP)"}


def key(d): return f"{d['port']}/{d['proto']}"


def split(csv: str) -> set:
    return {x.strip() for x in csv.split(",") if x.strip()}


class Impl(Block):
    async def run(self, ctx, p):
        if p["settle_s"] and hasattr(ctx.bench, "settle"):
            await ctx.bench.settle(p["settle_s"])
        # A door must be open in every one of `samples` looks, `gap_s` apart. A short-lived client socket (for example the BMC's own time client, seen in about 1 look in 14
        # on the P07a image) is not a door: it is listed as transient, never hidden.
        looks = []
        for i in range(p["samples"]):
            if i: await asyncio.sleep(p["gap_s"])
            looks.append({key(d) for d in await ctx.bench.listening_ports() if not d["loopback"]})
        sortkey = lambda k: (k.split("/")[1], int(k.split("/")[0]))
        ports = set.intersection(*looks)
        transient = sorted(set.union(*looks) - ports, key=sortkey)
        listening = sorted(ports, key=sortkey)
        documented = split(p["documented"])
        und = [k for k in listening if k not in documented]
        closed = sorted(documented - set(listening))
        ctx.emit(title_plain=f"{len(listening)} network doors are open from outside; {len(und)} are not on the documented list", result="listening: " + ", ".join(listening) + "; not documented: " + (", ".join(und) or "none"),
                 frm="operator", to="bmcweb", kind="decision", status="fail" if und else "ok", ref="exposure:list",
                 plain="; ".join(f"{k} = {NAMES.get(int(k.split('/')[0]), 'unknown')}" for k in listening),
                 detail_eng=(f"seen only in some of {p['samples']} looks (client sockets, not counted): {transient}; " if transient else "") + "socket table of the BMC (/proc/net) minus loopback-only sockets, in every one of the looks, compared with OpenBMC docs security/network-security-considerations.md")
        return {"listening": listening, "undocumented": und, "documented_closed": closed, "transient": transient}

    async def verify(self, ctx, p):
        want = sorted(split(p["expect_undocumented"]))
        got = sorted(ctx.outputs["undocumented"])
        return [Assertion("undocumented open doors are exactly the expected ones", got == want, f"found {got}, expected {want}")]
