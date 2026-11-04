/** future.ts — the hitless-update research findings, measured dark times and open items for the "Next" screen.
 *  Plain English: what the reading found, what we measured, what is still not done, each line tied to a project document.
 *  Links: src/screens/Future.tsx, docs/research/hitless/, docs/adr/0032-dark-time-and-hitless-findings.md */
import type { Tone } from "../ui/kit";

export type State = "shown" | "partly" | "none" | "no";
export const STATE_LABEL: Record<State, string> = { shown: "shown in Sentinel", partly: "partly", none: "not tested", no: "not feasible here" };

export const FINDINGS: { t: Tone; title: string; items: string[]; foot: string; warn?: string }[] = [
  { t: "mute", title: "Already exists elsewhere", items: [
    "Specs promise a capability and a time, not continuity: a PLDM device may stop answering while it activates and says how long.",
    "Every runtime update in the field pauses something: CPU microcode late load, confidential-computing firmware updates, live migration.",
    "Two banks, drain before maintenance, dual control planes, IBM's redundant-BMC design in OpenBMC."],
    foot: "In practice \"hitless\" means \"bounded and declared\", not zero." },
  { t: "warn", title: "Seems missing (in what we searched)", items: [
    "OpenBMC's update agent never asks for self-contained activation and ignores the device's estimated time.",
    "No public work measures dark time per kind during an activation and gates it with attestation, a health window and rollback.",
    "MCTP and the update spec define no hand-over between lanes or devices."],
    foot: "Absence of evidence, not proof. Sources to be re-checked in R2." },
  { t: "lif", title: "What we could honestly add", items: [
    "An open, repeatable way to measure dark time for each kind, from probes.",
    "An update flow the BMC decides, gates and measures, using standard PLDM bits."],
    foot: "Integration and measurement work, not a new mechanism.", warn: "Not claimed: zero-dark device activation. That needs real hardware." },
];

export const MEASURES: { tag: string; state: State; title: string; a: [string, string, number, Tone]; b: [string, string, number, Tone]; note: string; source: string }[] = [
  { tag: "DEVICE · P07 · E20 / E20b", state: "shown", title: "Staged update: out of service only for the switch",
    a: ["Staged (transfer while working)", "3.0 s", 7, "lif"], b: ["One-step (3 runs)", "9.2 to 42.2 s", 100, "warn"],
    note: "The 26.6 s transfer ran while the device kept working. On a real management link a transfer takes minutes, so the real saving is larger.", source: "docs/phases/P07-lifecycle/VERIFY.md" },
  { tag: "BMC · P07 · E23c", state: "partly", title: "Soft reboot shortens the BMC restart",
    a: ["Soft reboot (user space only)", "66.8 s", 65, "lif"], b: ["Full reboot", "103.0 s", 100, "warn"],
    note: "Web interface dark time, medians. Soft reboot keeps the kernel, so it cannot apply a kernel or bootloader update.", source: "docs/phases/P07-lifecycle/VERIFY.md, ADR 0032" },
  { tag: "BMC · P07a · E37 / E38", state: "shown", title: "Prepared restart keeps the host safe",
    a: ["Prepared: model rack peak", "55.84 °C", 41, "lif"], b: ["Classic: model rack peak", "135.25 °C", 100, "bad"],
    note: "BMC away 154.7 s vs 191.0 s; host work kept vs lost; the leak in the gap was answered after the restart. Model rack of ours.", source: "evidence/P07a/final (E37, E38 run bundles)" },
  { tag: "BMC PAIR · P09 · E39b", state: "shown", title: "Spare-first update: a partner covers the gap",
    a: ["Takeover by the updated partner", "17.8 s", 89, "lif"], b: ["Limit", "20 s", 100, "mute"],
    note: "The spare is updated first (back in 98.8 s), then takes over and keeps the leak hold. Thin margin; \"no event lost\" not asserted.", source: "evidence/P09/final (E39b run bundle)" },
  { tag: "DEVICE · P07h · E20c / E20d / E20e", state: "partly", title: "The BMC now checks the device came back",
    a: ["Open pldm series: confirmed back at", "6.3 s", 100, "lif"], b: ["Stock pldmd: no check", "never asks", 0, "warn"],
    note: "Device silent 3.0 s either way (5/5 and 3/3 runs). With the series, a device silent 40 s is reported failed (3/3, needs our watcher rule) and an 8 s cable cut is ridden out (+8.7 s, 3/3). Series is unmerged upstream and needs a newer pldm. Emulated device.", source: "docs/research/hitless/06-results.md, evidence/P07h-A12" },
];

