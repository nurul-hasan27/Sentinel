"""trust/provision-anchors — show what the BMC trusts. Plain English: read the guard's list."""
import json
from sentinel.sdk import Assertion, Block


class Impl(Block):
    async def run(self, ctx, p):
        b = ctx.bench
        code, out = await b.ssh("ls /etc/sentinel/trust/anchors 2>/dev/null; echo ---; sha256sum /etc/sentinel/trust/anchors/*.der 2>/dev/null; echo ---; cat /etc/sentinel/trust/provisioning.pub 2>/dev/null")
        parts = out.split("---\n")
        anchors = [l.split()[0][:16] + "  " + l.split()[-1].split("/")[-1] for l in parts[1].splitlines() if l.strip()] if len(parts) > 1 else []
        key = parts[2].strip() if len(parts) > 2 else ""
        ledger = [json.loads(l) for l in await b.ledger_lines()]
        rv = [e for e in ledger if e["type"] == "refvals_loaded"]
        out = {"anchors": anchors, "provisioning_key": key[:16], "refvals_loaded": bool(rv), "refvals_sha256": rv[-1]["body"]["sha256"][:16] if rv else ""}
        has = bool(anchors) and bool(key)
        b.ssh_event("trust-store", "The BMC's provisioned trust" if has else "The BMC has NO provisioned trust anchors",
                    f"{len(anchors)} trust anchor(s); reference values {'loaded' if out['refvals_loaded'] else 'not loaded'}",
                    plain=("The BMC will accept only devices whose certificate chain leads to one of these authorities, and will compare firmware fingerprints with the signed known-good values."
                           if has else "Nothing was provisioned: the BMC cannot tell a genuine maker from a forger and would accept any certificate chain it is shown (trust on first use)."),
                    eng="anchors: " + ", ".join(anchors) + f"; provisioning key {key[:16]}; refvals sha256 {out['refvals_sha256']}", frm="trust-store", to="operator", plane="trust",
                    block="trust/provision-anchors", raw=out | {"listing": parts})
        return out

    async def verify(self, ctx, p):
        o = ctx.outputs
        if p["expect"] == "provisioned":
            return [Assertion("at least one trust anchor is provisioned", bool(o["anchors"])), Assertion("signed reference values are loaded", o["refvals_loaded"])]
        return [Assertion("no trust anchor is provisioned", not o["anchors"])]
