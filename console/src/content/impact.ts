/** impact.ts — the business-case model and presets for the Impact screen (assumptions, not measurements).
 *  Plain English: three preset scenarios and the arithmetic that turns them into a 3-year net value; every input is labelled.
 *  Links: src/screens/Impact.tsx, design canvas board Impact (model from the owner's design canvas; presets documented in docs/reports/IMPACT-MODEL.md) */

export type Kind = "Assumption" | "Measure" | "Derived" | "Cited" | "Estimate";
export interface Params { nodes: number; failRate: number; blind: number; hrsSaved: number; nodesIdled: number; nodeHour: number; updates: number; minSaved: number; opsHrs: number; rate: number; breachRed: number; breachCost: number; leakEvents: number; leakCost: number; leakGain: number; pm: number; pmCost: number; lab: number; maint: number; disc: number }

export const PRESETS: Record<"conservative" | "realistic" | "optimistic", Params> = {
  conservative: { nodes: 2000, failRate: 1.0, blind: 10, hrsSaved: 0.25, nodesIdled: 1, nodeHour: 8.56, updates: 2, minSaved: 5, opsHrs: 200, rate: 90, breachRed: 0.1, breachCost: 4.44, leakEvents: 0.05, leakCost: 250, leakGain: 20, pm: 120, pmCost: 15, lab: 150, maint: 20, disc: 10 },
  realistic: { nodes: 10000, failRate: 2.37, blind: 25, hrsSaved: 0.5, nodesIdled: 8, nodeHour: 15, updates: 4, minSaved: 15, opsHrs: 600, rate: 90, breachRed: 0.5, breachCost: 4.44, leakEvents: 0.2, leakCost: 250, leakGain: 40, pm: 84, pmCost: 15, lab: 100, maint: 20, disc: 10 },
  optimistic: { nodes: 25000, failRate: 2.37, blind: 40, hrsSaved: 0.75, nodesIdled: 16, nodeHour: 20, updates: 6, minSaved: 30, opsHrs: 1000, rate: 90, breachRed: 1.0, breachCost: 4.44, leakEvents: 0.5, leakCost: 250, leakGain: 60, pm: 60, pmCost: 15, lab: 60, maint: 20, disc: 10 },
};
export const RAMP = [0.3, 0.7, 1.0];

export const SLIDERS: { k: keyof Params; label: string; kind: Kind; min: number; max: number; step: number; fmt: (v: number) => string; hint: string }[] = [
  { k: "nodes", label: "GPU nodes running it", kind: "Assumption", min: 500, max: 50000, step: 500, fmt: (v) => v.toLocaleString("en-US"), hint: "fleet size" },
  { k: "failRate", label: "Failures per node per year", kind: "Derived", min: 0.5, max: 5, step: 0.01, fmt: (v) => v.toFixed(2), hint: "Meta cluster: 2.37" },
  { k: "blind", label: "Share where in-band tools are blind", kind: "Measure", min: 5, max: 60, step: 1, fmt: (v) => v + "%", hint: "pilot must measure" },
  { k: "hrsSaved", label: "Hours saved per such incident", kind: "Measure", min: 0.1, max: 2, step: 0.05, fmt: (v) => v.toFixed(2) + " h", hint: "pilot must measure" },
  { k: "nodesIdled", label: "Nodes idled per incident", kind: "Assumption", min: 1, max: 32, step: 1, fmt: String, hint: "synchronous jobs" },
  { k: "updates", label: "Firmware updates per node per year", kind: "Assumption", min: 1, max: 12, step: 1, fmt: String, hint: "" },
  { k: "minSaved", label: "Downtime minutes saved per update", kind: "Assumption", min: 0, max: 60, step: 1, fmt: (v) => v + " min", hint: "" },
];
export const OTHER: { k: keyof Params; label: string; kind: Kind; fmt: (v: number) => string }[] = [
  { k: "nodeHour", label: "Cost of an idle node-hour (conservative preset = derived $8.56; others assumed)", kind: "Assumption", fmt: (v) => "$" + v }, { k: "opsHrs", label: "Staff hours saved per 1,000 nodes / yr", kind: "Assumption", fmt: String },
  { k: "rate", label: "Loaded staff cost per hour", kind: "Assumption", fmt: (v) => "$" + v }, { k: "breachRed", label: "Breach probability cut per 1,000 nodes", kind: "Assumption", fmt: (v) => v + " pts" },
  { k: "breachCost", label: "Breach cost", kind: "Cited", fmt: (v) => "$" + v + "M" }, { k: "leakEvents", label: "Damaging leaks per 1,000 nodes / yr", kind: "Assumption", fmt: String },
  { k: "leakCost", label: "Cost per leak event", kind: "Assumption", fmt: (v) => "$" + v + "k" }, { k: "leakGain", label: "Damage avoided by graded response", kind: "Assumption", fmt: (v) => v + "%" },
  { k: "pm", label: "Engineering person-months", kind: "Estimate", fmt: String }, { k: "pmCost", label: "Loaded cost per person-month", kind: "Assumption", fmt: (v) => "$" + v + "k" },
  { k: "lab", label: "Lab hardware and validation", kind: "Assumption", fmt: (v) => "$" + v + "k" }, { k: "maint", label: "Maintenance per year, % of dev", kind: "Assumption", fmt: (v) => v + "%" },
  { k: "disc", label: "Discount rate", kind: "Assumption", fmt: (v) => v + "%" },
];
export const KIND_CHIP: Record<Kind, "warn" | "bad" | "blue" | "ok" | "emu"> = { Assumption: "warn", Measure: "bad", Derived: "blue", Cited: "ok", Estimate: "emu" };