export const WHY_NOT: string[] = [
  "The blind window is shutdown, flash write and boot together; the flash write runs under a hardware watchdog.",
  "OpenBMC's fan controller has a failsafe setting on shutdown, but it is off by default and stops covering once the process is gone.",
  "What fans do while the BMC resets is board-specific: some boards run them full, one public board's fans stop.",
  "No live kernel patching on this 32-bit ARM BMC; kexec is blocked on the two-core AST2600; soft reboot exists but restarts all services.",
];
export const THIN: string[] = [
  "The two source logs were written by research helpers; not every source is re-checked yet (planned in R2).",
  "The PLDM update spec's state machine was not read in full.",
  "QEMU does not model fan PWM or tach, so fan behaviour comes from a model rack of ours.",
  "A2 (device hand-over), A4 (spare device) and A7 (daemon replace) were never run; A3 was a cable cut, not a move to another lane.",
];

export const IDEAS: [string, string, string, State, string][] = [
  ["A1", "Staged update with fast rollback (the baseline)", "Standard practice. The control case, not hitless.", "shown", "P07: staged 3.0 s vs one-step 9.2 to 42.2 s; R3 control 5/5: one-step median 22.9 s"],
  ["A2", "Two banks, hand-over on a message boundary, instant undo", "Precedent as a core-only reset; no PLDM concept for it. The emulator can only show the orchestration.", "none", ""],
  ["A3", "Move management traffic to a second lane during activation", "MCTP has no lane-failover protocol; helps only if the device keeps answering.", "partly", "R3: cable cut 8 s at activation, update passed 3/3 (retry); not a move to another lane"],
  ["A4", "Hot-standby device pair: drain, update, take over", "Known pattern where spare capacity exists; GPUs are the known exception to migration.", "none", ""],
  ["A5", "Shorten the BMC blind window: safe fans, host watchdog, catch-up", "Nothing upstream catches up missed events; fan behaviour depends on the board.", "shown", "E37 vs E38: 135 °C vs 56 °C (model rack)"],
  ["A6", "A peer BMC covers the blind window", "IBM redundant-BMC work is active upstream: reuse, do not duplicate.", "shown", "E25 failover, E39b spare-first update"],
  ["A7", "Replace one daemon while the others run", "Building blocks exist in systemd; no OpenBMC daemon uses them.", "none", ""],
  ["A8", "A/B user space with an atomic switch", "All services restart, D-Bus included, so still dark.", "none", ""],
  ["A9", "Fast BMC restart: kexec or soft reboot", "kexec blocked on the 2-CPU AST2600; soft reboot exists.", "partly", "soft reboot 66.8 s vs full 103.0 s (P07, emulated)"],
  ["A10", "Kernel live patching", "Not offered on 32-bit ARM.", "no", "ADR 0032"],
  ["A11", "Checkpoint and restore a daemon (CRIU)", "Builds for this CPU but the kernel option and recipe are missing; low value per cost.", "none", ""],
  ["A12", "Device applies firmware itself (self-contained activation)", "Not hitless by spec; at best bounded by the declared time. Open upstream series 96364-96367 tested.", "partly", "R3: silent 3.0 s, BMC confirms return at 6.3 s; failure caught 3/3; series unmerged"],
  ["A13", "Precedents: microcode, confidential-computing firmware, NIC live activation", "Every precedent has a pause or a precondition.", "none", ""],
];

export const STAGES: { id: string; title: string; body: string; state: string; k: "ok" | "warn" | "emu"; cost: string }[] = [
  { id: "R0", title: "Frame and question tree", body: "Four kinds of dark time, success rules, 13 ideas.", state: "done", k: "ok", cost: "adopted 22 Oct 2026" },
  { id: "R1", title: "Reading: prior art and novelty", body: "BMC and device source logs, prior art, novelty note.", state: "done", k: "ok", cost: "done; no cloud cost" },
  { id: "R2", title: "Rank and choose", body: "Re-checked the deciding sources, ranked the ideas, ADR 0055.", state: "done", k: "ok", cost: "done 2 Nov 2026; no cloud cost" },
  { id: "R3", title: "Experiments", body: "Control, test of the open pldm series, failure case, cable cut; same probes for each.", state: "done", k: "ok", cost: "2 to 3 Nov 2026; about 2.2 VM hours" },
  { id: "R4", title: "Verdicts, design, manager brief", body: "07-verdicts, 08-design, 09-brief. No new block was needed.", state: "done", k: "ok", cost: "3 Nov 2026; no cloud cost" },
];

