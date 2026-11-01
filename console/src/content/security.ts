/** security.ts — the default-versus-hardened table and the triage limits for the Security screen.
 *  Plain English: results of the Shield phase (P06) and the limits of the CVE triage, each tied to its report.
 *  Links: src/screens/Security.tsx, docs/phases/P06-shield/REPORT.md, docs/adr/0051-vex-triage-method.md */

export const HARDENING: { check: string; def: string; hard: string; good?: boolean }[] = [
  { check: "Posture checklist score", def: "30 / 100", hard: "85 / 100", good: true },
  { check: "IPMI over the network (publicly known weak default)", def: "on", hard: "left out", good: true },
  { check: "Factory password must be changed at first login", def: "no", hard: "yes", good: true },
  { check: "Tampered, unsigned or wrongly signed firmware packages", def: "taken in", hard: "refused", good: true },
  { check: "Web pages open to a stranger", def: "0 of 1,123 checks", hard: "0 of 1,123 checks" },
  { check: "Two firmware-package readers fuzzed (30 min each)", def: "282 million inputs, no crash", hard: "same parsers" },
];
export const HARDENING_SOURCE = "docs/phases/P06-shield/REPORT.md";

export const LIMITS: string[] = [
  "Reachability was not tested: \"affected\" means the version is in range, not that the flaw can be used against this BMC.",
  "The bill of materials is from the build server's last build; whether it matches the default or the hardened image exactly is not confirmed.",
  "The probe lists were cut at 40 entries, and the two open items need a closer look (a build-time-only library, and an rsyslog check whose error output was lost).",
  "lrzsz (a serial file-transfer tool, 2 serious advisories) is not needed and is removed from images s19 / s19-hardened (built and checked 1 Nov 2026). The triage table describes s17, where it is still present.",
  "Findings go to OpenBMC's own security process after the manager review; no exploit detail is published here.",
];

export const STEPS: { n: string; title: string; body: string }[] = [
  { n: "STEP 1", title: "List what the image contains", body: "A software bill of materials from the last build, matched against the public advisory list with Bootlin's sbom-cve-check." },
  { n: "STEP 2", title: "Probe the booted image", body: "Scripts on the running s17 image check which programs and libraries exist and what links to what." },
  { n: "STEP 3", title: "Write the reason down", body: "Each status goes into an OpenVEX file, for example \"no Python interpreter or library is in the image\"." },
];
export const SOURCE = "evidence/P09/vex (summary.json, triage.csv, sentinel-s17.openvex.json, probe outputs), docs/phases/P06-shield/REPORT.md, ADR 0051";
