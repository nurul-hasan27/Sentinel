/** Impact.tsx — a quick downtime calculator and the three-scenario business-case model, both on typed assumptions.
 *  Plain English: you set the numbers; the demo measured none of them, and the page says which inputs are assumptions.
 *  Links: design canvas board Impact, src/content/impact.ts, docs/adr/0054-console-from-canvas.md */
import { useMemo, useState, type ChangeEvent, type CSSProperties } from "react";
import { Chip, PageHead, Section, tone } from "../ui/kit";
import { KIND_CHIP, OTHER, PRESETS, SLIDERS, SOURCES, model, money, type Params } from "../content/impact";

type PresetKey = keyof typeof PRESETS;
const NAMES: [PresetKey, string][] = [["conservative", "Conservative"], ["realistic", "Realistic"], ["optimistic", "Optimistic"]];

function Quick() {
  const [n, setN] = useState({ racks: 20, incidents: 6, hours: 4, cost: 5000, share: 30 });
  const set = (k: keyof typeof n) => (e: ChangeEvent<HTMLInputElement>) => setN({ ...n, [k]: Number(e.target.value) || 0 });
  const avoided = n.racks * n.incidents * n.hours * (n.share / 100);
  const fields: [keyof typeof n, string][] = [["racks", "Racks"], ["incidents", "Incidents per rack per year"], ["hours", "Hours of downtime per incident"], ["cost", "Cost per downtime hour"], ["share", "Share of incidents prevented (%)"]];
  return (
    <div className="grid g2">
      <div className="card">
        <div className="grid g220" style={{ gap: 12 }}>
          {fields.map(([k, l]) => (
            <label key={k} className="stack" style={{ gap: 6 }}><span className="small muted">{l}</span>
              <input type="number" min={0} inputMode="decimal" value={n[k]} onChange={set(k)} data-testid={"imp-" + k} /></label>
          ))}
        </div>
      </div>
      <div className="card" style={{ background: "#02093a", color: "#fff", border: 0, display: "flex", flexDirection: "column", justifyContent: "center" }} data-testid="imp-result" aria-live="polite">
        <div className="mono" style={{ fontSize: 11, letterSpacing: ".06em", color: "#ffd27a" }}>YOUR ESTIMATE</div>
        <div style={{ fontSize: 40, fontWeight: 700, letterSpacing: "-1px", marginTop: 8 }}>{avoided.toLocaleString("en-US")} <span style={{ fontSize: 18, fontWeight: 600 }}>downtime hours avoided per year</span></div>
        <div style={{ fontSize: 20, fontWeight: 600, marginTop: 6 }}>{(avoided * n.cost).toLocaleString("en-US")} in cost</div>
        <div className="small" style={{ marginTop: 12, opacity: .8 }}>Hours avoided = racks × incidents × hours × share. These are your assumptions; the demo measured none of them.</div>
      </div>
    </div>
  );
}

function Chart({ series, payback }: { series: number[]; payback: number | null }) {
  const lo = Math.min(...series, 0), hi0 = Math.max(...series, 0), hi = hi0 - lo < 1 ? lo + 1 : hi0;
  const X = (m: number) => 48 + m / 36 * 580, Y = (v: number) => 12 + (hi - v) / (hi - lo) * 208;
  const d = series.map((v, i) => `${i ? "L" : "M"}${X(i).toFixed(1)},${Y(v).toFixed(1)}`).join(" ");
  const area = `${d} L${X(36)},${Y(0)} L${X(0)},${Y(0)} Z`;
  const pos = series[series.length - 1] >= 0;
  return (
    <svg viewBox="0 0 640 250" width="100%" role="img" aria-label={`Cumulative net value over 36 months, ending at ${money(series[series.length - 1])}`} style={{ display: "block" }}>
      <line x1="48" x2="628" y1={Y(0)} y2={Y(0)} stroke="var(--line2)" strokeDasharray="4 4" />
      <path d={area} fill={pos ? "var(--okT)" : "var(--badT)"} opacity=".7" />
      <path d={d} fill="none" stroke={pos ? "var(--ok)" : "var(--bad)"} strokeWidth="3" strokeLinejoin="round" pathLength={1} style={{ strokeDasharray: 1, strokeDashoffset: 0, transition: "d .4s ease" }} />
      {[0, 12, 24, 36].map((m) => <text key={m} x={X(m)} y="244" textAnchor="middle" fontSize="11" fill="var(--ink3)">month {m}</text>)}
      <text x="44" y={Y(hi) + 4} textAnchor="end" fontSize="11" fill="var(--ink3)">{money(hi)}</text>
      <text x="44" y={Y(lo) + 4} textAnchor="end" fontSize="11" fill="var(--ink3)">{money(lo)}</text>
      {payback !== null && <><line x1={X(payback)} x2={X(payback)} y1="12" y2="220" stroke="var(--blue)" strokeDasharray="3 3" /><text x={X(payback) + 6} y="24" fontSize="11" fill="var(--blue)">break-even · month {payback}</text></>}
    </svg>
  );
}

