/** overview.ts — words and report figures for the Overview, Story library and Presenter screens.
 *  Plain English: everything here is either a label or a number copied from a named report file; live counts come from the API instead.
 *  Links: docs/adr/0054-console-from-canvas.md, docs/STATUS.md, docs/phases/P09-closure-polish-soak/REPORT-B.md */
import type { Tone } from "../ui/kit";
import type { BlockInfo, StoryInfo } from "../types";

export type PlaneId = "signal" | "trust" | "shield" | "lifecycle" | "facility" | "scale";
export type GroupId = "flagship" | PlaneId | "bench";

export const PLANES: { id: PlaneId; name: string; short: string; job: string; desc: string; t: Tone; on: string; onDark: string }[] = [
  { id: "signal", name: "Signal", short: "Signal", job: "Hears hardware errors", desc: "Accelerator error reports reach the BMC over two or three cables, and keep flowing when one is cut.", t: "sig", on: "#fff", onDark: "#06172b" },
  { id: "trust", name: "Trust", short: "Trust", job: "Proves parts are genuine", desc: "Every part proves its identity and its firmware fingerprints before it is trusted.", t: "tru", on: "#fff", onDark: "#160d3a" },
  { id: "shield", name: "Shield", short: "Shield", job: "Keeps known doors locked", desc: "A hardened image, signed updates, a tamper-evident ledger and a key kept in a TPM.", t: "shi", on: "#fff", onDark: "#2a0700" },
  { id: "lifecycle", name: "Lifecycle", short: "Life", job: "Updates and heals firmware", desc: "Firmware updates are staged, gated, proven and rolled back when needed, even across a BMC reboot.", t: "lif", on: "#05301d", onDark: "#05301d" },
  { id: "facility", name: "Facility", short: "Facility", job: "Watches cooling, leaks, power", desc: "A leak closes the valve and opens a safety hold that only two people can release.", t: "fac", on: "#2b1b00", onDark: "#2b1b00" },
  { id: "scale", name: "Scale", short: "Scale", job: "Runs the rack, keeps a backup", desc: "Several BMCs seen as one rack, power capped under budget, and a partner BMC ready to take over.", t: "sca", on: "#fff", onDark: "#24150d" },
];

export const GROUPS: { id: GroupId; name: string; job: string; t: Tone | "navy" }[] = [
  { id: "flagship", name: "Flagships", job: "Several planes in one run", t: "navy" },
  ...PLANES.map((p) => ({ id: p.id as GroupId, name: p.name, job: p.job, t: p.t })),
  { id: "bench", name: "Bench basics", job: "Start, restart, say hello", t: "mute" },
];

const FLAGSHIPS = new Set(["bad-night-in-the-rack", "flagship-rack-day", "flagship-update-under-fire", "forged-part-refused"]);
export const FLAGSHIP_NAMES: Record<string, string> = { "bad-night-in-the-rack": "BAD NIGHT", "flagship-rack-day": "RACK DAY", "flagship-update-under-fire": "UPDATE UNDER FIRE", "forged-part-refused": "FORGED PART" };

/** Which group a story belongs to, from its scenario number (the test matrix in docs/PROJECT_BRIEF.md). */
export function storyGroup(story: string): GroupId {
  if (FLAGSHIPS.has(story)) return "flagship";
  if (story === "hello-bmc" || story === "reboot-check") return "bench";
  if (story.startsWith("soak-")) return "lifecycle";
  if (/^(hbm-|lane-|path-switch|three-lane)/.test(story)) return "signal";
  const m = /^e(\d+)/.exec(story);
  if (!m) return "bench";
  const n = Number(m[1]);
  if (n <= 5 || n === 41) return "signal";
  if (n <= 11) return "trust";
  if (n <= 14 || n === 32) return "facility";
  if ((n >= 15 && n <= 19) || n === 27 || n === 33 || n === 42) return "shield";
  if ((n >= 24 && n <= 26) || n === 40) return "scale";
  return "lifecycle";
}
/** Short label such as "E05b" from a story name; empty for named stories. */
export function storyLabel(story: string): string {
  const m = /^e(\d+)([a-z]?)/.exec(story);
  return m ? `E${m[1]}${m[2]}` : "";
}
/** Family key: all variants of one scenario number (E05, E05b, …) share a card. */
export function storyFamily(story: string): string {
  const m = /^e(\d+)/.exec(story);
  return m ? `E${m[1]}` : story;
}
/** A story is a prototype when any block it uses is a prototype (block manifests), otherwise built. */
export function storyStatus(s: StoryInfo, blocks: Map<string, BlockInfo>): "built" | "prototype" {
  return (s.uses ?? []).some((u) => blocks.get(u)?.status === "prototype") ? "prototype" : "built";
}
/** Title without its leading scenario id ("E12 · Water…" → "Water…"). */
export const cleanTitle = (t: string) => (t ?? "").replace(/^E\d+[a-z]?\s*·\s*/i, "");

