/** DataContract.tsx — the trace format the console plays (sentinel.trace/v1) and a validator that checks pasted events in the browser.
 *  Plain English: one file per run, every line traceable to the probe that saw it; paste lines and see what is missing.
 *  Links: design canvas board Data, orchestrator/schemas/trace-v1.json, docs/DEMO_SYSTEM.md, docs/adr/0054-console-from-canvas.md */
import { useMemo, useState } from "react";
import { api } from "../api";
import { Chip, PageHead, Section, Spinner } from "../ui/kit";

/** Fields of sentinel.trace/v1 (orchestrator/schemas/trace-v1.json). */
const FIELDS: [string, string, boolean, string][] = [
  ["schema", "const", true, "Always \"sentinel.trace/v1\"."],
  ["scenario_id", "string", true, "The story this run played, for example forged-part-refused."],
  ["run_id", "string", true, "One recorded run: start time plus story name."],
  ["seq", "integer", true, "Order of the event within the run, from 0."],
  ["t_ms", "integer", true, "Milliseconds since the run started. Never goes backwards within a run."],
  ["ts", "ISO 8601", true, "Wall-clock time on the host, with time zone."],
  ["plane", "enum", true, "core · signal · trust · shield · lifecycle · facility · scale · system · observe"],
  ["block_id", "string", true, "The block that produced the event, for example trust/attestation-verdict."],
  ["from · to", "string", true, "Node the hop leaves and the node it reaches."],
  ["kind", "enum", true, "send · process · decision · result · error"],
  ["title_plain", "string", true, "Short plain-English headline for the event."],
  ["result", "string", true, "What this step produced."],
  ["status", "enum", true, "ok · fail · skipped"],
  ["source", "object", true, "{ probe, ref }: which probe saw it (wire, dbus, journal, redfish, qmp, emulator, orchestrator, ssh) and where the raw record is in the bundle."],
  ["bytes_hex · fields", "string · array", false, "Raw wire bytes as hex, and decoded fields { name, value, byte_range: [first, last] or null }."],
  ["plain · analogy · detail_eng", "string", false, "Story-mode explanation, everyday analogy, and engineering detail."],
  ["correlation · evidence_id", "object · string", false, "Links across probes (MCTP tag, PLDM instance, CPER record, Redfish event, ledger index)."],
  ["sample", "boolean", false, "true only in UI fixtures; shows the SAMPLE watermark."],
];
const KINDS = ["send", "process", "decision", "result", "error"], STATUSES = ["ok", "fail", "skipped"];
const PLANES = ["core", "signal", "trust", "shield", "lifecycle", "facility", "scale", "system", "observe"];
const PROBES = ["wire", "dbus", "journal", "redfish", "qmp", "emulator", "orchestrator", "ssh"];
const TS = /^\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}(\.\d+)?(Z|[+-]\d{2}:\d{2})$/;
/** Made-up broken events to show the checks (marked sample). */
const BAD = [
  '{"schema":"sentinel.trace/v1","scenario_id":"demo","run_id":"demo-1","seq":0,"t_ms":10,"ts":"2026-10-20T23:26:43Z","plane":"signal","block_id":"signal/accelerator","from":"lane-a","to":"emu-gpu","kind":"transmit","title_plain":"Report leaves the device","result":"sent","status":"ok","source":{"probe":"wire","ref":"wire.jsonl:1"},"bytes_hex":"7e0107","fields":[{"name":"mctp.msg_type","value":"0x00","byte_range":[7,7]}],"sample":true}',
  '{"schema":"sentinel.trace/v1","scenario_id":"demo","run_id":"demo-1","seq":1,"t_ms":4,"plane":"radio","block_id":"signal/accelerator","from":"lane-a","kind":"send","title_plain":"Pieces cross the lane","result":"reassembled","status":"done","sample":true}',
].join("\n");

