/** BlindWindow.tsx — "Blind window": the same BMC restart without and with preparation, plus the half-done update that survives a reboot (F4).
 *  Plain English: while the BMC restarts nobody watches the rack; prepared, the model rack stays cool and the host keeps its work. A MODEL rack, labelled.
 *  Links: stories/e37-bmc-restart-classic.yaml, stories/e38-bmc-restart-prepared.yaml, docs/adr/0054-console-from-canvas.md */
import { api } from "../api";
import type { ThermalDoc, TraceEvent } from "../types";
import { useData } from "../ui/useData";
import { Chip, Empty, ErrorBox, PageHead, Section, Skeleton, Source, StepRow } from "../ui/kit";
import { BLIND, REPEATS } from "../content/features";
import StoryRun from "./StoryRun";
import ThermalChart, { CHART_CSS } from "./ThermalChart";

type Col = { runId: string; doc: ThermalDoc; events: TraceEvent[] } | "none";

async function newestWithCurve(story: string, given?: string): Promise<Col> {
  const ids = given ? [given] : (await api.runs()).filter((r) => r.story === story).map((r) => r.run_id);
  for (const id of ids) {
    const doc = await api.thermal(id).catch(() => null);
    if (doc) { const t = await api.trace(id); return { runId: id, doc, events: t.events }; }
  }
  return "none";
}

/** The run's own result line: "The BMC is back after 191.0 s; the rack peaked at 135.25 C". */
function outcome(events: TraceEvent[]) {
  // the restart block records its results under the orchestrator probe; leave out only the runner's step bookkeeping ("step N started", "passed")
  const steps = events.filter((e) => e.block_id === "lifecycle/bmc-self-update" && !/^step \d+ started$|^(passed|failed)$/.test(e.result));
  const res = [...steps].reverse().find((e) => e.kind === "result") ?? steps[steps.length - 1];
  const back = res?.title_plain.match(/back after ([\d.]+) s/)?.[1];
  return { steps, res, back };
}

function Column({ title, tag, col, note, kind }: { title: string; tag: string; col: Col | undefined; note: string; kind: "classic" | "prepared" }) {
  if (col === undefined) return <div className="card"><Skeleton h={22} w="60%" /><Skeleton h={190} style={{ marginTop: 14 }} /><Skeleton h={60} style={{ marginTop: 14 }} /></div>;
  if (col === "none") return <div className="card" data-testid="blind-missing"><h3 className="h3">{title}</h3><div style={{ marginTop: 12 }}><Empty>No saved run with a temperature curve in this copy.</Empty></div></div>;
  const { steps, res, back } = outcome(col.events);
  const lost = col.doc.host_tripped;
  return (
    <div className="card rise" data-testid={`blind-col-${kind}`} style={{ boxShadow: `inset 0 3px 0 ${lost ? "var(--bad)" : "var(--ok)"}` }}>
      <div className="row" style={{ justifyContent: "space-between" }}>
        <div><h3 className="h3">{title}</h3><div className="mono tiny faint" style={{ marginTop: 2 }}>{tag} · {col.runId}</div></div>
        <Chip kind={lost ? "bad" : "ok"}>{lost ? "HOST WORK LOST" : "HOST WORK KEPT"}</Chip>
      </div>
      <p className="small muted" style={{ margin: "10px 0 14px" }}>{note}</p>
      <div className="grid g220" style={{ gap: 10, marginBottom: 16 }}>
        <div className="card2"><div style={{ fontSize: 26, fontWeight: 700, letterSpacing: "-.8px", color: lost ? "var(--badI)" : "var(--okI)" }}>{col.doc.max_temp_c.toFixed(2)} °C</div><div className="tiny muted">peak in the model rack (limit {col.doc.limit_c.toFixed(0)} °C)</div></div>
        <div className="card2"><div style={{ fontSize: 26, fontWeight: 700, letterSpacing: "-.8px" }}>{back ? `${back} s` : "—"}</div><div className="tiny muted">until the BMC is back (measured in the run)</div></div>
      </div>
      <ThermalChart doc={col.doc} title={title} compact />
      <p data-testid="blind-outcome" className="small" style={{ margin: "14px 0 6px", fontWeight: 600 }}>Outcome: {res ? `${res.title_plain} — ${res.result}` : "(no result event)"}</p>
      <div>{steps.map((e, i) => <StepRow key={e.seq} n={i + 1} title={e.title_plain} result={e.result} status={e.status === "fail" ? "fail" : "ok"} />)}</div>
    </div>
  );
}