export const OPEN: { t: Tone; plane: string; title: string; now: string; next: string; state: string; k: "ok" | "warn" | "bad" | "emu"; href: string; link: string }[] = [
  { t: "blue", plane: "ALL PLANES", title: "Real hardware", now: "Everything ran in QEMU with emulated devices. The hardware kit is built and dry-run on the emulator only; no hardware result.", next: "Run the kit on a real AST2600 board with an operator, board and serial named.", state: "built · dry run only", k: "warn", href: "#/hwkit", link: "See the hardware kit" },
  { t: "shi", plane: "PROOF", title: "Memory growth in the soak", now: "The 22-hour soak passed 120 of 120 cycles but the growth check failed. Several services grow across restarts (Coordinator: whole ledger in memory; spdmd and the logging service: cause not found); journald and rsyslog grew inside the idle boot. Accepted as a finding.", next: "The Coordinator ledger fix (memory bound) is in the final p10 image: unit tests and a Linux memory test pass. A new 22-hour soak on p10 has not been run, and the other services are not covered.", state: "fix built, soak not repeated", k: "bad", href: "#/soak", link: "See the soak" },
  { t: "sig", plane: "SIGNAL", title: "I²C lane stall", now: "A half-finished I²C lane bring-up stalls now and then. Cause not found in three attempts; the bench works around it.", next: "A fourth attempt is on hold until Nurul says so.", state: "cause unknown", k: "bad", href: "#/stories", link: "See the lane stories (stall noted there)" },
  { t: "shi", plane: "SHIELD", title: "CVE reachability", now: "41 of 71 serious advisories are affected by version only. Whether any can be reached on this BMC is not tested.", next: "Test reachability for the affected packages, starting with busybox, curl, openssl and glibc.", state: "not tested", k: "bad", href: "#/security", link: "See the triage" },
  { t: "shi", plane: "SHIELD", title: "Remove lrzsz from the image", now: "Done 1 Nov 2026: images s19 and s19-hardened leave it out (0 lrzsz lines in the manifests, none of its commands on the booted BMC); four stories pass on them.", next: "The saved evidence set stays on s17; s19 differs only by this package.", state: "done · checked", k: "ok", href: "#/security", link: "See the triage" },
  { t: "sca", plane: "SCALE", title: "Hardened image for two stories", now: "E24b (rack BMC restart) and E39b (spare-first update) ran on the default image only.", next: "Run both on the hardened image.", state: "not run", k: "emu", href: "#/peer", link: "See spare-first update" },
  { t: "sig", plane: "SIGNAL", title: "AMD APML lane", now: "Error reports reach the BMC over serial, I²C and USB (emulated). The AMD APML side lane from the plan was never built.", next: "Build it from AMD public library code, or drop it with a reason.", state: "planned", k: "emu", href: "#/journey", link: "See an error report travel" },
  { t: "tru", plane: "COMMUNITY", title: "Upstream and security report", now: "Fixes and QEMU devices live as local patches. Several fixes and findings wait to be reported privately.", next: "After the manager demo: report through the OpenBMC security process, then offer patches upstream.", state: "waiting", k: "emu", href: "#/evidence", link: "See the evidence" },
];

export const STEPS: { n: string; title: string; body: string; who: string; t: Tone }[] = [
  { n: "1", title: "Show the manager", body: "This console and the replay link, honest limits included.", who: "Nurul", t: "lif" },
  { n: "2", title: "Cloud bench and video", body: "Switch on the cloud live bench, record the demo video and send it for review.", who: "Nurul", t: "lif" },
  { n: "3", title: "Report and upstream", body: "OpenBMC security process first, then patches and QEMU devices.", who: "Nurul", t: "blue" },
  { n: "4", title: "Hitless follow-ups", body: "Share the brief; optional note on the open upstream changes (after the clean-room check); try on a real device; run A2 if wanted.", who: "Nurul decides", t: "blue" },
  { n: "5", title: "Real hardware", body: "Run the hardware kit on a real board; reachability tests for the affected CVEs.", who: "needs a board", t: "tru" },
];

export const SOURCE = "docs/research/hitless (00-frame, 02-prior-art, 03-novelty), ADR 0032, docs/phases/P07-lifecycle/VERIFY.md, docs/phases/P07a-closure-and-bmc-update/RESEARCH-NOTES.md, docs/phases/P09-closure-polish-soak (REPORT-A/B/C, DEVIATIONS, LOG), docs/upstream-status.md, docs/STATUS.md — as of 1 Nov 2026";
