/** effort.ts — facts for the "What it took" screen that live in documents, not in machine-readable evidence.
 *  Plain English: phase dates, the reuse split, cloud spend and real mistakes from the phase logs, each with its source file.
 *  Links: src/screens/WhatItTook.tsx, docs/adr/0054-console-from-canvas.md */

export const PHASES: { id: string; name: string; date: string; open?: boolean }[] = [
  { id: "P00", name: "Emulated bench and image", date: "2026-10-20" },
  { id: "P01", name: "Demo spine: blocks, stories, console", date: "2026-10-20" },
  { id: "P02", name: "Signal lanes", date: "2026-10-20" },
  { id: "P03", name: "Error intelligence", date: "2026-10-20" },
  { id: "P04", name: "Trust (attestation)", date: "2026-10-21" },
  { id: "P05", name: "Facility (leak and cooling)", date: "2026-10-21" },
  { id: "P06", name: "Shield (hardening)", date: "2026-10-22" },
  { id: "P07", name: "Lifecycle (safe updates)", date: "no tag" },
  { id: "P07a", name: "Closure and BMC self-update", date: "2026-10-27" },
  { id: "P08", name: "Scale and power", date: "2026-10-28" },
  { id: "P09", name: "Closure, polish, soak, hardware kit", date: "2026-11-02" },
  { id: "P10", name: "Final image and live bench", date: "built, awaiting sign-off", open: true },
];
export const PHASES_SOURCE = "git tags phase-NN-done; docs/STATUS.md";

/** Decisions in docs/reuse-register.md by kind. */
export const REUSE: { label: string; n: number; t: "sig" | "lif" | "fac" | "tru" | "mute" }[] = [
  { label: "reuse", n: 33, t: "lif" }, { label: "integrate", n: 17, t: "sig" }, { label: "modify (patch)", n: 8, t: "fac" },
  { label: "new", n: 26, t: "tru" }, { label: "other (watch, not used)", n: 8, t: "mute" },
];
export const REUSE_SOURCE = "docs/reuse-register.md (92 decisions, counted 2026-11-01)";

export const CLOUD_SPEND = { value: "≈ $10", sub: "build server only, P00 to P10 (P10 ≈ $3.8 is an estimate); runs on a laptop", source: "docs/STATUS.md, docs/COST-LEDGER.md" };

export const FAILS: { phase: string; what: string; cause: string; fix: string; lost: string }[] = [
  { phase: "P03", what: "The Coordinator reacted to nothing", cause: "On this image the raw error-report interface has no data property, only a call that returns a file handle.", fix: "Trigger on the processed report and fetch the raw bytes through the file handle.", lost: "≈ 1 h" },
  { phase: "P06", what: "Every password change failed (HTTP 500)", cause: "Removing the IPMI package left two IPMI modules in the password stack.", fix: "Apply the same three edits upstream makes through its distro feature.", lost: "≈ 40 min" },
  { phase: "P07", what: "The update gate refused every update", cause: "The command-line tool prints replies with brackets around the type; the parser did not expect them.", fix: "Shell helpers are now tested with stub commands and live.", lost: "≈ 25 min" },
  { phase: "P07", what: "The first reset pulse did nothing", cause: "The emulator ignores a data write while the pin is still an input; the kernel writes data, then direction.", fix: "Make the line an output at a low level first, and drive it low again after the pulse.", lost: "≈ 1 h" },
  { phase: "P09", what: "The BMC with a TPM hung for 17 minutes", cause: "QEMU was pointed at the TPM emulator's data socket instead of its control socket.", fix: "Use the control socket; next time check CPU after 2 minutes instead of waiting for a timeout.", lost: "≈ 40 min" },
  { phase: "P09", what: "The spare BMC never came back (twice)", cause: "Kill returned before the old process was gone, so the start command thought it was still running.", fix: "Kill now waits until the process has gone and removes its pid file.", lost: "≈ 25 min" },
];
export const FAILS_SOURCE = "docs/phases/P03…P09/LOG.md";