/** Both runs' curves on one clock, so the gap between them is visible at a glance. */
function Overlay({ a, b }: { a: ThermalDoc; b: ThermalDoc }) {
  const W = 900, H = 300, L = 44, R = 14, T = 18, B = 30;
  const tMax = Math.ceil(Math.max(a.samples.at(-1)![0], b.samples.at(-1)![0]) / 20) * 20;
  const yMax = Math.max(100, Math.ceil(Math.max(a.max_temp_c, b.max_temp_c) / 20) * 20), yMin = 30;
  const x = (t: number) => L + (t / tMax) * (W - L - R), y = (v: number) => T + (1 - (v - yMin) / (yMax - yMin)) * (H - T - B);
  const path = (d: ThermalDoc) => d.samples.map(([t, v], i) => `${i ? "L" : "M"}${x(t).toFixed(1)},${y(v).toFixed(1)}`).join(" ");
  const peak = (d: ThermalDoc) => d.samples.reduce((m, s) => (s[1] > m[1] ? s : m), d.samples[0]);
  const pa = peak(a), alarm = b.alarms[0];
  return (
    <figure style={{ margin: 0 }}>
      <style>{CHART_CSS}</style>
      <svg viewBox={`0 0 ${W} ${H}`} role="img" aria-label={`Model rack temperature: classic peak ${a.max_temp_c} °C, prepared peak ${b.max_temp_c} °C`} style={{ width: "100%", height: "auto", display: "block" }}>
        {[40, 70, 100, 140].filter((v) => v <= yMax).map((v) => <g key={v}><line x1={L} x2={W - R} y1={y(v)} y2={y(v)} stroke="var(--line)" /><text x={L - 8} y={y(v) + 3} fontSize="11" fill="var(--ink3)" textAnchor="end" fontFamily="var(--mono)">{v} °C</text></g>)}
        <rect x={L} y={y(yMax)} width={W - L - R} height={y(a.limit_c) - y(yMax)} fill="var(--badT)" opacity=".45" />
        <line x1={L} x2={W - R} y1={y(a.limit_c)} y2={y(a.limit_c)} stroke="var(--bad)" strokeDasharray="6 3" />
        <text x={W - R - 4} y={y(a.limit_c) - 5} fontSize="11" fill="var(--badI)" textAnchor="end">70 °C: the host stops its work</text>
        <line x1={x(0)} x2={x(0)} y1={T} y2={H - B} stroke="var(--ink2)" strokeDasharray="4 3" /><text x={x(0) + 4} y={T + 10} fontSize="11" fill="var(--ink2)">BMC restarts</text>
        {b.marks.back_s != null && <g><line x1={x(b.marks.back_s)} x2={x(b.marks.back_s)} y1={T} y2={H - B} stroke="var(--okI)" strokeDasharray="4 3" /><text x={x(b.marks.back_s) - 4} y={T + 24} fontSize="11" fill="var(--okI)" textAnchor="end">prepared: back</text></g>}
        {a.marks.back_s != null && <g><line x1={x(a.marks.back_s)} x2={x(a.marks.back_s)} y1={T} y2={H - B} stroke="var(--badI)" strokeDasharray="4 3" /><text x={x(a.marks.back_s) + 4} y={T + 38} fontSize="11" fill="var(--badI)">classic: back</text></g>}
        <path d={path(a)} fill="none" stroke="var(--bad)" strokeWidth="2.5" pathLength={1} className="sx-draw" />
        <path d={path(b)} fill="none" stroke="var(--ok)" strokeWidth="2.5" pathLength={1} className="sx-draw d2" />
        <circle cx={x(pa[0])} cy={y(pa[1])} r="5" fill="var(--bad)" className="pop" /><text x={x(pa[0]) + 8} y={y(pa[1]) + 4} fontSize="11" fill="var(--badI)" fontWeight="600">peak {a.max_temp_c.toFixed(2)} °C</text>
        {alarm && <g><circle cx={x(alarm.t)} cy={y(alarm.temp_c)} r="5" fill="var(--warn)" className="pop" /><text x={x(alarm.t) + 8} y={y(alarm.temp_c) + 16} fontSize="11" fill="var(--warnI)">watchdog alarm after {alarm.after_s.toFixed(1)} s</text></g>}
        {[0, tMax / 4, tMax / 2, (3 * tMax) / 4, tMax].map((t) => <text key={t} x={x(t)} y={H - 10} fontSize="10" fill="var(--ink3)" textAnchor="middle" fontFamily="var(--mono)">{t.toFixed(0)} s</text>)}
      </svg>
      <figcaption className="row small" style={{ gap: 16, marginTop: 8 }}>
        <span className="row" style={{ gap: 6 }}><span style={{ width: 18, height: 3, background: "var(--bad)", borderRadius: 2 }} />Classic (E37)</span>
        <span className="row" style={{ gap: 6 }}><span style={{ width: 18, height: 3, background: "var(--ok)", borderRadius: 2 }} />Prepared (E38)</span>
        <span className="faint">Model clock: back at {a.marks.back_s?.toFixed(1)} s and {b.marks.back_s?.toFixed(1)} s; the times on the cards are the ones measured in the run. Model of ours (fixed numbers), not real hardware.</span>
      </figcaption>
    </figure>
  );
}