export function model(p: Params) {
  const k = p.nodes / 1000;
  const b1 = p.nodes * p.failRate * (p.blind / 100) * p.hrsSaved * p.nodesIdled * p.nodeHour;
  const b2 = p.nodes * p.updates * (p.minSaved / 60) * p.nodeHour;
  const b3 = k * p.opsHrs * p.rate;
  const b4 = k * (p.breachRed / 100) * p.breachCost * 1e6;
  const b5 = k * p.leakEvents * p.leakCost * 1e3 * (p.leakGain / 100);
  const annual = b1 + b2 + b3 + b4 + b5;
  const dev = p.pm * p.pmCost * 1e3 + p.lab * 1e3;
  const maint = p.pm * p.pmCost * 1e3 * (p.maint / 100);
  let benefits = 0, costs = dev, npv = -dev, cum = -dev, payback: number | null = null;
  const series = [-dev];
  for (let y = 0; y < 3; y++) {
    const by = annual * RAMP[y];
    benefits += by; costs += maint;
    npv += (by - maint) / Math.pow(1 + p.disc / 100, y + 1);
    for (let m = 1; m <= 12; m++) { cum += (by - maint) / 12; series.push(cum); if (payback === null && cum >= 0) payback = y * 12 + m; }
  }
  return { b1, b2, b3, b4, b5, annual, dev, maint, benefits, costs, net: benefits - costs, roi: (benefits - costs) / costs, npv, payback, series };
}
export function money(v: number) { const a = Math.abs(v), s = v < 0 ? "−" : ""; if (a >= 1e6) return s + "$" + (a / 1e6).toFixed(a >= 1e8 ? 0 : 2) + "M"; if (a >= 1e3) return s + "$" + Math.round(a / 1e3) + "k"; return s + "$" + Math.round(a); }

export const SOURCES: { v: string; t: string; href: string }[] = [
  { v: "6.50 / 1,000 node-days", t: "Failure rate, Meta research cluster (arXiv 2410.21680). Derived: 2.37 per node per year.", href: "https://arxiv.org/html/2410.21680v2" },
  { v: "$250k–$400k", t: "Complete 8×H100 server (TRG Datacenters). Derived: $8.56 capital per node-hour over 4 years.", href: "https://www.trgdatacenters.com/resource/nvidia-h100-price" },
  { v: "$4.44M", t: "Global average cost of a data breach, 2025 (IBM, via CyberScoop).", href: "https://cyberscoop.com/ibm-cost-data-breach-2025/" },
  { v: "80%", t: "Operators who think better management would have prevented their last outage (survey).", href: "https://www.datacenterknowledge.com/outages/data-center-outages-decline-for-fourth-straight-year-but-issues-persist" },
];
