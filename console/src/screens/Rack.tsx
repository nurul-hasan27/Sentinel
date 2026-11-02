/** Rack.tsx — "Rack and power": the backup BMC that takes over (E25), the power surge capped (E26), the rack view (E24b) and power agreement (E40b).
 *  Plain English: several emulated BMCs and one power budget; when the BMC in charge dies its partner keeps the hold, and a surge is capped back under budget.
 *  Links: stories/e25-bmc-failover.yaml, stories/e26-surge-capping.yaml, docs/adr/0043-surge-capping-policy.md, docs/adr/0054-console-from-canvas.md */
import { useMemo } from "react";
import { api } from "../api";
import type { PowerDoc, TraceEvent } from "../types";
import { useData } from "../ui/useData";
import { Bar, Chip, Empty, ErrorBox, PageHead, Section, Skeleton, Source, Stat, tone, type Tone } from "../ui/kit";
import { E40B, REPEATS } from "../content/features";
import PowerChart from "./PowerChart";
import StoryRun, { RunLine } from "./StoryRun";

async function newest<T>(story: string, given: string | undefined, fetchOne: (id: string) => Promise<T | null>): Promise<{ runId: string; ok: boolean; v: T } | "none"> {
  const runs = await api.runs();
  const ids = given ? [given] : runs.filter((r) => r.story === story).map((r) => r.run_id);
  for (const id of ids) { const v = await fetchOne(id).catch(() => null); if (v) return { runId: id, ok: runs.find((r) => r.run_id === id)?.ok ?? false, v }; }
  return "none";
}

const num = (s: string | undefined, re: RegExp) => { const m = s?.match(re); return m ? Number(m[1]) : null; };
const LIMIT_S = 20;

/** The failover rows, read from the E25 trace: who did what and how long it took. */
function failoverRows(ev: TraceEvent[]) {
  const scale = ev.filter((e) => e.plane === "scale" && !/^step \d+ started$|^(passed|failed)$/.test(e.result));   // the pair blocks record results under the orchestrator probe; only the runner bookkeeping is left out
  const out: { who: string; t: Tone; title: string; detail: string; s: number | null; label: string }[] = [];
  for (const e of scale) {
    if (e.title_plain.startsWith("The pair is formed")) out.push({ who: "PAIR", t: "sca", title: "The pair is formed", detail: `BMC 1 in charge; BMC 2 keeps a copy of its ledger (${e.result.split("; ")[1] ?? ""}).`, s: num(e.result, /^([\d.]+) s/), label: "" });
    else if (/answered the leak report in/.test(e.title_plain)) { const who = e.title_plain.split(" answered")[0]; out.push({ who: who.toUpperCase(), t: who === "BMC 1" ? "sig" : "ok", title: `${who} answers a leak report`, detail: e.result, s: num(e.title_plain, /in ([\d.]+) s/), label: "" }); }
    else if (/warned after .* in charge after/.test(e.title_plain)) out.push({ who: "BMC 2", t: "ok", title: e.title_plain, detail: e.result, s: num(e.title_plain, /in charge after ([\d.]+) s/), label: "takeover" });
    else if (/open holds are/.test(e.title_plain)) out.push({ who: "BMC 2", t: "fac", title: e.title_plain, detail: e.result, s: null, label: "" });
  }
  const kill = ev.find((e) => e.block_id === "fault/kill-bmc" && e.kind === "send");
  if (kill) { const i = out.findIndex((r) => r.label === "takeover"); out.splice(i < 0 ? out.length : i, 0, { who: "BMC 1", t: "bad", title: `${kill.title_plain} (fault injected)`, detail: "The BMC in charge is killed while the leak hold is open.", s: null, label: "" }); }
  return out;
}