const PREP = [
  ["Ask the rules first", "The restart is allowed only if no rule objects (for example an open leak hold)."],
  ["Arm the rack", "Hold a safe fan setting and raise an alarm if the BMC is silent for 30 s."],
  ["Note where the cooling log has got", "A cursor into the cooling unit's event log, saved before going dark."],
  ["Catch up afterwards", "Read everything that happened in the gap, answer the leak as if live, stand the watchdog down."],
];
const RESUME = [
  ["Note written", "Before the reboot: activation of 1.1.0 is pending."], ["BMC reboots", "Hard reboot; the note survives."],
  ["Resume at boot", "A boot unit picks up the note and waits again."], ["Attested", "The device proves itself, trusted against 1.1.0."],
  ["Health window", "Confirmed; the note is removed."],
];

export default function BlindWindow({ classicRun, preparedRun }: { classicRun?: string; preparedRun?: string }) {
  const a = useData(`blind:e37:${classicRun ?? ""}`, () => newestWithCurve("e37-bmc-restart-classic", classicRun));
  const b = useData(`blind:e38:${preparedRun ?? ""}`, () => newestWithCurve("e38-bmc-restart-prepared", preparedRun));
  const ca = a.error ? "none" as const : a.data, cb = b.error ? "none" as const : b.data;
  return (
    <div className="page">
      <PageHead eyebrow="Lifecycle · blind window and resume" eyebrowTone="lif" title="The BMC goes dark for its own restart. What happens to the" highlight="rack" hl="lif" after="?"
        lede={<>For about two minutes nothing watches the fans, the pumps or the leak sensors. A plain restart loses the host's work; a prepared restart keeps it, and a half-done update now carries on after a reboot. <strong>Bench-emulated restart of the same image and a model rack: not a real update-manager test; fan behaviour during a real BMC reset is unverified.</strong></>}>
        <div className="row" style={{ marginTop: 16 }}><Chip kind="prototype">prototype</Chip><Chip kind="emu">BENCH-EMULATED</Chip></div>
      </PageHead>

      <Section first eyebrow="The two restarts" eyebrowTone="lif" title="Same restart, same model rack, same leak in the gap">
        <div className="grid g2">
          <Column title="Classic restart" tag="E37" kind="classic" col={ca} note="No preparation: the BMC is simply restarted." />
          <Column title="Prepared restart" tag={`E38 · ${BLIND.e38.runs}`} kind="prepared" col={cb} note={`The Coordinator prepares first, then catches up. Across ${BLIND.e38.runs}: peak ${BLIND.e38.peak}; leak answered ${BLIND.e38.leak}; ${BLIND.e38.lost} events lost.`} />
        </div>
      </Section>

      {ca && cb && ca !== "none" && cb !== "none" && (
        <Section eyebrow="Rack temperature while the BMC is away" eyebrowTone="lif" title="Both saved curves on one clock">
          <div className="card"><Overlay a={ca.doc} b={cb.doc} /></div>
        </Section>
      )}
      {(a.error || b.error) ? <div className="section"><ErrorBox error={a.error ?? b.error} /></div> : null}

      <section className="grid g2 section">
        <div className="card">
          <div className="row" style={{ justifyContent: "space-between" }}><h3 className="h3">What the Coordinator does when prepared</h3><Chip kind="prototype">prototype</Chip></div>
          <ol style={{ listStyle: "none", padding: 0, margin: "12px 0 0", display: "grid", gap: 12 }}>
            {PREP.map(([t, d], i) => <li key={t} className={`row rise d${i + 1}`} style={{ alignItems: "flex-start", flexWrap: "nowrap", gap: 12 }}>
              <span className="mono" style={{ width: 28, height: 28, flex: "none", borderRadius: 999, display: "grid", placeItems: "center", background: "var(--lifT)", color: "var(--lifI)", fontWeight: 600, fontSize: 12 }}>{i + 1}</span>
              <div><div style={{ fontWeight: 600 }}>{t}</div><div className="small muted">{d}</div></div></li>)}
          </ol>
        </div>
        <div className="card">
          <div className="row" style={{ justifyContent: "space-between" }}><h3 className="h3">Results across the saved runs</h3><Chip kind="ok">shown</Chip></div>
          <table style={{ marginTop: 8 }}><tbody>
            <tr><td className="mono">E37</td><td>Classic restart: rack over 70 °C, host work lost, leak never answered</td><td><Chip kind="bad">LOST</Chip></td></tr>
            <tr><td className="mono">E38</td><td>Prepared restart: {BLIND.e38.peak}, alarm {BLIND.e38.alarm}</td><td><Chip kind="ok">{BLIND.e38.runs.toUpperCase()}</Chip></td></tr>
            <tr><td className="mono">E39</td><td>{BLIND.e39.what}, back in {BLIND.e39.back}</td><td><Chip kind="ok">{BLIND.e39.runs.toUpperCase()}</Chip></td></tr>
          </tbody></table>
          <p className="tiny faint" style={{ margin: "10px 0 0" }}>From {BLIND.source}.</p>
        </div>
      </section>

      <Section eyebrow="Resume after a reboot · finding F4 fixed" eyebrowTone="lif" title="A half-done update survives a BMC reboot"
        lede="Firmware 1.1.0 waits in the device's spare bank. The BMC reboots hard. Before the fix it forgot it was waiting, so the later switch ran new firmware without a fresh trust check. Now it keeps a note, waits again at boot, and the switch is attested and confirmed like any other.">
        <div className="grid" style={{ gridTemplateColumns: "repeat(auto-fit, minmax(min(170px, 100%), 1fr))", gap: 10, marginBottom: 16 }}>
          {RESUME.map(([t, d], i) => (
            <div key={t} className={`card tight rise d${i + 1}`}>
              <div className="row" style={{ justifyContent: "space-between" }}><span className="mono faint">0{i + 1}</span><Chip kind="ok">ok</Chip></div>
              <div style={{ fontWeight: 600, marginTop: 8 }}>{t}</div><div className="small muted">{d}</div>
            </div>))}
        </div>
        <StoryRun story="e31e-staged-update-survives-bmc-reboot" title="The recorded resume run (E31e)" testid="blind-resume" limit={8}
          keep={/note about the waiting update|Restarting the BMC|Device runs|asks the BMC to activate|reset line|resets the device|proved itself|update is confirmed|Ledger verified/}
          right={<Chip kind="built">E31e · {REPEATS.e31e.def} default · {REPEATS.e31e.hard} hardened</Chip>} />
      </Section>

      <div className="card section" style={{ marginTop: 40 }}>
        <div className="row" style={{ justifyContent: "space-between" }}><h3 className="h3">What this does not show</h3><Chip>limits</Chip></div>
        <ul className="small muted" style={{ margin: "10px 0 0", paddingLeft: 18 }}>
          <li>The restart is a reboot of the same image; no image is replaced. It is not a test of the real OpenBMC update manager.</li>
          <li>The rack and the host are a model of ours with fixed numbers. What real fans do while a real BMC resets is unknown.</li>
          <li>{BLIND.retry}</li>
          <li>Only the cooling unit's stored event log is caught up; momentary leak signals on the BMC's own lines are not.</li>
        </ul>
      </div>
      <Source>the saved runs of e37-bmc-restart-classic, e38-bmc-restart-prepared and e31e-staged-update-survives-bmc-reboot (their own trace and thermal files); repeat counts from {BLIND.source} and {REPEATS.source}. Emulator, not real hardware.</Source>
    </div>
  );
}
