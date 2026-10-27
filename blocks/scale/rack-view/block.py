"""scale/rack-view — look at the rack through the main BMC and compare with each satellite directly (P08, A1). EMULATED.
Plain English: ask the head waiter about each floor, then walk up and check. README: blocks/scale/rack-view/README.md"""
import asyncio, json, time
import httpx
from sentinel.sdk import Assertion, Block


def strip_prefix(obj, prefix: str):
    return json.loads(json.dumps(obj, sort_keys=True).replace(f"{prefix}_", ""))


def drop_fragments(obj):
    """The aggregator rewrites an embedded link such as /redfish/v1/Managers/bmc#/Oem/OpenBmc to /redfish/v1/Managers/bmc (the fragment is lost; measured in P08 on bmcweb 3cccbdb48e).
    Both sides are compared without the fragment so that this known difference is named in the docs and does not hide a real one."""
    if isinstance(obj, dict): return {k: (v.split("#", 1)[0] if k == "@odata.id" and isinstance(v, str) else drop_fragments(v)) for k, v in obj.items()}
    if isinstance(obj, list): return [drop_fragments(x) for x in obj]
    return obj


def differing_keys(a: dict, b: dict, ignore: set) -> list[str]:
    ks = (set(a) | set(b)) - ignore
    return sorted(k for k in ks if json.dumps(a.get(k), sort_keys=True) != json.dumps(b.get(k), sort_keys=True))


