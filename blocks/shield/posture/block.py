"""shield/posture — a hardening score with the evidence behind every point. Plain English: the building safety checklist.
README: blocks/shield/posture/README.md"""
import asyncio
import httpx
from pathlib import Path
from sentinel.sdk import Assertion, Block
from sentinel.shield import posture, secrets

ROOT = Path(__file__).resolve().parents[3]
DOCUMENTED = {"22/tcp", "443/tcp", "2200/tcp", "623/udp", "5355/udp", "5355/tcp", "427/udp", "427/tcp"}
PAGES = ["/redfish/v1/Systems", "/redfish/v1/Managers", "/redfish/v1/Chassis", "/redfish/v1/AccountService", "/redfish/v1/UpdateService"]


def tar_path(image: str) -> Path:
    return ROOT / "bench/.cache/p06/export" / f"rootfs-{image}.tar.gz"


async def gather(b, image: str) -> dict:
    f = {}
    ports = [d for d in await b.listening_ports() if not d["loopback"]]
    keys = {f"{d['port']}/{d['proto']}" for d in ports}
    f["ipmi_port_open"] = "623/udp" in keys
    f["http_port_open"] = "80/tcp" in keys
    f["undocumented_ports"] = sorted(keys - DOCUMENTED)
    np = (await b.redfish.get("/redfish/v1/Managers/bmc/NetworkProtocol"))["body"]
    f["ipmi_enabled"] = (np.get("IPMI") or {}).get("ProtocolEnabled")
    acc = (await b.redfish.get("/redfish/v1/AccountService"))["body"]
    f["lockout_threshold"] = acc.get("AccountLockoutThreshold")
    f["min_password_length"] = acc.get("MinPasswordLength")
    async with httpx.AsyncClient(base_url=f"https://127.0.0.1:{b.c['https_port']}", verify=False, timeout=30) as stranger:
        f["anonymous_codes"] = {u: (await stranger.get(u)).status_code for u in PAGES}
    tar = tar_path(image)
    hits = await asyncio.to_thread(secrets.scan_rootfs, str(tar)) if tar.exists() else None
    if hits is not None:
        rules = {h.rule for h in hits}
        f["signing_key_installed"] = "no-image-signing-key" not in rules
        f["signing_key_public"] = "signing-key-is-public" in rules
        f["baked_keys"] = bool(rules & {"baked-host-key", "private-key-in-image"})
        f["password_change_required"] = not any(h.rule == "factory-root-password" and h.severity == "high" for h in hits)
    return f


class Impl(Block):
    async def run(self, ctx, p):
        if p["settle_s"] and hasattr(ctx.bench, "settle"):
            await ctx.bench.settle(p["settle_s"])
        f = await gather(ctx.bench, p["image"])
        items = posture.evaluate(f)
        sc = posture.score(items)
        (ctx.run_dir / "posture.txt").write_text(f"score {sc}/100\n" + posture.format_items(items) + "\n")
        for i in items:
            ref = f"posture:{i['id']}"
            ctx.bench.sink({"probe": "ssh", "ref": ref, "text": f"posture {i['id']} {'pass' if i['ok'] else 'fail'}", "raw": i,
                            "event": {"plane": "shield", "block_id": "shield/posture", "from": "posture-checker", "to": "operator", "kind": "result", "status": "ok" if i["ok"] else "fail",
                                      "title_plain": f"{'PASS' if i['ok'] else 'FAIL'} ({i['weight']}): {i['question']}", "result": i["evidence"],
                                      "plain": f"Source: {i['source']}", "detail_eng": f"weight {i['weight']}; kind {i['kind']}", "source": {"probe": "ssh", "ref": ref}}})
        ctx.emit(title_plain=f"Posture score {sc} / 100", result=f"{sum(1 for i in items if i['ok'])} of {len(items)} questions pass", frm="posture-checker", to="operator", kind="decision",
                 status="ok" if sc >= 80 else "fail", ref="posture:score",
                 plain="This is our checklist, mapped to public guidance. It is not a certification and not a standard.", detail_eng="orchestrator/sentinel/shield/posture.py; report in the run folder: posture.txt")
        return {"score": sc, "passed": [i["id"] for i in items if i["ok"]], "failed": [i["id"] for i in items if not i["ok"]], "items": items}

    async def verify(self, ctx, p):
        o = ctx.outputs
        a = [Assertion("score within the expected range", p["min_score"] <= o["score"] <= p["max_score"], f"score {o['score']}, expected {p['min_score']}..{p['max_score']}")]
        if p["expect_failed"]:
            want = sorted(x.strip() for x in p["expect_failed"].split(",") if x.strip())
            a.append(Assertion("the failing items are exactly the expected ones", sorted(o["failed"]) == want, f"failing {sorted(o['failed'])}, expected {want}"))
        return a