export interface Check { errors: string[]; warns: string[]; events: number; runs: number; scenarios: number }
/** Same rules as the JSON Schema, in plain words: lines or an array; required fields; enums; ISO time; probe; hex; byte ranges; seq and t_ms order. */
export function check(text: string): Check {
  const out: Check = { errors: [], warns: [], events: 0, runs: 0, scenarios: 0 };
  const t = text.trim();
  if (!t) return out;
  let events: unknown[] = [];
  if (t.startsWith("[")) {
    try { const a = JSON.parse(t); if (Array.isArray(a)) events = a; else out.errors.push("Top level must be an array of events, or one event per line."); }
    catch (e) { out.errors.push("Not valid JSON: " + (e as Error).message); }
  } else {
    t.split(/\n+/).forEach((line, i) => { if (!line.trim()) return; try { events.push(JSON.parse(line)); } catch { out.errors.push(`Line ${i + 1} is not valid JSON`); } });
  }
  const sc = new Set<string>(), rn = new Set<string>(), lastT: Record<string, number> = {}, lastSeq: Record<string, number> = {};
  events.forEach((raw, i) => {
    const ev = raw as Record<string, any>;
    const where = `Event ${i + 1}${ev && typeof ev.seq === "number" ? ` (seq ${ev.seq})` : ""}`;
    if (!ev || typeof ev !== "object") { out.errors.push(`${where}: not an object`); return; }
    if (ev.schema !== "sentinel.trace/v1") out.errors.push(`${where}: schema must be "sentinel.trace/v1"`);
    for (const k of ["scenario_id", "run_id", "block_id", "from", "to", "title_plain"]) if (typeof ev[k] !== "string" || !ev[k]) out.errors.push(`${where}: missing "${k}"`);
    if (typeof ev.result !== "string") out.errors.push(`${where}: missing "result"`);
    if (typeof ev.seq !== "number" || ev.seq < 0 || ev.seq % 1) out.errors.push(`${where}: seq must be a whole number of 0 or more`);
    if (typeof ev.t_ms !== "number" || ev.t_ms < 0 || ev.t_ms % 1) out.errors.push(`${where}: t_ms must be a whole number of 0 or more`);
    if (typeof ev.ts !== "string" || !TS.test(ev.ts)) out.errors.push(`${where}: ts must be an ISO 8601 time with a time zone`);
    if (!PLANES.includes(ev.plane)) out.errors.push(`${where}: plane "${ev.plane}" is not one of ${PLANES.join(", ")}`);
    if (!KINDS.includes(ev.kind)) out.errors.push(`${where}: kind "${ev.kind}" is not one of ${KINDS.join(", ")}`);
    if (!STATUSES.includes(ev.status)) out.errors.push(`${where}: status "${ev.status}" is not one of ${STATUSES.join(", ")}`);
    if (!ev.source || !PROBES.includes(ev.source.probe) || !ev.source.ref) out.errors.push(`${where}: source needs a probe (${PROBES.join(", ")}) and a ref`);
    if (ev.sample === true) out.warns.push(`${where}: marked "sample": true, so it would show the SAMPLE watermark`);
    let nb = 0;
    if (ev.bytes_hex) { if (!/^([0-9a-fA-F]{2})*$/.test(ev.bytes_hex)) out.errors.push(`${where}: bytes_hex must be hex pairs with no spaces`); else nb = ev.bytes_hex.length / 2; }
    for (const f of (ev.fields ?? []) as { name?: string; byte_range?: [number, number] | null }[]) {
      if (!f?.name) out.errors.push(`${where}: a field has no name`);
      if (f?.byte_range) { const [a, b] = f.byte_range; if (!(a <= b)) out.errors.push(`${where}: field "${f.name}" range is backwards`); else if (b >= nb) out.errors.push(`${where}: field "${f.name}" points at byte ${b} but only ${nb} bytes are present`); }
    }
    if (typeof ev.scenario_id === "string") sc.add(ev.scenario_id);
    if (typeof ev.run_id === "string") {
      rn.add(ev.run_id);
      if (typeof ev.t_ms === "number") { if (lastT[ev.run_id] !== undefined && ev.t_ms < lastT[ev.run_id]) out.errors.push(`${where}: t_ms goes backwards (${ev.t_ms} after ${lastT[ev.run_id]})`); lastT[ev.run_id] = ev.t_ms; }
      if (typeof ev.seq === "number") { if (lastSeq[ev.run_id] !== undefined && ev.seq <= lastSeq[ev.run_id]) out.errors.push(`${where}: seq goes backwards`); lastSeq[ev.run_id] = ev.seq; }
    }
  });
  out.events = events.length; out.runs = rn.size; out.scenarios = sc.size;
  if (!events.length && !out.errors.length) out.errors.push("No events found.");
  return out;
}

