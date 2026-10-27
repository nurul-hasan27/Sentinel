"""scale/peer-leak — report a leak to one BMC of the pair and time its answer (P08, A2). EMULATED.
Plain English: shout 'water!' and time how long the room takes to react. README: blocks/scale/peer-leak/README.md"""
import asyncio, re, time
from sentinel.peer import peer_state
from sentinel.sdk import Assertion, Block

COORD = "xyz.openbmc_project.Sentinel.Coordinator /xyz/openbmc_project/sentinel/coordinator xyz.openbmc_project.Sentinel.Coordinator1"


def parse_holds(out: str) -> list[str]:
    return re.findall(r'"([^"]+)"', out.split(" ", 2)[-1]) if out.strip().startswith("as") else []


class Impl(Block):
    async def run(self, ctx, p):
        b = ctx.bench; n = p["instance"]
        sat = b.satellites.get(n) if hasattr(b, "satellites") else None
        if sat is None: raise RuntimeError(f"no BMC {n}: start the pair with scale/peer-pair first")
        t0 = time.monotonic()
        code, out = await sat.ssh(f"busctl call {COORD} ReportFacility ssss leak {p['name']} {p['level']} {p['state']} 2>&1")
        answer_s = round(time.monotonic() - t0, 2)
        m = re.match(r'^\(?s{4}[a-z]+\)?\s+"((?:[^"\\]|\\.)*)"\s+"((?:[^"\\]|\\.)*)"', out.strip())
        rec, rule = (m.group(1), m.group(2)) if m else ("", "")
        if code != 0 or not m: raise RuntimeError(f"ReportFacility on BMC {n} failed: {out.strip()[:200]}")
        code, hout = await sat.ssh(f"busctl call {COORD} Holds 2>&1")
        holds = parse_holds(hout)
        ctx.emit(title_plain=f"BMC {n} answered the leak report in {answer_s} s", result=f"{rec} ({rule}); open holds: {', '.join(holds) or 'none'}", frm=f"bmc{n}", to="operator", kind="result", ref=f"leak:{n}",
                 plain="The BMC ran its safety response for a leak. The bench measured how long it took.")
        copied = None
        if p["wait_copied"] and getattr(b, "pair", None) and n == b.pair["active"]:
            partner = b.pair["passive"]
            t1 = time.monotonic()
            while time.monotonic() - t1 < 30:
                me, other = await peer_state(n), await peer_state(partner)
                if me and other and other["copy_size"] >= me["ledger_size"]:
                    copied = round(time.monotonic() - t1, 1)
                    break
                await asyncio.sleep(0.5)
            ctx.emit(title_plain=f"The partner's copy of the ledger " + (f"has the leak hold after {copied} s" if copied is not None else "did not catch up in 30 s"), result="copied" if copied is not None else "behind",
                     frm=f"bmc{n}", to=f"bmc{partner}", kind="result", status="ok" if copied is not None else "fail", ref=f"leak:{n}:copied", plain="The waiting BMC reads the new ledger lines from its partner and checks the chain.")
        return {"instance": n, "answer_s": answer_s, "rule": rule, "recommendation": rec, "holds": holds, "copied_s": copied}

    async def verify(self, ctx, p):
        o = ctx.outputs
        a = [Assertion("the BMC answered with a response rule", bool(o["rule"]), f"{o['recommendation']} / {o['rule']}")]
        if p["level"] == "critical" and p["state"] == "asserted": a.append(Assertion("a leak hold is open", "leak-critical" in o["holds"], f"holds {o['holds']}"))
        if p["max_answer_s"]: a.append(Assertion(f"answered within {p['max_answer_s']} s", o["answer_s"] <= p["max_answer_s"], f"{o['answer_s']} s"))
        if p["wait_copied"] and getattr(ctx.bench, "pair", None) and o["instance"] == ctx.bench.pair["active"]: a.append(Assertion("the partner's copy caught up", o["copied_s"] is not None, f"{o['copied_s']} s"))
        return a
