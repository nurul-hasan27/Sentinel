/** PowerChart.tsx — the model rack's power during a surge, drawn from the run's own power.json.
 *  Plain English: what the rack draws, what the work wants, the budget, the cap the BMC set, and the time spent over budget (red band). A MODEL, labelled.
 *  Links: docs/adr/0043-surge-capping-policy.md, docs/adr/0054-console-from-canvas.md */
import type { PowerDoc } from "../types";
import { CHART_CSS } from "./ThermalChart";

export default function PowerChart({ doc }: { doc: PowerDoc }) {
  const W = 620, H = 250, L = 52, R = 12, T = 16, B = 28;
  const s = doc.samples;
  if (!s.length) return null;
  const from = s[0][0], to = s[s.length - 1][0], span = Math.max(1, to - from);
  const yMax = Math.ceil(Math.max(doc.budget_w * 1.4, ...s.map((p) => p[2])) / 100) * 100;
  const x = (t: number) => L + ((t - from) / span) * (W - L - R);
  const y = (v: number) => T + (1 - v / yMax) * (H - T - B);
  const path = (k: 1 | 2) => s.map((p, i) => `${i ? "L" : "M"}${x(p[0]).toFixed(1)},${y(p[k]).toFixed(1)}`).join(" ");
  // the cap as separate segments while it is set
  const capSegs: string[] = []; let cur = "";
  s.forEach((p) => { if (p[3] > 0) cur += `${cur ? "L" : "M"}${x(p[0]).toFixed(1)},${y(p[3]).toFixed(1)}`; else if (cur) { capSegs.push(cur); cur = ""; } });
  if (cur) capSegs.push(cur);
  const overTo = doc.first_over_s != null && doc.under_after_s != null ? doc.first_over_s + doc.under_after_s : null;
  const mark = (t: number | null | undefined, label: string, dy = 0) => t == null ? null : (
    <g><line x1={x(t)} x2={x(t)} y1={T} y2={H - B} stroke="var(--ink2)" strokeDasharray="4 3" strokeOpacity=".7" />
      <text x={x(t) > W - 140 ? x(t) - 4 : x(t) + 4} y={T + 10 + dy} fontSize="10" fill="var(--ink2)" textAnchor={x(t) > W - 140 ? "end" : "start"} fontFamily="var(--mono)">{label}</text></g>);
  return (
    <figure data-testid="power-chart" style={{ margin: 0 }}>
      <style>{CHART_CSS}</style>
      <figcaption className="small" style={{ marginBottom: 8 }}>
        <b>Rack power</b> <span className="faint">· peak {doc.peak_w.toFixed(0)} W of a {doc.budget_w.toFixed(0)} W budget · {doc.under_after_s == null ? "never over budget" : `back under budget ${doc.under_after_s.toFixed(1)} s after going over`} · cap {doc.cap_w ? `${doc.cap_w.toFixed(0)} W` : "none at the end"}</span>
      </figcaption>
      <svg viewBox={`0 0 ${W} ${H}`} role="img" aria-label={`Model rack power: peak ${doc.peak_w.toFixed(0)} W against a ${doc.budget_w.toFixed(0)} W budget`} style={{ width: "100%", height: "auto", display: "block" }}>
        {[0, 500, 1000, 1500].filter((v) => v <= yMax).map((v) => (
          <g key={v}><line x1={L} x2={W - R} y1={y(v)} y2={y(v)} stroke="var(--line)" /><text x={L - 6} y={y(v) + 3} fontSize="10" fill="var(--ink3)" textAnchor="end" fontFamily="var(--mono)">{v} W</text></g>))}
        {doc.first_over_s != null && overTo != null && <rect x={x(doc.first_over_s)} y={T} width={Math.max(2, x(overTo) - x(doc.first_over_s))} height={H - T - B} fill="var(--badT)" opacity=".8" className="fade" />}
        <line x1={L} x2={W - R} y1={y(doc.budget_w)} y2={y(doc.budget_w)} stroke="var(--bad)" strokeDasharray="6 3" />
        <text x={W - R - 4} y={y(doc.budget_w) - 4} fontSize="10" fill="var(--badI)" textAnchor="end">budget {doc.budget_w.toFixed(0)} W</text>
        <path d={path(2)} fill="none" stroke="var(--ink3)" strokeWidth="1.2" strokeDasharray="3 3" />
        {capSegs.map((d, i) => <path key={i} d={d} fill="none" stroke="var(--warn)" strokeWidth="2" />)}
        <path d={path(1)} fill="none" stroke="var(--ok)" strokeWidth="2.5" strokeLinejoin="round" pathLength={1} className="sx-draw" />
        {mark(doc.marks.surge_s, "surge starts")}
        {mark(doc.marks.cap_set_s, `cap set${doc.cap_w ? ` · ${doc.cap_w.toFixed(0)} W` : ""}`, 12)}
        <text x={L} y={H - 8} fontSize="10" fill="var(--ink3)">model time, {span.toFixed(0)} s (green: draw · dotted: what the workload wants · orange: cap · red band: over budget)</text>
      </svg>
      <figcaption className="tiny faint" style={{ marginTop: 6 }}>Model of ours, not real hardware. Fixed numbers; a cap pulls the draw down at 500 W/s.</figcaption>
    </figure>
  );
}
