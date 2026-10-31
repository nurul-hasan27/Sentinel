/** ThermalChart.tsx — the model rack's temperature during a BMC restart, drawn from the run's own thermal.json.
 *  Plain English: one line for the rack's heat, a red 70 °C line where the host stops its work, and marks for when the BMC left and came back. A MODEL, labelled.
 *  Links: docs/adr/0054-console-from-canvas.md, docs/phases/P07a-closure-and-bmc-update/PLAN.md section 4 (the model) */
import type { ThermalDoc } from "../types";

/** Shared by the charts: the line draws itself in (pathLength 1), reduced motion turns it off (styles.css). */
export const CHART_CSS = `@keyframes sx-draw{from{stroke-dashoffset:1}to{stroke-dashoffset:0}}.sx-draw{stroke-dasharray:1;stroke-dashoffset:1;animation:sx-draw 1.6s cubic-bezier(.4,0,.2,1) forwards}.sx-draw.d2{animation-delay:.35s}@media (prefers-reduced-motion:reduce){.sx-draw{stroke-dashoffset:0}}`;

export default function ThermalChart({ doc, title, compact = false }: { doc: ThermalDoc; title: string; compact?: boolean }) {
  const W = 560, H = compact ? 190 : 230, L = 34, R = 10, T = 16, B = 26;
  const s = doc.samples;
  if (!s.length) return null;
  const tEnd = s[s.length - 1][0];
  const from = Math.max(s[0][0], (doc.marks.restart_s ?? s[0][0]) - 20), span = Math.max(1, tEnd - from);
  const x = (t: number) => L + ((t - from) / span) * (W - L - R);
  const yMax = Math.max(100, Math.ceil(doc.max_temp_c / 20) * 20), yMin = 30;
  const y = (v: number) => T + (1 - (v - yMin) / (yMax - yMin)) * (H - T - B);
  const pts = s.filter(([t]) => t >= from);
  const line = pts.map(([t, v], i) => `${i ? "L" : "M"}${x(t).toFixed(1)},${y(v).toFixed(1)}`).join(" ");
  const area = `${line} L${x(pts[pts.length - 1][0]).toFixed(1)},${H - B} L${x(pts[0][0]).toFixed(1)},${H - B} Z`;
  const duty = pts.map(([t, , d], i) => `${i ? "L" : "M"}${x(t).toFixed(1)},${(T + (1 - d / 100) * (H - T - B)).toFixed(1)}`).join(" ");
  const col = doc.host_tripped ? "var(--bad)" : "var(--ok)";
  const gid = `tg-${doc.host_tripped ? "bad" : "ok"}-${Math.round(doc.max_temp_c * 100)}`;
  const mark = (t: number | undefined, label: string, c: string, dy = 0) => t === undefined ? null : (
    <g key={label}><line x1={x(t)} x2={x(t)} y1={T} y2={H - B} stroke={c} strokeDasharray="4 3" strokeOpacity=".8" />
      <text x={x(t) > W - 130 ? x(t) - 4 : x(t) + 4} y={T + 10 + dy} fontSize="10" fill={c} textAnchor={x(t) > W - 130 ? "end" : "start"} fontFamily="var(--mono)">{label}</text></g>);
  const trip = pts.find(([, v]) => v >= doc.limit_c);
  return (
    <figure data-testid="thermal-chart" style={{ margin: 0 }}>
      <style>{CHART_CSS}</style>
      <figcaption className="small" style={{ marginBottom: 8 }}>
        <b>{title}</b> <span className="faint">· peak {doc.max_temp_c.toFixed(1)} °C · </span>
        <span style={{ color: doc.host_tripped ? "var(--badI)" : "var(--okI)", fontWeight: 600 }}>{doc.host_tripped ? "host work LOST (thermal trip)" : "host work kept"}</span>
      </figcaption>
      <svg viewBox={`0 0 ${W} ${H}`} role="img" aria-label={`${title}: model rack temperature, peak ${doc.max_temp_c.toFixed(1)} °C`} style={{ width: "100%", height: "auto", display: "block" }}>
        <defs><linearGradient id={gid} x1="0" x2="0" y1="0" y2="1"><stop offset="0" stopColor={col} stopOpacity=".22" /><stop offset="1" stopColor={col} stopOpacity="0" /></linearGradient></defs>
        {[40, 70, 100, 130].filter((v) => v <= yMax).map((v) => (
          <g key={v}><line x1={L} x2={W - R} y1={y(v)} y2={y(v)} stroke="var(--line)" /><text x={L - 6} y={y(v) + 3} fontSize="10" fill="var(--ink3)" textAnchor="end" fontFamily="var(--mono)">{v}</text></g>))}
        <rect x={L} y={y(yMax)} width={W - L - R} height={Math.max(0, y(doc.limit_c) - y(yMax))} fill="var(--badT)" opacity=".55" />
        <line x1={L} x2={W - R} y1={y(doc.limit_c)} y2={y(doc.limit_c)} stroke="var(--bad)" strokeDasharray="6 3" />
        <text x={W - R - 4} y={y(doc.limit_c) - 4} fontSize="10" fill="var(--badI)" textAnchor="end">70 °C: the host stops its work</text>
        <path d={duty} fill="none" stroke="var(--ink3)" strokeWidth="1" opacity=".5" />
        <path d={area} fill={`url(#${gid})`} className="fade" />
        <path d={line} fill="none" stroke={col} strokeWidth="2.5" strokeLinejoin="round" strokeLinecap="round" pathLength={1} className="sx-draw" />
        {mark(doc.marks.restart_s, "BMC restarts", "var(--ink2)")}
        {mark(doc.marks.back_s, "BMC back", "var(--ink2)", 12)}
        {doc.alarms.map((a, i) => <g key={i}>{mark(a.t, `watchdog alarm after ${a.after_s.toFixed(0)} s`, "var(--warnI)", 24)}</g>)}
        {trip && <circle cx={x(trip[0])} cy={y(trip[1])} r="4.5" fill="var(--bad)" className="pop" />}
        <text x={L} y={H - 8} fontSize="10" fill="var(--ink3)">model time, 0.5 s steps (grey line: fan duty %)</text>
      </svg>
      <figcaption className="tiny faint" style={{ marginTop: 6 }}>Model of ours, not real hardware. Fan behaviour during a real BMC reset is unverified.</figcaption>
    </figure>
  );
}