export default function DataContract() {
  const [text, setText] = useState("");
  const [busy, setBusy] = useState(false);
  const [loadErr, setLoadErr] = useState("");
  const r = useMemo(() => check(text), [text]);
  const empty = !text.trim();
  /** Three real events from the newest saved run that is not a sample fixture. */
  async function loadReal() {
    setBusy(true); setLoadErr("");
    try {
      const runs = (await api.runs()).filter((x) => /^\d{8}T/.test(x.run_id)).sort((a, b) => b.run_id.localeCompare(a.run_id));
      for (const run of runs.slice(0, 4)) {
        const ev = (await api.trace(run.run_id)).events.filter((e) => !e.sample);
        if (ev.length) { const pick = [ev.find((e) => e.bytes_hex), ...ev.filter((e) => e.kind === "decision").slice(0, 2)].filter(Boolean); setText((pick.length >= 2 ? pick : ev.slice(0, 3)).sort((a, b) => a!.seq - b!.seq).map((e) => JSON.stringify(e)).join("\n")); return; }
      }
      setLoadErr("No saved run with real events was found.");
    } catch (e) { setLoadErr(String(e)); } finally { setBusy(false); }
  }

  return (
    <div className="page">
      <PageHead eyebrow="Data contract" title="One file per run, every line" highlight="traceable." hl="sig"
        lede={<><b>What is this page for?</b> Every test run is saved as a plain text file, one event per line, always in the same format (<span className="mono">sentinel.trace/v1</span>). That is how this website replays a run, and it is also what another team could use to build their own dashboard or checker from our runs. This page lists the fields of that format and lets you paste events to check whether they follow it. It is for people who build on the data, not needed to follow the demo.</>} />

      <div className="grid g260" style={{ marginTop: 28 }}>
        {[["STEP 1", "Probes record a run", "Wire bytes, D-Bus, the journal, Redfish events and the emulator are captured, then turned into trace events and saved in a run bundle."],
          ["STEP 2", "The schema checks it", "A JSON Schema is checked in the tests and by sentinel validate-run. Try the same checks in the validator below."],
          ["STEP 3", "The console replays it", "The journey player, compare and evidence pages read the saved trace. Only test fixtures may carry \"sample\": true, and those show the SAMPLE watermark."]].map(([n, t, b], i) => (
          <div key={n} className={`card rise d${i + 1}`}><div className="mono faint" style={{ fontWeight: 600, letterSpacing: ".06em" }}>{n}</div><h3 className="h3" style={{ marginTop: 6 }}>{t}</h3><p className="small muted" style={{ margin: "6px 0 0" }}>{b}</p></div>
        ))}
      </div>

      <Section eyebrow="Event fields" title="One JSON object per line · 15 required">
        <div className="card" style={{ padding: 0, overflow: "hidden" }}>
          <div className="scrollx"><table style={{ minWidth: 640 }}>
            <thead><tr><th>Field</th><th>Type</th><th>Required</th><th>Meaning</th></tr></thead>
            <tbody>{FIELDS.map(([f, t, req, d]) => <tr key={f}><td className="mono" style={{ fontWeight: 600, whiteSpace: "nowrap" }}>{f}</td><td className="mono faint">{t}</td><td>{req ? <Chip kind="ok">yes</Chip> : <Chip>no</Chip>}</td><td className="small muted">{d}</td></tr>)}</tbody>
          </table></div>
        </div>
        <div className="grid g260" style={{ marginTop: 16 }}>
          <div className="card tight"><div className="row" style={{ gap: 6 }}>{KINDS.map((k) => <Chip key={k}>{k}</Chip>)}</div><p className="small muted" style={{ margin: "10px 0 0" }}><b>kind</b>: what the hop is. An <b>error</b> with status ok is a fault the system noticed (like a wet sensor), drawn in amber.</p></div>
          <div className="card tight"><div className="row" style={{ gap: 6 }}><Chip kind="ok">ok</Chip><Chip kind="bad">fail</Chip><Chip kind="planned">skipped</Chip></div><p className="small muted" style={{ margin: "10px 0 0" }}><b>status</b>: how the hop went. <b>fail</b> draws red; <b>skipped</b> draws a dashed path.</p></div>
          <div className="card tight"><div className="row" style={{ gap: 6 }}><Chip kind="built">built</Chip><Chip kind="prototype">prototype</Chip><Chip kind="planned">planned</Chip></div><p className="small muted" style={{ margin: "10px 0 0" }}><b>plane</b> and story status, shown on every block and story.</p></div>
        </div>
      </Section>

      <Section eyebrow="Validator" title="Paste some events" right={<span className="tiny faint">checks as you type · nothing leaves your browser</span>}>
        <div className="grid g2">
          <div className="card stack">
            <div className="row">
              <button className="btn sm primary" onClick={loadReal} disabled={busy} data-testid="dc-load">{busy ? <span className="spinner" style={{ borderTopColor: "#fff" }} /> : null}Load real events from the newest saved run</button>
              <button className="btn sm" onClick={() => setText(BAD)}>Load one with mistakes</button>
            </div>
            {loadErr && <div className="errbox">{loadErr}</div>}
            <label htmlFor="dc-in" className="small muted">Paste trace lines (one JSON event per line) or a JSON array of events</label>
            <textarea id="dc-in" value={text} onChange={(e) => setText(e.target.value)} spellCheck={false} data-testid="dc-text" style={{ minHeight: 300 }} />
          </div>
          <div className="card stack" aria-live="polite">
            <div className="row" style={{ gap: 10, flexWrap: "nowrap" }}>
              {busy ? <Spinner /> : <span className="dot" style={{ width: 14, height: 14, background: empty ? "var(--muteI)" : r.errors.length ? "var(--bad)" : "var(--ok)" }} />}
              <b data-testid="dc-result" style={{ color: empty ? "var(--ink2)" : r.errors.length ? "var(--badI)" : "var(--okI)" }}>
                {empty ? "Nothing pasted yet." : r.errors.length ? `${r.errors.length} problem(s) found` : `Ready to play: ${r.events} events`}
              </b>
            </div>
            {!empty && <div className="row small muted" style={{ gap: 14 }}><span>{r.scenarios} scenarios</span><span>{r.runs} runs</span><span>{r.events} events</span></div>}
            <div className="stack" style={{ gap: 6, maxHeight: 300, overflow: "auto" }}>
              {r.errors.slice(0, 20).map((x, i) => <div key={"e" + i} className="row small" style={{ flexWrap: "nowrap", alignItems: "flex-start", gap: 8 }}><Chip kind="bad">error</Chip><span style={{ overflowWrap: "anywhere" }}>{x}</span></div>)}
              {r.warns.slice(0, 10).map((x, i) => <div key={"w" + i} className="row small" style={{ flexWrap: "nowrap", alignItems: "flex-start", gap: 8 }}><Chip kind="warn">note</Chip><span style={{ overflowWrap: "anywhere" }}>{x}</span></div>)}
              {r.errors.length > 20 && <div className="tiny faint">…and {r.errors.length - 20} more</div>}
            </div>
            <div style={{ marginTop: "auto", paddingTop: 12, borderTop: "1px solid var(--line)" }}>
              <h3 className="h3" style={{ fontSize: 15 }}>Honesty rules the console enforces</h3>
              <ul className="small muted" style={{ margin: "8px 0 0", paddingLeft: 18, lineHeight: 1.6 }}>
                <li>Live runs show only events from real probes; made-up data is allowed only in UI fixtures and carries "sample": true.</li>
                <li>A replay is labelled as a replay of a saved run, never as live.</li>
                <li>Every block and story shows built, prototype or planned, and "emulated, not real hardware".</li>
                <li>Every event names its probe, so any line can be traced back to the raw record.</li>
              </ul>
            </div>
          </div>
        </div>
      </Section>
    </div>
  );
}