function Model() {
  const [preset, setPreset] = useState<PresetKey | "custom">("realistic");
  const [p, setP] = useState<Params>({ ...PRESETS.realistic });
  const r = useMemo(() => model(p), [p]);
  const items: [string, string, number, string][] = [["Fault isolation", "B1 · failures the OS could not see", r.b1, "sig"], ["Update downtime", "B2 · shorter blackouts", r.b2, "lif"], ["Staff hours", "B3 · fewer manual checks", r.b3, "tru"], ["Breach risk", "B4 · lower chance of a breach", r.b4, "shi"], ["Leak damage", "B5 · graded leak response", r.b5, "fac"]];
  const mx = Math.max(...items.map((i) => i[2]), 1);
  const tiles: [string, string, string, CSSProperties][] = [
    ["Annual benefit", money(r.annual), "at full adoption", {}],
    ["3-year net", money(r.net), "benefits minus costs", { background: r.net >= 0 ? "var(--ok)" : "var(--bad)", color: r.net >= 0 ? "#05301d" : "#fff", border: 0 }],
    ["ROI", (r.roi * 100).toFixed(0) + "%", "over 3 years", { background: r.roi >= 0 ? "var(--okT)" : "var(--badT)", color: r.roi >= 0 ? "var(--okI)" : "var(--badI)", border: 0 }],
    ["Payback", r.payback === null ? "Not in 3 yrs" : r.payback + " mo", "first month net ≥ 0", { background: "#02093a", color: "#fff", border: 0 }],
    ["NPV", money(r.npv), `at ${p.disc}% discount`, {}],
  ];
  return (<>
    <div className="seg" role="group" aria-label="Scenario preset" style={{ marginBottom: 16 }}>
      {NAMES.map(([k, l]) => <button key={k} type="button" aria-pressed={preset === k} onClick={() => { setPreset(k); setP({ ...PRESETS[k] }); }}>{l}</button>)}
      {preset === "custom" && <button type="button" aria-pressed>Custom</button>}
    </div>
    <div className="grid g2">
      <div className="card">
        <h3 className="h3">Your assumptions</h3>
        <div className="stack" style={{ gap: 16, marginTop: 14 }}>
          {SLIDERS.map((s) => {
            const v = p[s.k];
            return (
              <div key={s.k}>
                <div className="row" style={{ justifyContent: "space-between", flexWrap: "nowrap" }}>
                  <label htmlFor={"rng-" + s.k} className="small" style={{ fontWeight: 600 }}>{s.label}</label>
                  <span className="row" style={{ gap: 8, flexWrap: "nowrap" }}><Chip kind={KIND_CHIP[s.kind]}>{s.kind === "Measure" ? "assumption · measure" : s.kind.toLowerCase()}</Chip><b className="mono">{s.fmt(v)}</b></span>
                </div>
                <input id={"rng-" + s.k} type="range" min={s.min} max={s.max} step={s.step} value={v} style={{ width: "100%", accentColor: "var(--blue)", minHeight: 28 }}
                  onChange={(e) => { const nv = parseFloat(e.target.value); if (isFinite(nv)) { setP({ ...p, [s.k]: nv }); setPreset("custom"); } }} />
                <div className="row tiny faint" style={{ justifyContent: "space-between" }}><span>{s.fmt(s.min)}</span><span>{s.hint}</span><span>{s.fmt(s.max)}</span></div>
              </div>
            );
          })}
        </div>
        <details style={{ marginTop: 16 }}>
          <summary className="small" style={{ cursor: "pointer", fontWeight: 600 }}>Other inputs held at the preset values</summary>
          <table style={{ marginTop: 8 }}><tbody>{OTHER.map((o) => <tr key={o.k}><td className="small">{o.label}</td><td><Chip kind={KIND_CHIP[o.kind]}>{o.kind.toLowerCase()}</Chip></td><td className="mono" style={{ textAlign: "right" }}>{o.fmt(p[o.k])}</td></tr>)}</tbody></table>
        </details>
      </div>
      <div className="stack">
        <div className="grid g220" style={{ gap: 10 }}>
          {tiles.map(([l, v, s, st]) => <div key={l} className="stat" style={{ padding: 16, borderRadius: 18, transition: "background .3s ease", ...st }}><div className="small" style={{ opacity: .85 }}>{l}</div><div style={{ fontSize: 26, fontWeight: 700, letterSpacing: "-.6px", marginTop: 4 }}>{v}</div><div className="tiny" style={{ opacity: .75 }}>{s}</div></div>)}
        </div>
        <div className="card">
          <div className="row" style={{ justifyContent: "space-between" }}><h3 className="h3">Cumulative net value, 36 months</h3><span className="tiny faint">adoption 30% → 70% → 100% (assumption)</span></div>
          <Chart series={r.series} payback={r.payback} />
        </div>
        <div className="card">
          <h3 className="h3">Where the yearly benefit comes from</h3>
          <div className="stack" style={{ gap: 10, marginTop: 12 }}>
            {items.map(([l, s, v, t]) => (
              <div key={l}><div className="row small" style={{ justifyContent: "space-between", flexWrap: "nowrap" }}><span><b>{l}</b> <span className="faint">{s}</span></span><span className="mono">{money(v)}</span></div>
                <div className="bar" style={{ height: 10, marginTop: 4 }}><i style={{ width: `${Math.max(.6, v / mx * 100)}%`, background: tone(t as never).c, transition: "width .3s ease" }} /></div></div>
            ))}
          </div>
        </div>
      </div>
    </div>
  </>);
}

