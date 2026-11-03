/** routes.tsx — the console's sections, pages and lazily loaded screens.
 *  Plain English: five sections (Overview, Stories, Features, Proof, Value) plus Next and Present; each page's code loads only when needed.
 *  Links: src/shell/Shell.tsx, docs/adr/0054-console-from-canvas.md */
import { lazy, type ComponentType, type LazyExoticComponent } from "react";
import type { Tone } from "../ui/kit";

type Loader = () => Promise<{ default: ComponentType<any> }>;
const L: Record<string, Loader> = {
  overview: () => import("../screens/Overview"),
  stories: () => import("../screens/Library"),
  live: () => import("../screens/LiveBench"),
  journey: () => import("../screens/Journey"),
  journeyPick: () => import("../screens/JourneyPick"),
  "break-it": () => import("../screens/BreakIt"),
  composer: () => import("../screens/Composer"),
  compare: () => import("../screens/Compare"),
  tpm: () => import("../screens/StageA").then((m) => ({ default: m.Tpm })),
  release: () => import("../screens/StageA").then((m) => ({ default: m.Release })),
  blind: () => import("../screens/BlindWindow"),
  peer: () => import("../screens/StageA").then((m) => ({ default: m.Peer })),
  rack: () => import("../screens/Rack"),
  evidence: () => import("../screens/Evidence"),
  soak: () => import("../screens/Soak"),
  security: () => import("../screens/Security"),
  hwkit: () => import("../screens/Hwkit"),
  "what-it-took": () => import("../screens/WhatItTook"),
  impact: () => import("../screens/Impact"),
  data: () => import("../screens/DataContract"),
  next: () => import("../screens/Future"),
  present: () => import("../screens/Present"),
  planned: () => import("../screens/Planned"),
};
const cache: Record<string, LazyExoticComponent<ComponentType<any>>> = {};
export const screen = (k: string) => (cache[k] ??= lazy(L[k]));
/** Loads a page's code ahead of time (nav hover / focus). */
export const preload = (k: string) => { L[k]?.().catch(() => {}); };

export interface Page { key: string; label: string; href: string; group?: { label: string; t: Tone } }
export interface SectionDef { key: string; label: string; href: string; pages: Page[] }

export const SECTIONS: SectionDef[] = [
  { key: "overview", label: "Overview", href: "#/", pages: [] },
  { key: "stories", label: "Stories", href: "#/stories", pages: [
    { key: "stories", label: "Story library", href: "#/stories" },
    { key: "live", label: "Live bench", href: "#/live" },
    { key: "journey", label: "Journey player", href: "#/journey" },
    { key: "break-it", label: "Break it", href: "#/break-it" },
    { key: "composer", label: "Composer", href: "#/composer" },
  ] },
  { key: "features", label: "Features", href: "#/compare", pages: [
    { key: "compare", label: "Forged part", href: "#/compare", group: { label: "TRUST", t: "tru" } },
    { key: "tpm", label: "TPM key", href: "#/tpm", group: { label: "SHIELD", t: "shi" } },
    { key: "release", label: "Hold release", href: "#/release", group: { label: "FACILITY", t: "fac" } },
    { key: "blind", label: "Blind window", href: "#/blind", group: { label: "LIFECYCLE", t: "lif" } },
    { key: "peer", label: "Spare-first update", href: "#/peer", group: { label: "LIFECYCLE", t: "lif" } },
    { key: "rack", label: "Rack and power", href: "#/rack", group: { label: "SCALE", t: "sca" } },
  ] },
  { key: "proof", label: "Proof", href: "#/evidence", pages: [
    { key: "evidence", label: "Evidence ledger", href: "#/evidence" },
    { key: "soak", label: "Soak and footprint", href: "#/soak" },
    { key: "security", label: "Security triage", href: "#/security" },
    { key: "hwkit", label: "Hardware kit", href: "#/hwkit" },
  ] },
  { key: "value", label: "Value", href: "#/what-it-took", pages: [
    { key: "what-it-took", label: "What it took", href: "#/what-it-took" },
    { key: "impact", label: "Impact", href: "#/impact" },
    { key: "data", label: "Data contract", href: "#/data" },
  ] },
  { key: "next", label: "Next", href: "#/next", pages: [] },
];

/** Which section and page a route key belongs to. */
export function locate(pageKey: string): { section: SectionDef | undefined; page: Page | undefined } {
  for (const s of SECTIONS) {
    const p = s.pages.find((x) => x.key === pageKey);
    if (p) return { section: s, page: p };
    if (s.key === pageKey) return { section: s, page: undefined };
  }
  return { section: undefined, page: undefined };
}

export const TITLES: Record<string, string> = {
  overview: "Overview", stories: "Story library", journey: "Journey player", "break-it": "Break it", composer: "Composer",
  compare: "Forged part", tpm: "TPM key", release: "Hold release", blind: "Blind window", peer: "Spare-first update", rack: "Rack and power",
  evidence: "Evidence ledger", soak: "Soak and footprint", security: "Security triage", hwkit: "Hardware kit",
  "what-it-took": "What it took", impact: "Impact", data: "Data contract", next: "Future work", present: "Presenter", planned: "Planned",
};
