import type { ThermalDoc } from "../types";

/** The model rack's temperature as a line, the 70 C limit, the fan duty as a thin line, and the moments the BMC went away and came back. A MODEL: labelled in the chart. */
export default function ThermalChart({ doc, title }: { doc: ThermalDoc; title: string }) {
  const W = 560, H = 220, L = 38, R = 10, T = 14, B = 26;
  const s = doc.samples;
  if (!s.length) return null;
  const tEnd = s[s.length - 1][0];
  // show from 20 s before the restart to the end
  const from = Math.max(s[0][0], (doc.marks.restart_s ?? s[0][0]) - 20), span = Math.max(1, tEnd - from);
  const x = (t: number) => L + ((t - from) / span) * (W - L - R);
  const yMax = Math.max(100, Math.ceil(doc.max_temp_c / 10) * 10), yMin = 30;
  const y = (v: number) => T + (1 - (v - yMin) / (yMax - yMin)) * (H - T - B);
  const pts = s.filter(([t]) => t >= from);
  const line = pts.map(([t, v], i) => `${i ? "L" : "M"}${x(t).toFixed(1)},${y(v).toFixed(1)}`).join(" ");
  const duty = pts.map(([t, , d], i) => `${i ? "L" : "M"}${x(t).toFixed(1)},${(T + (1 - d / 100) * (H - T - B)).toFixed(1)}`).join(" ");
  const mark = (t: number | undefined, label: string, col: string) => t === undefined ? null : (
    <g key={label}><line x1={x(t)} x2={x(t)} y1={T} y2={H - B} stroke={col} strokeDasharray="4 3" /><text x={x(t) > W - 120 ? x(t) - 3 : x(t) + 3} y={T + 10} fontSize="10" fill={col} textAnchor={x(t) > W - 120 ? "end" : "start"}>{label}</text></g>);
  const trip = pts.find(([, v]) => v >= doc.limit_c);
  return (
    <figure data-testid="thermal-chart" style={{ margin: "6px 0" }}>
      <figcaption><b>{title}</b> <span style={{ color: "var(--ink3)" }}>· peak {doc.max_temp_c.toFixed(1)} °C · {doc.host_tripped ? "host work LOST (thermal trip)" : "host work kept"}</span></figcaption>
      <svg viewBox={`0 0 ${W} ${H}`} role="img" aria-label={`${title}: model rack temperature`} style={{ width: "100%", maxWidth: W }}>
        <rect x={L} y={T} width={W - L - R} height={H - T - B} fill="none" stroke="var(--ink3)" strokeOpacity="0.4" />
        <line x1={L} x2={W - R} y1={y(doc.limit_c)} y2={y(doc.limit_c)} stroke="var(--bad)" strokeDasharray="6 3" />
        <text x={L + 4} y={y(doc.limit_c) - 3} fontSize="10" fill="var(--bad)">70 °C: the host stops its work</text>
        <path d={duty} fill="none" stroke="var(--ink3)" strokeWidth="1" opacity="0.6" />
        <path d={line} fill="none" stroke={doc.host_tripped ? "var(--bad)" : "var(--ok)"} strokeWidth="2" />
        {mark(doc.marks.restart_s, "BMC restarts", "var(--ink)")}
        {mark(doc.marks.back_s, "BMC back", "var(--ink)")}
        {doc.alarms.map((a, i) => <g key={i}>{mark(a.t, `watchdog alarm after ${a.after_s.toFixed(0)} s`, "var(--warn)")}</g>)}
        {trip && <circle cx={x(trip[0])} cy={y(trip[1])} r="4" fill="var(--bad)" />}
        {[40, 55, 70, 85, 100].filter((v) => v <= yMax).map((v) => <text key={v} x={4} y={y(v) + 3} fontSize="10" fill="var(--ink3)">{v}</text>)}
        <text x={L} y={H - 8} fontSize="10" fill="var(--ink3)">model time, 0.5 s steps (grey line: fan duty %)</text>
      </svg>
      <figcaption style={{ color: "var(--ink3)", fontSize: 12 }}>Model of ours, not real hardware. Fan behaviour during a real BMC reset is unverified.</figcaption>
    </figure>
  );
}