export default function Impact() {
  const compare = useMemo(() => NAMES.map(([k, l]) => { const r = model(PRESETS[k]); return { l, net: money(r.net), pay: r.payback === null ? "no payback" : `${r.payback} months` }; }), []);
  return (
    <div className="page">
      <PageHead eyebrow="Impact" title="What could it be worth?" highlight="You set the numbers." hl="lif"
        lede="Every input is labelled as verified, derived or an assumption. We found no published figure for how much time a better BMC saves per failure, so the honest move is three scenarios and a pilot that measures the two biggest unknowns. The emulator demo measured none of these numbers." />
      <Section first eyebrow="Quick estimate" title="Downtime hours, in one line"><Quick /></Section>
      <Section eyebrow="Business case" title="Three scenarios, one editable model"><Model /></Section>
      <Section eyebrow="The pilot must measure" eyebrowTone="shi">
        <div className="grid g2">
          {[["1", "Blind share", "How often in-band tools inside the OS go dark during a failure, so only the BMC path helps. Counting only these avoids claiming credit existing tools already earn."], ["2", "Hours saved per incident", "Time from failure to a confident diagnosis, with and without Sentinel, on the same fleet."]].map(([n, t, b]) => (
            <div key={n} className="card row" style={{ alignItems: "flex-start", flexWrap: "nowrap", gap: 14 }}><span className="pop" style={{ width: 36, height: 36, borderRadius: 9999, background: "var(--badT)", color: "var(--badI)", display: "grid", placeItems: "center", fontWeight: 700, flex: "none" }}>{n}</span><div><h3 className="h3">{t}</h3><p className="small muted" style={{ margin: "6px 0 0" }}>{b}</p></div></div>
          ))}
        </div>
        <div className="grid g220" style={{ marginTop: 16 }}>
          {compare.map((c) => <div key={c.l} className="stat"><div className="small muted">{c.l}</div><div className="v" style={{ fontSize: 28 }}>{c.net}</div><div className="s">3-year net · {c.pay} payback</div></div>)}
        </div>
        <p className="small muted" style={{ marginTop: 14 }}>Costs are the engineering cost to turn the prototype into a product (an assumption, not a quote). Benefits are value in customer fleets. How much of that value a vendor captures is not modelled, and the prototype's own time is not counted.</p>
      </Section>
      <Section eyebrow="Inputs that come from sources">
        <div className="grid g260">
          {SOURCES.map((s) => <a key={s.href} href={s.href} target="_blank" rel="noreferrer" className="card lift" style={{ textDecoration: "none", color: "var(--ink)" }}><div style={{ fontSize: 22, fontWeight: 700, letterSpacing: "-.4px" }}>{s.v}</div><div className="small muted" style={{ marginTop: 6 }}>{s.t}</div></a>)}
        </div>
      </Section>
    </div>
  );
}
