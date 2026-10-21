"""shield/exposure — which doors are open. Plain English: walk round the building and try every door against the plan.
README: blocks/shield/exposure/README.md"""
from sentinel.sdk import Assertion, Block

NAMES = {22: "ssh", 443: "https (web interface)", 2200: "host console over ssh", 623: "IPMI over LAN", 5353: "mDNS (avahi)", 5900: "remote console (VNC)", 5355: "name resolution (LLMNR)", 427: "service discovery (SLP)"}


def key(d): return f"{d['port']}/{d['proto']}"


def split(csv: str) -> set:
    return {x.strip() for x in csv.split(",") if x.strip()}


class Impl(Block):
    async def run(self, ctx, p):
        if p["settle_s"] and hasattr(ctx.bench, "settle"):
            await ctx.bench.settle(p["settle_s"])
        ports = [d for d in await ctx.bench.listening_ports() if not d["loopback"]]
        listening = sorted({key(d) for d in ports}, key=lambda k: (k.split("/")[1], int(k.split("/")[0])))
        documented = split(p["documented"])
        und = [k for k in listening if k not in documented]
        closed = sorted(documented - set(listening))
        ctx.emit(title_plain=f"{len(listening)} network doors are open from outside; {len(und)} are not on the documented list", result="listening: " + ", ".join(listening) + "; not documented: " + (", ".join(und) or "none"),
                 frm="operator", to="bmcweb", kind="decision", status="fail" if und else "ok", ref="exposure:list",
                 plain="; ".join(f"{k} = {NAMES.get(int(k.split('/')[0]), 'unknown')}" for k in listening),
                 detail_eng="socket table of the BMC (/proc/net) minus loopback-only sockets, compared with OpenBMC docs security/network-security-considerations.md")
        return {"listening": listening, "undocumented": und, "documented_closed": closed}

    async def verify(self, ctx, p):
        want = sorted(split(p["expect_undocumented"]))
        got = sorted(ctx.outputs["undocumented"])
        return [Assertion("undocumented open doors are exactly the expected ones", got == want, f"found {got}, expected {want}")]