export default function Rack({ failoverRun, powerRun }: { failoverRun?: string; powerRun?: string }) {
  const fo = useData(`rack:e25:${failoverRun ?? ""}`, () => newest("e25-bmc-failover", failoverRun, async (id) => { const t = await api.trace(id); return t.events.some((e) => e.plane === "scale") ? t.events : null; }));
  const pw = useData(`rack:e26:${powerRun ?? ""}`, () => newest<PowerDoc>("e26-surge-capping", powerRun, (id) => api.power(id)));
  const rows = useMemo(() => (fo.data && fo.data !== "none" ? failoverRows(fo.data.v) : []), [fo.data]);
  const takeover = rows.find((r) => r.label === "takeover")?.s;
  const p = pw.data && pw.data !== "none" ? pw.data.v : null;

  return (
    <div className="page">
      <PageHead eyebrow="Scale · rack and power" eyebrowTone="sca" title="One rack, several" highlight="BMCs" hl="sca" after=", one power budget."
        lede={<>A backup BMC that takes over and keeps the safety hold. A main BMC that lists the others and shows their holds. A power surge capped back under budget, with Redfish and the monitoring page telling the same story. <strong>Prototype of a backup-BMC design (not IBM's product); emulated BMCs; power is a model with fixed numbers.</strong></>}>
        <div className="row" style={{ marginTop: 16 }}><Chip kind="prototype">prototype</Chip><Chip kind="emu">EMULATED</Chip></div>
      </PageHead>

      <section className="grid g260 section first">
        {fo.data === undefined && !fo.error ? <Skeleton h={130} r={20} /> : <Stat t="sca" value={takeover != null ? `${takeover} s` : "—"} label="Partner in charge after the active BMC dies" sub={`E25 · limit ${LIMIT_S} s · hold kept`} />}
        {pw.data === undefined && !pw.error ? <Skeleton h={130} r={20} /> : <Stat t="fac" value={p?.cap_w ? `${p.cap_w.toFixed(0)} W` : "—"} label={p ? `Cap set after a ${p.peak_w.toFixed(0)} W surge on a ${p.budget_w.toFixed(0)} W budget` : "Cap after a surge"} sub={p?.under_after_s != null ? `E26 · back under budget in ${p.under_after_s.toFixed(2)} s` : "E26"} />}
        <Stat t="obs" value={E40B.diff} label="Difference between Redfish and the monitoring page" sub={`E40b · ${REPEATS.e40b.def}, hardened ${REPEATS.e40b.hard} · allowed ${E40B.allowed}`} />
        <Stat t="sca" value={REPEATS.e24b.window} label="A rack BMC restarts and is listed again" sub={`E24b · ${REPEATS.e24b.def} · limit ${REPEATS.e24b.limit}`} />
      </section>

      <Section eyebrow="Backup BMC · E25" eyebrowTone="sca" title="The BMC in charge dies while a leak hold is open">
        <div className="card" data-testid="rack-failover">
          {fo.error ? <ErrorBox error={fo.error} /> : fo.data === undefined ? <div className="stack" style={{ gap: 10 }}>{[0, 1, 2, 3, 4].map((i) => <Skeleton key={i} h={44} />)}</div>
            : fo.data === "none" ? <Empty testid="rack-failover-missing">No saved failover run in this copy.</Empty> : (
            <>
              <RunLine f={{ runId: fo.data.runId, ok: fo.data.ok, events: [] }} />
              <div style={{ marginTop: 10 }}>
                {rows.map((r, i) => (
                  <div key={i} className={`rise d${Math.min(6, i + 1)}`} style={{ display: "grid", gridTemplateColumns: "72px minmax(0,1fr) minmax(90px, 220px)", gap: 14, alignItems: "center", padding: "12px 0", borderBottom: "1px solid var(--line)" }}>
                    <span className="mono" style={{ fontSize: 10.5, fontWeight: 600, padding: "4px 8px", borderRadius: 8, textAlign: "center", background: tone(r.t).t, color: tone(r.t).i }}>{r.who}</span>
                    <div style={{ minWidth: 0 }}><div style={{ fontWeight: 600, overflowWrap: "anywhere" }}>{r.title}</div><div className="small muted" style={{ overflowWrap: "anywhere" }}>{r.detail}</div></div>
                    <div>{r.s != null ? <><div className="mono small" style={{ textAlign: "right", fontWeight: 600 }}>{r.s} s</div><Bar pct={(r.s / LIMIT_S) * 100} t={r.t} /></> : null}</div>
                  </div>))}
              </div>
              <p className="tiny faint" style={{ margin: "10px 0 0" }}>Bars are scaled to the {LIMIT_S} s takeover limit. Seconds are measured from the start of each step.</p>
            </>)}
        </div>
      </Section>

      <Section eyebrow="Power surge · E26" eyebrowTone="fac" title="The rack suddenly wants far more power than its budget">
        <div className="grid" style={{ gridTemplateColumns: "repeat(auto-fit, minmax(min(560px, 100%), 1fr))" }}>
          <div className="card" data-testid="rack-power">
            {pw.error ? <ErrorBox error={pw.error} /> : pw.data === undefined ? <Skeleton h={280} /> : pw.data === "none" ? <Empty testid="rack-power-missing">No saved power run in this copy.</Empty> : (
              <><RunLine f={{ runId: pw.data.runId, ok: pw.data.ok, events: [] }} /><div style={{ marginTop: 12 }}><PowerChart doc={pw.data.v} /></div></>)}
          </div>
          <div className="stack">
            <div className="card">
              <h3 className="h3">What the BMC must do</h3>
              <ul className="small muted" style={{ margin: "10px 0 0", paddingLeft: 18 }}>
                <li>The load climbs to 130 % within 2 s; notice that the rack wants {p ? `${p.peak_w.toFixed(0)} W` : "more than its budget"}.</li>
                <li>Set a cap just under budget and read it back.</li>
                <li>Stay under budget, then lift the cap when the load is normal.</li>
              </ul>
            </div>
            <div className="card">
              <div className="row" style={{ justifyContent: "space-between" }}><h3 className="h3">If the limiter ignores the cap</h3><Chip>second run</Chip></div>
              <p className="small muted" style={{ margin: "8px 0 0" }}>The BMC must record the failure and raise an escalation instead of pretending the cap worked.</p>
            </div>
          </div>
        </div>
      </Section>

      <Section eyebrow="The whole rack through one BMC" eyebrowTone="sca" title="A satellite restarts, and its leak hold still shows on the main BMC">
        <div className="grid g2">
          <StoryRun story="e24b-satellite-restart-and-holds" title={`Rack restart and holds (E24b · ${REPEATS.e24b.def})`} testid="rack-restart" limit={8}
            keep={/lists satellite|manager list|through the main BMC|killed|LeakDetectedCritical|answers on Redfish/}>
            <p className="small muted" style={{ margin: "8px 0 0" }}>Listed again in {REPEATS.e24b.window} across {REPEATS.e24b.def} (limit {REPEATS.e24b.limit}). Hardened image: {REPEATS.e24b.hard}.</p>
          </StoryRun>
          <div className="card" data-testid="rack-metrics">
            <div className="row" style={{ justifyContent: "space-between" }}><h3 className="h3">Monitoring page equals Redfish</h3><Chip kind="ok">E40b · {REPEATS.e40b.def}</Chip></div>
            <div className="grid g220" style={{ gap: 10, marginTop: 14 }}>
              <div className="card2"><div className="tiny faint">Redfish says</div><div style={{ fontSize: 28, fontWeight: 700 }}>{E40B.redfish}</div></div>
              <div className="card2"><div className="tiny faint">Monitoring page says</div><div style={{ fontSize: 28, fontWeight: 700 }}>{E40B.metrics}</div></div>
            </div>
            <p className="small muted" style={{ margin: "12px 0 0" }}>The metrics page was read like a monitoring tool reads it: {E40B.families} families, {E40B.numbers} numbers, bound to loopback. Difference {E40B.diff}, allowed {E40B.allowed}. Hardened image: {REPEATS.e40b.hard}.</p>
            <p className="tiny faint" style={{ margin: "8px 0 0" }}>From {E40B.source}; this run is not in the demo's replay set.</p>
          </div>
        </div>
      </Section>

      <div className="card section" style={{ marginTop: 40 }}>
        <div className="row" style={{ justifyContent: "space-between" }}><h3 className="h3">What this does not show</h3><Chip>limits</Chip></div>
        <ul className="small muted" style={{ margin: "10px 0 0", paddingLeft: 18 }}>
          <li>The backup BMC is a prototype of a backup-BMC design (not IBM's product); both BMCs are emulated.</li>
          <li>Rack power is a model of ours with fixed numbers, not a real power shelf.</li>
          <li>Energy (Wh) comparison: not done (DEVIATIONS 13).</li>
          <li>Rack restart (E24b) not run on the hardened image.</li>
        </ul>
      </div>
      <Source>the saved runs of e25-bmc-failover and e26-surge-capping (trace and power files); evidence/P09/final e24b and e40b bundles; {REPEATS.source}. Emulator, not real hardware.</Source>
    </div>
  );
}