export const PHASES: { id: string; name: string; state: "closed" | "closed · prototype" | "reading done" | "open" | "built · awaiting sign-off" }[] = [
  { id: "P00", name: "Bench", state: "closed" }, { id: "P01", name: "Demo spine", state: "closed" }, { id: "P02", name: "Signal lanes", state: "closed" },
  { id: "P03", name: "Error intelligence", state: "closed" }, { id: "P04", name: "Trust", state: "closed" }, { id: "P05", name: "Facility", state: "closed" },
  { id: "P06", name: "Shield", state: "closed" }, { id: "P07", name: "Lifecycle", state: "closed · prototype" }, { id: "P07a", name: "Closure and BMC update", state: "closed · prototype" },
  { id: "P07h", name: "Hitless update research", state: "closed · prototype" }, { id: "P08", name: "Scale and power", state: "closed · prototype" }, { id: "P09", name: "Closure, polish, soak", state: "closed · prototype" }, { id: "P10", name: "Final image and live bench", state: "built · awaiting sign-off" },
];
export const PHASES_SOURCE = "docs/STATUS.md";

/** Stage B proof figures that live only in the report (not in a machine-readable file). */
export { P10 } from "./p10.generated";
export const STAGE_B = { flagshipRuns: "9/9", regression: { earlier: 81, stageA: 39 }, source: "docs/phases/P09-closure-polish-soak/REPORT-B.md" };

export const LIMITS: { t: string; d: string; href: string }[] = [
  { t: "No real hardware", d: "Every run is on an emulated BMC (QEMU). The hardware kit is ready, but has only had a dry run against the emulator.", href: "#/hwkit" },
  { t: "Soak memory growth failed", d: "Several services grow across restarts (Coordinator: whole ledger in memory; spdmd and the logging service: cause not found), and journald and rsyslog grew inside the idle boot. Accepted as a finding; the Coordinator fix is not approved yet and would not cover the others.", href: "#/soak" },
  { t: "CVE reachability not tested", d: "Advisories marked affected are affected by version only. Whether they can be reached on this image has not been tested.", href: "#/security" },
  { t: "I²C stall cause not found", d: "Three attempts did not find why the I²C lane stalls inside mctpd. A bench fix works around it; a fourth attempt is on hold.", href: "#/next" },
  { t: "Some stories not on the hardened image", d: "The hardened p10 image ran 13 stories. The three flagships (bad night, rack day, update under fire) ran on the default image only: two log in as root over SSH, which the hardened image refuses by design.", href: "#/next" },
  { t: "50 stories carried from an older image", d: "50 of 100 stories were not rerun on the final p10 images; their evidence is from the older s17 image and is labelled so. The replay shows the p10 run wherever one exists.", href: "#/stories" },
  { t: "No new soak on p10", d: "The memory fix has unit tests and a Linux memory test, but the 22-hour soak was not repeated on the final image.", href: "#/soak" },
  { t: "Live runs on the cloud VM: 15 of 100", d: "Only 15 stories run live on the cloud VM; the rest need emulator tools the VM does not have and are replay only.", href: "#/live" },
];

export const WAY_IN: { eyebrow: string; title: string; body: string; href: string; t: Tone | "navy"; links: [string, string][] }[] = [
  { eyebrow: "STORIES", title: "Watch it happen", body: "Every story, the hop-by-hop player, broken runs and the composer.", href: "#/stories", t: "blue", links: [["Story library", "#/stories"], ["Journey player", "#/journey"], ["Break it", "#/break-it"], ["Composer", "#/composer"]] },
  { eyebrow: "FEATURES", title: "One page per job", body: "Forged part, TPM key, hold release, blind window, spare-first update, rack and power.", href: "#/compare", t: "tru", links: [["Forged part", "#/compare"], ["Blind window", "#/blind"], ["Rack and power", "#/rack"]] },
  { eyebrow: "PROOF", title: "Check the claims", body: "The tamper-evident ledger, the 22-hour soak, the CVE triage and the hardware kit.", href: "#/evidence", t: "lif", links: [["Evidence ledger", "#/evidence"], ["Soak and footprint", "#/soak"], ["Security triage", "#/security"], ["Hardware kit", "#/hwkit"]] },
  { eyebrow: "VALUE", title: "What it took and is worth", body: "Counted effort, an impact calculator with your numbers, and the data format.", href: "#/what-it-took", t: "fac", links: [["What it took", "#/what-it-took"], ["Impact", "#/impact"], ["Data contract", "#/data"]] },
  { eyebrow: "NEXT", title: "What comes after", body: "The hitless-update research, the open items and the order to do them in.", href: "#/next", t: "shi", links: [["Future work", "#/next"]] },
  { eyebrow: "PRESENT", title: "Tell it in ten minutes", body: "Full-screen slides with real numbers, keyboard driven, for a room.", href: "#/present", t: "navy", links: [["Start presenter mode", "#/present"]] },
];

/** "Where it started" strip: the base project (P02, P03). */
export const ORIGIN = {
  facts: [
    { text: "cable cut: switch in about 2 s, 0 reports lost", k: "ok" },
    { text: "13,638 captured packets cross-checked with tshark, 0 disagreements", k: "ok" },
    { text: "the GPU is an emulator we wrote, not a real AMD card", k: "emu" },
    { text: "AMD APML side lane: planned, not built", k: "planned" },
  ] as { text: string; k: "ok" | "emu" | "planned" }[],
  source: "docs/phases/P02-signal-lanes/REPORT.md, docs/phases/P03-error-intelligence/REPORT.md",
};

/** Report figures used by the presenter deck where no saved run in this console carries them. */
export const DECK_FIGURES = {
  e03: { median: "2.09 s", lost: "0 of 11", source: "evidence/P02/final/e03-switch-time/switch-time-stats.txt (docs/phases/P02-signal-lanes/VERIFY.md)" },
  e25: { takeover: "18.1 s", newLeak: "0.51 s", source: "evidence/P08/final/e25-bmc-failover-run1 (trace)" },
};