class Impl(Block):
    async def run(self, ctx, p):
        b = ctx.bench
        base = dict(base_url=str(b.redfish.client.base_url), auth=b.redfish.client.auth, verify=False)
        agg = httpx.AsyncClient(timeout=60, **base)      # the list can be slow while several emulated BMCs share the CPU
        ignore = {k.strip() for k in p["ignore_keys"].split(",") if k.strip()}
        want_down = {int(x) for x in p["expect_unreachable"].split(",") if x.strip()}
        agg = httpx.AsyncClient(timeout=p["max_fail_s"] + 30, **base)        # with a frozen satellite the merged list takes about 40 s (measured in P08)
        if want_down:       # the merged list takes about 37 s while a satellite is frozen and some clients are dropped after 18 s (measured in P08): not asked while one is frozen
            names = ["bmc"] + [f"{pf}_bmc" for _, pf in sorted(getattr(b, "satellite_prefix", {}).items())]
        else:
            list_attempts = 0
            for list_attempt in range(1 + p["retries"]):     # right after a satellite is released, the main BMC can drop the first list request while it re-opens its connection to it
                list_attempts += 1
                try:
                    mem = (await agg.get("/redfish/v1/Managers")).json(); break
                except httpx.TransportError:
                    if list_attempt == p["retries"]: raise
                    await asyncio.sleep(5)
            names = [m["@odata.id"].rsplit("/", 1)[-1] for m in mem.get("Members", [])]
        out = {"members": names, "satellites": {}, "all_equal": True, "unreachable_ok": True, "local_ms": None, "local_ok": True}
        if want_down:
            t0 = time.monotonic()
            try: lr = await agg.get("/redfish/v1/Managers/bmc"); out["local_ok"] = lr.status_code == 200 and (time.monotonic() - t0) <= p["local_max_s"]
            except Exception: out["local_ok"] = False
            out["local_ms"] = int((time.monotonic() - t0) * 1000)
        ctx.emit(title_plain=f"The main BMC's manager list has {len(names)} entries" + (f" (attempt {list_attempts})" if not want_down and list_attempts > 1 else ""), result=", ".join(names)[:80], frm="operator", to="bmcweb", kind="result", ref="rack:list",
                 plain="One list for the whole rack, from the main BMC. Entries with a prefix belong to satellites.")
        for n, prefix in sorted(getattr(b, "satellite_prefix", {}).items()):
            sat = b.satellites[n]
            rec = {"prefix": prefix, "via_status": None, "via_ms": None, "direct_status": None, "equal": None, "differing": [], "expected_down": n in want_down}
            t0 = time.monotonic(); via = None; rec["attempts"] = 0
            tries = 1 if n in want_down else 1 + p["retries"]
            for attempt in range(tries):
                rec["attempts"] += 1; t0 = time.monotonic()
                try:
                    async with httpx.AsyncClient(timeout=(p["max_fail_s"] if n in want_down else p["via_timeout_s"]), **base) as one:
                        r = await one.get(f"/redfish/v1/Managers/{prefix}_bmc")
                    rec["via_status"] = r.status_code; via = r.json() if r.status_code == 200 else None
                except Exception as e:
                    rec["via_status"] = f"no answer ({type(e).__name__})"; via = None
                if via is not None or attempt == tries - 1: break
                await asyncio.sleep(5)       # a satellite that has just finished booting can be slow to answer its first forwarded request
            rec["via_ms"] = int((time.monotonic() - t0) * 1000)
            try:
                d = await sat.client.get("/redfish/v1/Managers/bmc") if sat.client else None
                rec["direct_status"] = d.status_code if d is not None else None
                direct = d.json() if d is not None and d.status_code == 200 else None
            except Exception as e:
                rec["direct_status"] = f"no answer ({type(e).__name__})"; direct = None
            if via is not None and direct is not None and p["compare_direct"]:
                sv = drop_fragments(strip_prefix(via, prefix)); direct = drop_fragments(direct)
                rec["differing"] = differing_keys(sv, direct, ignore); rec["equal"] = not rec["differing"]
                rec["diff_detail"] = {k: [json.dumps(sv.get(k), sort_keys=True)[:300], json.dumps(direct.get(k), sort_keys=True)[:300]] for k in rec["differing"][:3]}
                out["all_equal"] &= rec["equal"]
            if n in want_down:
                ok = rec["via_status"] != 200 and rec["via_ms"] <= p["max_fail_s"] * 1000
                out["unreachable_ok"] &= ok
            out["satellites"][str(n)] = rec
            ctx.emit(title_plain=(f"Satellite {n} through the main BMC: answer {rec['via_status']} in {rec['via_ms']} ms" + (f" (attempt {rec['attempts']})" if rec["attempts"] > 1 else "") + (", identical to its own answer" if rec["equal"] else (f", differs in {rec['differing']}" if rec["equal"] is False else ""))),
                     result="reported unreachable" if n in want_down and rec["via_status"] != 200 else str(rec["via_status"]), frm="bmcweb", to=f"bmc{n}", kind="result", ref=f"rack:{n}",
                     status="ok" if (rec["via_status"] == 200) != (n in want_down) else "fail",
                     plain="What the main BMC says about a satellite, compared with what the satellite says about itself. A frozen satellite must be reported as not answering, quickly.",
                     detail_eng=(json.dumps(rec.get("diff_detail"))[:700] if rec.get("diff_detail") else ""))
        await agg.aclose()
        return out

    async def verify(self, ctx, p):
        o = ctx.outputs
        sats = o["satellites"]
        a = []
        if p["expect_members"]:
            a.append(Assertion(f"the rack has {p['expect_members']} satellites registered", len(sats) == p["expect_members"], f"{len(sats)} satellites, manager list {o['members']}"))
        up = {k: v for k, v in sats.items() if not v["expected_down"]}
        a.append(Assertion("every healthy satellite answers through the main BMC", all(v["via_status"] == 200 for v in up.values()), json.dumps({k: v["via_status"] for k, v in up.items()})))
        if p["compare_direct"] and up:
            a.append(Assertion("what the main BMC says equals what the satellite says (apart from the prefix)", o["all_equal"], json.dumps({k: v["differing"] for k, v in up.items() if v["differing"]}) or "identical"))
        down = {k: v for k, v in sats.items() if v["expected_down"]}
        if down:
            a.append(Assertion(f"the main BMC's own resources still answer within {p['local_max_s']} s while a satellite is frozen", o["local_ok"], f"{o['local_ms']} ms"))
            a.append(Assertion(f"a satellite that does not answer is reported within {p['max_fail_s']} s", o["unreachable_ok"], json.dumps({k: [v["via_status"], v["via_ms"]] for k, v in down.items()})))
        return a
