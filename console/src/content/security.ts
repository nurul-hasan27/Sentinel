/** security.ts — the default-versus-hardened table and the triage limits for the Security screen.
 *  Plain English: results of the Shield phase (P06) and the limits of the CVE triage, each tied to its report.
 *  Links: src/screens/Security.tsx, docs/phases/P06-shield/REPORT.md, docs/adr/0051-vex-triage-method.md */

export const HARDENING: { check: string; def: string; hard: string; good?: boolean }[] = [
  { check: "Security checklist score (our own 10-question checklist, out of 100)", def: "30 / 100", hard: "85 / 100", good: true },
  { check: "IPMI over the network (an old protocol with weak, publicly known defaults)", def: "on", hard: "switched off", good: true },
  { check: "Must the factory password be changed at first login?", def: "no", hard: "yes", good: true },
  { check: "Firmware packages that are tampered with, unsigned or wrongly signed", def: "accepted", hard: "refused", good: true },
  { check: "Web pages that answer a stranger without a login (1,123 pages checked)", def: "0 found", hard: "0 found" },
  { check: "Two firmware-package readers fed random bad input for 30 minutes each", def: "282 million inputs, no crash", hard: "same readers, same result" },
];
export const HARDENING_SOURCE = "docs/phases/P06-shield/REPORT.md";

export const LIMITS: string[] = [
  "We did not test whether any of these flaws can really be used against this BMC. \"Affected\" only means the part's version is in the range the report names.",
  "The parts list comes from the build server's last build. We did not confirm that it matches the default or the hardened image exactly.",
  "The checks of the booted image listed only the first 40 items each time. Two items still need a closer look (a library used only while building, and one logging check whose error output was lost).",
  "A serial file-transfer tool (lrzsz) had 2 serious flaws. It is not needed, so it was removed from the final p10 images and those 2 no longer apply there. The table below was made on an earlier image that still had it.",
  "Findings go to OpenBMC's own security process after the manager review. No exploit details are published here.",
];

export const STEPS: { n: string; title: string; body: string }[] = [
  { n: "STEP 1", title: "List every part of the software", body: "A parts list (a software bill of materials) from the build, matched against the public list of reported flaws with Bootlin's sbom-cve-check." },
  { n: "STEP 2", title: "Look inside the running image", body: "Scripts on the booted emulated BMC check which programs and libraries are really there and what uses them." },
  { n: "STEP 3", title: "Write the reason down", body: "Each status gets a written reason in a standard file format (OpenVEX), for example: \"this part is not in the image at all\"." },
];
export const SOURCE = "evidence/P09/vex (summary.json, triage.csv, sentinel-s17.openvex.json, probe outputs), docs/phases/P06-shield/REPORT.md, ADR 0051";
