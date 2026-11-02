#!/usr/bin/env python3
"""scan-compare.py — compares the sbom-cve-check results of the default and hardened s19 SBOMs with each other and with the s17 triage (P09 deviation 24).
Plain English: shows whether the two image variants have the same known-advisory list and whether anything new needs triage.
Writes evidence/P09/vex/variants/scan-compare.json."""
import csv, json
from pathlib import Path

V = Path(__file__).resolve().parents[1] / "evidence/P09/vex"
rows = lambda p: list(csv.DictReader(open(p)))
d, h = rows(V / "variants/sbom-cve-check-default.csv"), rows(V / "variants/sbom-cve-check-hardened.csv")
old = rows(V / "sbom-cve-check-all.csv")
tri = {r["id"] + "|" + r["component"] for r in csv.DictReader(open(V / "triage.csv"))}
key = lambda r: (r["vuln-id"], r["package names"].split(";")[0].strip())
sd, sh, so = {key(r) for r in d}, {key(r) for r in h}, {key(r) for r in old}
hi = lambda rs: {key(r) for r in rs if r["scorev3"] and float(r["scorev3"]) >= 7}
out = {"default_findings": len(sd), "hardened_findings": len(sh), "s17_findings_earlier": len(so),
       "default_minus_hardened": sorted(map(list, sd - sh)), "hardened_minus_default": sorted(map(list, sh - sd)),
       "new_vs_s17": sorted(map(list, sd - so)), "gone_vs_s17": sorted(map(list, so - sd)),
       "cvss7_default": len(hi(d)), "cvss7_hardened": len(hi(h)),
       "cvss7_default_not_in_triage": sorted({a for a, b in hi(d)} - {t.split("|")[0] for t in tri}),
       "triage_ids_not_cvss7_in_default": sorted({t.split("|")[0] for t in tri} - {a for a, b in hi(d)})}
(V / "variants/scan-compare.json").write_text(json.dumps(out, indent=1))
print({k: (len(v) if isinstance(v, list) else v) for k, v in out.items()})
print("new vs s17:", out["new_vs_s17"][:6]); print("not in triage:", out["cvss7_default_not_in_triage"][:8]); print("triage rows no longer cvss7:", out["triage_ids_not_cvss7_in_default"][:8])
