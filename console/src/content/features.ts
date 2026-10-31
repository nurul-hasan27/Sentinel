/** features.ts — facts for the Features screens that exist only in phase reports (run counts across repeats, hardened-image results).
 *  Plain English: numbers that no single saved run holds, each with the report it was copied from; everything else is read from the runs.
 *  Links: docs/phases/P09-closure-polish-soak/REPORT-A.md, docs/phases/P07a-closure-and-bmc-update/REPORT.md, docs/adr/0054-console-from-canvas.md */

export const SRC_P09A = "docs/phases/P09-closure-polish-soak/REPORT-A.md (results table)";
export const SRC_P07A = "docs/phases/P07a-closure-and-bmc-update/REPORT.md (fixed H1 numbers on s10)";

/** Repeats per story on the default and hardened s17 images (P09 Stage A results table). */
export const REPEATS = {
  e31e: { def: "3 of 3", hard: "1 of 1" },
  e42: { def: "3 of 3", hard: "1 of 1", note: "TPM cleared and TPM removed, 3 of 3 each" },
  e32b: { def: "3 of 3", hard: "1 of 1" },
  e40b: { def: "3 of 3", hard: "1 of 1" },
  e24b: { def: "3 of 3", hard: "not run", window: "89–97 s", limit: "120 s" },
  e39b: { def: "3 of 3", hard: "not run" },
  source: SRC_P09A,
};

/** Blind window across repeats (P07a report). */
export const BLIND = {
  e38: { runs: "3 of 3", peak: "55.8 to 59.1 °C", alarm: "30.6 to 31.1 s", leak: "3 to 4 s after the Coordinator is ready", lost: 0 },
  e39: { runs: "3 of 3", back: "362 to 371 s", what: "Damaged BMC image, prepared rack: safe for the whole wait" },
  retry: "In E38 the power-off request failed on the first try in every run (the state manager is not on the bus yet) and the ledgered retry delivered it on try 3.",
  source: SRC_P07A,
};

/** E40b: what the saved runs in evidence/P09/final say (not in the demo's replay set). */
export const E40B = { redfish: "950 W", metrics: "950 W", diff: "0.0 W", allowed: "47.5 W", families: 21, numbers: 31,
  source: "evidence/P09/final/e40b-metrics-vs-redfish-run1 (trace) and " + SRC_P09A };
