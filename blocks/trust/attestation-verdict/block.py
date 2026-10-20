"""trust/attestation-verdict — what did the BMC conclude about the device(s)? Plain English: ask the guard, and where they stopped them."""
import asyncio, json, time
from sentinel.sdk import Assertion, Block

STEP_PLAIN = {"GET_CERTIFICATE": "the certificate check (the maker is not one the BMC trusts)",
              "CHALLENGE": "the challenge (the device could not sign a fresh random number with the key in its certificate)",
              "VCA": "the very first introduction (version, capabilities, algorithms): the device did not answer in time",
              "TRANSPORT": "setting up the conversation (the BMC could not even open a channel to the device)"}


class Impl(Block):
    def _failed_step(self, ctx, b, lane: str) -> str:
        """Where the BMC says it stopped: spdmd's own journal lines first (they name the step); the wire is only the fallback."""
        jp = ctx.run_dir / "journal.jsonl"
        if jp.exists():
            for line in jp.read_text().splitlines():
                try: t = json.loads(line)["text"]
                except (ValueError, KeyError): continue
                if "spdmd" not in t: continue
                if "does not lead to a provisioned trust anchor" in t or "GET_CERTIFICATE failed before challenge" in t: return "GET_CERTIFICATE"
                if "libspdm_challenge_ex failed" in t: return "CHALLENGE"
                if "SPDM VCA failed" in t or "Failed to initialize SPDM connection" in t: return "VCA"
                if "transport not initialized" in t: return "TRANSPORT"
        seen = getattr(b, "_spdm_seen", set())
        if (lane, False, 0x83) in seen or (lane, True, 0x03) in seen:     # fallback: the device answered CHALLENGE_AUTH, so the chain had been accepted
            return "CHALLENGE"
        return "GET_CERTIFICATE"

    async def run(self, ctx, p):
        b = ctx.bench
        want = p["expect_count"] if p["expect_verdict"] != "none" else 0
        t0 = time.monotonic(); rec = []
        while time.monotonic() - t0 < (p["wait_s"] if p["expect_verdict"] != "none" else min(p["wait_s"], 20)):
            led = [json.loads(l) for l in await b.ledger_lines()]
            rec = [e for e in led if e["type"] == "attestation_received"]
            ver = [e for e in led if e["type"] == "verdict" and e["body"].get("kind") == "attestation"]
            if len(ver) >= max(want, 1) and (p["expect_verdict"] != "none"):
                await asyncio.sleep(0.7)       # the hold entry follows the verdict
                led = [json.loads(l) for l in await b.ledger_lines()]
                break
            await asyncio.sleep(1)
        led = [json.loads(l) for l in await b.ledger_lines()]
        recs = [e for e in led if e["type"] == "attestation_received"]
        vers = [e for e in led if e["type"] == "verdict" and e["body"].get("kind") == "attestation"]
        holds = [e for e in led if e["type"] == "hold_set" and str(e["body"].get("hold", "")).startswith("device-untrusted:")]
        out = {"verdicts": [{"device": v["body"]["device"], "verdict": v["body"]["recommendation"], "rule": v["body"]["rule"], "identity": v["body"]["identity"], "measurements": v["body"]["measurements"]} for v in vers],
               "failed_step": "", "mismatched_blocks": [], "hold": holds[-1]["body"]["hold"] if holds else None, "rule": vers[-1]["body"]["rule"] if vers else None,
               "ledger_index": vers[-1]["index"] if vers else None, "journal_hit": None}
        if recs:
            out["mismatched_blocks"] = recs[-1]["body"].get("mismatched_blocks", [])
        lanes = list(getattr(b, "devices", {}).keys())
        if vers and vers[-1]["body"]["identity"] == "failed" and lanes:
            # the device whose identity failed: with one device it is that lane; otherwise the first lane (stories with two devices name the expected step per device)
            out["failed_step"] = self._failed_step(ctx, b, lanes[0])
        for v in vers:
            r = next((e for e in recs if e["index"] == v["body"]["about"]), None)
            b.ssh_event(f"attest-verdict:{v['index']}", f"BMC verdict on {v['body']['device']}: {v['body']['recommendation'].upper()}", v["body"]["text"],
                        plain=v["body"]["text"] + (f" It was stopped at {STEP_PLAIN[out['failed_step']]}." if out["failed_step"] and v is vers[-1] else ""),
                        eng=f"rule {v['body']['rule']}; identity={v['body']['identity']}; measurements={v['body']['measurements']}" + (f"; refvals {r['body'].get('refvals_sha256', '')[:12]}" if r else "") + (f"; note: {r['body']['measurements_note']}" if r and r['body'].get('measurements_note') else ""),
                        status="ok" if v["body"]["recommendation"] == "trusted" else "fail", kind="decision", frm="appraiser", to="ledger", plane="trust", block="trust/attestation-verdict",
                        corr={"ledger_index": v["index"], "ledger_hash": v["hash"][:16]}, raw=v)
        if p["journal_contains"]:
            jp = ctx.run_dir / "journal.jsonl"
            if jp.exists():
                for line in jp.read_text().splitlines():
                    if p["journal_contains"] in line:
                        out["journal_hit"] = json.loads(line)["text"][:200]; break
        return out

    async def verify(self, ctx, p):
        o, a = ctx.outputs, []
        ev = p["expect_verdict"]
        if ev == "none":
            a.append(Assertion("the BMC reached no verdict (it cannot judge this device)", not o["verdicts"], f"unexpected verdicts: {o['verdicts']}"))
        elif ev:
            a.append(Assertion(f"{p['expect_count']} verdict(s) arrived", len(o["verdicts"]) >= p["expect_count"], f"got {len(o['verdicts'])}"))
            last = [v["verdict"] for v in o["verdicts"]]
            a.append(Assertion(f"verdict is {ev}", bool(last) and all(v == ev for v in last[-p["expect_count"]:]), f"verdicts: {last}"))
        if p["expect_max_trusted"] >= 0:
            n = sum(1 for v in o["verdicts"] if v["verdict"] == "trusted")
            a.append(Assertion(f"at most {p['expect_max_trusted']} device(s) trusted", n <= p["expect_max_trusted"], f"{n} trusted"))
        if p["expect_verdict_set"]:                    # order-free: which device the BMC reaches first depends on boot order
            got = sorted(v["verdict"] for v in o["verdicts"]); want = sorted(x.strip() for x in p["expect_verdict_set"].split(","))
            a.append(Assertion(f"the verdicts are {want} (any order)", got == want, f"got {got}"))
        if p["expect_verdicts"]:
            def eid(v):                                   # device names look like "1_9": network_endpoint
                try: return int(v["device"].rsplit("_", 1)[1])
                except (IndexError, ValueError): return 0
            got = [v["verdict"] for v in sorted(o["verdicts"], key=eid)]
            want = [x.strip() for x in p["expect_verdicts"].split(",")]
            a.append(Assertion(f"verdicts by endpoint are {want}", got == want, f"got {got}"))
        if p["expect_failed_step"]:
            a.append(Assertion(f"refused at {p['expect_failed_step']}", o["failed_step"] == p["expect_failed_step"], f"failed step: {o['failed_step'] or 'none'}"))
        if p["expect_mismatched"]:
            want = sorted(int(x) for x in p["expect_mismatched"].split(","))
            a.append(Assertion("the changed measurement blocks are named", sorted(o["mismatched_blocks"]) == want, f"named {o['mismatched_blocks']}, expected {want}"))
        if p["journal_contains"]:
            a.append(Assertion("the BMC journal shows the expected line", o["journal_hit"] is not None, f"no journal line contains {p['journal_contains']!r}"))
        return a
