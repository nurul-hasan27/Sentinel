import type { PowerDoc } from "../types";

/** The model rack's power draw, what the workload wants, the budget line and the cap the BMC set. A MODEL: labelled in the chart. */
export default function PowerChart({ doc }: { doc: PowerDoc }) {
  const W = 560, H = 230, L = 44, R = 10, T = 14, B = 26;
  const s = doc.samples;
  if (!s.length) return null;
  const from = s[0][0], span = Math.max(1, s[s.length - 1][0] - from);
  const yMax = Math.ceil(Math.max(doc.budget_w * 1.4, ...s.map((p) => p[2])) / 100) * 100, yMin = 0;
  const x = (t: number) => L + ((t - from) / span) * (W - L - R);
  const y = (v: number) => T + (1 - (v - yMin) / (yMax - yMin)) * (H - T - B);
  const path = (k: 1 | 2) => s.map((p, i) => `${i ? "L" : "M"}${x(p[0]).toFixed(1)},${y(p[k]).toFixed(1)}`).join(" ");
  const capPts = s.filter((p) => p[3] > 0);
  const capPath = capPts.map((p, i) => `${i ? "L" : "M"}${x(p[0]).toFixed(1)},${y(p[3]).toFixed(1)}`).join(" ");
  const mark = (t: number | null | undefined, label: string) => t == null ? null : (
    <g><line x1={x(t)} x2={x(t)} y1={T} y2={H - B} stroke="var(--ink)" strokeDasharray="4 3" /><text x={x(t) > W - 130 ? x(t) - 3 : x(t) + 3} y={T + 10} fontSize="10" fill="var(--ink)" textAnchor={x(t) > W - 130 ? "end" : "start"}>{label}</text></g>);
  return (
    <figure data-testid="power-chart" style={{ margin: "6px 0" }}>
      <figcaption><b>Rack power</b> <span style={{ color: "var(--ink3)" }}>· peak {doc.peak_w.toFixed(0)} W of a {doc.budget_w.toFixed(0)} W budget · {doc.under_after_s == null ? "never over budget" : `back under budget ${doc.under_after_s.toFixed(1)} s after going over`} · cap {doc.cap_w ? `${doc.cap_w.toFixed(0)} W` : "none at the end"}</span></figcaption>
      <svg viewBox={`0 0 ${W} ${H}`} role="img" aria-label="Model rack power draw, demand, budget and cap" style={{ width: "100%", maxWidth: W }}>
        <rect x={L} y={T} width={W - L - R} height={H - T - B} fill="none" stroke="var(--ink3)" strokeOpacity="0.4" />
        <line x1={L} x2={W - R} y1={y(doc.budget_w)} y2={y(doc.budget_w)} stroke="var(--bad)" strokeDasharray="6 3" />
        <text x={L + 4} y={y(doc.budget_w) - 3} fontSize="10" fill="var(--bad)">budget</text>
        <path d={path(2)} fill="none" stroke="var(--ink3)" strokeWidth="1" strokeDasharray="2 2" />
        <path d={capPath} fill="none" stroke="var(--warn)" strokeWidth="1.5" />
        <path d={path(1)} fill="none" stroke="var(--ok)" strokeWidth="2" />
        {mark(doc.marks.surge_s, "surge starts")}
        {mark(doc.marks.cap_set_s, "cap set")}
        {[0, 500, 1000, 1500].filter((v) => v <= yMax).map((v) => <text key={v} x={4} y={y(v) + 3} fontSize="10" fill="var(--ink3)">{v} W</text>)}
        <text x={L} y={H - 8} fontSize="10" fill="var(--ink3)">model time (green: draw · dotted: what the workload wants · orange: cap)</text>
      </svg>
      <figcaption style={{ color: "var(--ink3)", fontSize: 12 }}>Model of ours, not real hardware. Fixed numbers; a cap pulls the draw down at 500 W/s.</figcaption>
    </figure>
  );
}
