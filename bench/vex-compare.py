#!/usr/bin/env python3
"""vex-compare.py — (31) compares oe-core's vex.bbclass per-recipe CVE status files with our OpenVEX triage, and (24) diffs the SBOM of the default and hardened images.
Plain English: shows where the Yocto build already knows a CVE does not apply, where we agree or disagree, and whether both image variants contain the same parts.
Links: ADR 0051, docs/security/TRIAGE.md, P09 deviations 24 and 31. Writes evidence/P09/vex/yocto-compare.json and sbom-variants.json."""
import csv, glob, json
from pathlib import Path

R = Path(__file__).resolve().parents[1]; V = R / "evidence/P09/vex"
# --- 31: vex.bbclass statuses by CVE id
yocto = {}
for f in glob.glob(str(V / "yocto-vex/cve/*_cve.json")):
    d = json.load(open(f))
    for pk in d.get("package", []):
        for i in pk.get("issue", []):
            yocto.setdefault(i["id"], []).append({"recipe": pk["name"], "version": pk.get("version"), "status": i.get("status"), "detail": i.get("detail"), "description": i.get("description")})
rows = list(csv.DictReader(open(V / "triage.csv")))
cmp = {"ours": len(rows), "in_yocto_vex": 0, "agree": [], "differ": [], "only_ours": []}
for r in rows:
    y = yocto.get(r["id"])
    if not y:
        cmp["only_ours"].append(r["id"]); continue
    cmp["in_yocto_vex"] += 1
    ys = {x["status"] for x in y}
    ignored = "Ignored" in ys or "Patched" in ys
    ours_na = r["status"] in ("not_affected", "fixed")
    (cmp["agree"] if ignored == ours_na else cmp["differ"]).append({"id": r["id"], "component": r["component"], "ours": r["status"], "yocto": sorted(ys), "yocto_detail": y[0].get("detail")})
cmp["yocto_statuses_total"] = sum(len(v) for v in yocto.values()); cmp["yocto_cve_ids"] = len(yocto)
(V / "yocto-compare.json").write_text(json.dumps(cmp, indent=1))
print("31:", {k: (len(v) if isinstance(v, list) else v) for k, v in cmp.items()})

# --- 24: SBOM per variant
def pkgs(p):
    d = json.load(open(p)); out = {}
    for e in d.get("@graph", []):
        if e.get("type") == "software_Package" and e.get("software_packageVersion"):
            out[e.get("name")] = e["software_packageVersion"]
    return out
base = R / "evidence/P09/footprint/buildhistory-s19"
a, b = pkgs(base / "default/obmc-phosphor-image-evb-ast2600.spdx.json"), pkgs(base / "hardened/obmc-phosphor-image-evb-ast2600.spdx.json")
sv = {"default_packages": len(a), "hardened_packages": len(b), "only_default": sorted(set(a) - set(b)), "only_hardened": sorted(set(b) - set(a)),
      "version_differs": {k: [a[k], b[k]] for k in set(a) & set(b) if a[k] != b[k]}}
tri = {r["component"] for r in rows}
sv["triage_components_only_in_default"] = sorted(tri & (set(a) - set(b))); sv["triage_components_only_in_hardened"] = sorted(tri & (set(b) - set(a)))
(V / "sbom-variants.json").write_text(json.dumps(sv, indent=1))
print("24:", {k: (len(v) if isinstance(v, (list, dict)) else v) for k, v in sv.items()}); print("triage components missing from hardened:", sv["triage_components_only_in_default"])
