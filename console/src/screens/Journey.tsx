import { useEffect, useMemo, useRef, useState } from "react";
import { Background, Controls, MarkerType, ReactFlow, type Edge, type Node } from "@xyflow/react";
import "@xyflow/react/dist/style.css";
import { api, openStream, type Waiting } from "../api";
import type { Mode, NodeInfo, Plane, TraceEvent } from "../types";

const RAW: Record<string, string> = { emulator: "serial.jsonl", journal: "journal.jsonl", dbus: "dbus.jsonl", redfish: "redfish.jsonl", qmp: "qmp.jsonl" };
const colour = (p: Plane) => `var(--p-${p})`;
const WHERE_X: Record<string, number> = { host: 0, external: 0, bmc: 380 };

const PALETTE = ["#0a6fd6", "#6d4fe8", "#e89d01", "#22b573", "#e03a22", "#0b8aa6", "#946450"];

/** Raw bytes with each decoded field's byte range coloured, plus the field table. Hover/click a field to emphasise its bytes. */
function BytesView({ hex, fields }: { hex: string; fields: NonNullable<TraceEvent["fields"]> }) {
  const [sel, setSel] = useState<number | null>(null);
  const bytes = hex.match(/.{2}/g) ?? [];
  const owner: (number | null)[] = bytes.map(() => null);
  fields.forEach((f, i) => { if (f.byte_range) for (let k = f.byte_range[0]; k <= f.byte_range[1] && k < bytes.length; k++) owner[k] = i; });
  return (
    <div data-testid="bytes-view" style={{ marginTop: 12 }}>
      <dt>Raw bytes → decoded fields</dt>
      <pre data-testid="hex-dump" style={{ whiteSpace: "pre-wrap", lineHeight: 1.7 }}>
        {bytes.map((b, k) => {
          const o = owner[k];
          const on = o !== null && (sel === null || sel === o);
          return <span key={k} style={{ background: o !== null ? PALETTE[o % PALETTE.length] + (on ? "55" : "18") : "transparent", borderRadius: 3, padding: "0 1px" }}>{b} </span>;
        })}
      </pre>
      <table data-testid="field-table"><tbody>
        {fields.map((f, i) => (
          <tr key={i} onClick={() => setSel(sel === i ? null : i)} style={{ cursor: "pointer", fontWeight: sel === i ? 700 : 400 }}>
            <td><span className="dot" style={{ background: PALETTE[i % PALETTE.length] }} /></td>
            <td className="mono">{f.name}</td><td>{String(f.value)}</td>
            <td className="mono">{f.byte_range ? (f.byte_range[0] === f.byte_range[1] ? `byte ${f.byte_range[0]}` : `bytes ${f.byte_range[0]}–${f.byte_range[1]}`) : "—"}</td>
          </tr>
        ))}
      </tbody></table>
    </div>
  );
}

const GRADE_WORDS = ["0 · dry / normal", "1 · warning", "2 · critical"];
const GRADE_COLOURS = ["var(--ok)", "var(--warn)", "var(--bad)"];

/** The Coordinator's graded responses, assembled from the trace: every grade in order, each with the steps that followed it. */
function GradePanel({ events }: { events: TraceEvent[] }) {
  const idx = events.map((e, i) => (/^Coordinator graded it (\d)/.test(e.title_plain) ? i : -1)).filter((i) => i >= 0);
  if (!idx.length) return null;
  return (
    <div data-testid="grade-panel" style={{ margin: "8px 0" }}>
      {idx.map((start, k) => {
        const end = k + 1 < idx.length ? idx[k + 1] : events.length;
        const g = Number(/graded it (\d)/.exec(events[start].title_plain)![1]);
        const steps = events.filter((e, i) => i > start && i < end && e.plane === "facility" && /^(Step |Hold |A safety step)/.test(e.title_plain));
        return (
          <div key={start} className="card" data-testid="grade-card" style={{ marginBottom: 6, borderLeft: `6px solid ${GRADE_COLOURS[g] ?? "var(--ink3)"}` }}>
            <b>Response grade {GRADE_WORDS[g] ?? g}</b> <span style={{ color: "var(--ink3)" }}>· {events[start].title_plain.replace(/^Coordinator graded it \d: /, "")}</span>
            <ol style={{ margin: "6px 0 0 18px" }}>
              {steps.map((e) => <li key={e.seq} data-testid="grade-step" className={e.status === "fail" ? "err" : ""}>{e.title_plain}</li>)}
            </ol>
          </div>
        );
      })}
      <div style={{ color: "var(--ink3)", fontSize: 12 }}>Cooling unit = simulator · power-off is a request, its effect on the emulated host is not claimed · emulated, not real hardware</div>
    </div>
  );
}

export default function Journey({ mode, runId }: { mode: Mode; runId: string }) {
  const [events, setEvents] = useState<TraceEvent[]>([]);
  const [done, setDone] = useState<string | null | undefined>(undefined);
  const [nodes, setNodes] = useState<Record<string, NodeInfo>>({});
  const [sel, setSel] = useState<number | null>(null);
  const [eng, setEng] = useState(false);
  const [raw, setRaw] = useState<unknown>(null);
  const [waiting, setWaiting] = useState<Waiting | null>(null);
  const bottom = useRef<HTMLDivElement>(null);

  useEffect(() => { api.nodes().then(setNodes).catch(() => {}); }, []);
  useEffect(() => {
    const buf: TraceEvent[] = [];
    const close = openStream(mode, runId, (e) => { buf.push(e); setEvents([...buf]); }, (err) => setDone(err), setWaiting);
    return close;
  }, [mode, runId]);
  useEffect(() => { bottom.current?.scrollIntoView({ block: "nearest" }); }, [events.length]);

  const cur = sel !== null ? events[sel] : events[events.length - 1];
  const { rfNodes, rfEdges } = useMemo(() => {
    const seen: string[] = [];
    const edgeSet = new Map<string, number>();
    events.forEach((e, i) => {
      for (const n of [e.from, e.to]) if (!seen.includes(n)) seen.push(n);
      if (e.from !== e.to) edgeSet.set(`${e.from}>${e.to}`, i);
    });
    const colY: Record<number, number> = { 0: 0, 380: 0 };
    const rfNodes: Node[] = seen.map((id) => {
      const info = nodes[id];
      const x = WHERE_X[info?.where ?? "bmc"] ?? 380;
      const y = colY[x]; colY[x] += 90;
      const active = cur && (cur.from === id || cur.to === id);
      return { id, position: { x, y }, data: { label: info?.label ?? id },
        style: { border: `2px solid ${info ? colour(info.plane) : "var(--line2)"}`, borderRadius: 10, background: active ? "var(--card2)" : "var(--card)",
                 color: "var(--ink)", fontSize: 12, width: 190, boxShadow: active ? "0 0 0 3px var(--warn)" : "none" } };
    });
    const rfEdges: Edge[] = [...edgeSet.entries()].map(([k, i]) => {
      const [s, t] = k.split(">");
      return { id: k, source: s, target: t, animated: events[i] === cur, markerEnd: { type: MarkerType.ArrowClosed },
               style: { stroke: events[i].status === "fail" ? "var(--bad)" : "var(--ink3)" } };
    });
    return { rfNodes, rfEdges };
  }, [events, nodes, cur]);

  async function openDrawer(e: TraceEvent) {
    const file = RAW[e.source.probe];
    if (!file) { setRaw({ note: "Orchestrator step marker: describes what the runner did, not data from the BMC." }); return; }
    try { setRaw(await api.raw(runId, file, e.source.ref)); } catch (x) { setRaw({ error: String(x) }); }
  }

  return (
    <>
      <div className="row">
        <span className={`badge ${mode}`} data-testid="mode-badge">{mode === "live" ? "LIVE" : "REPLAY"}</span>
        <span className="mono" data-testid="run-id">{runId}</span>
        {done === undefined ? <span>running…</span> : done ? <span className="err" data-testid="stream-error">{done}</span> : <span className="okc" data-testid="stream-state">finished</span>}
        <a href={`#/evidence/${runId}`}>Evidence</a>
        <button onClick={() => setEng(!eng)} data-testid="toggle-eng">{eng ? "Plain" : "Engineering"}</button>
        {waiting && <button className="primary" onClick={() => api.next(runId)} data-testid="next-step">Next step ({waiting.step}: {waiting.label})</button>}
      </div>
      <GradePanel events={events} />
      <div className="journey">
        <div>
          <div className="flow" data-testid="flow"><ReactFlow key={rfNodes.length} nodes={rfNodes} edges={rfEdges} fitView nodesDraggable={false}><Background /><Controls showInteractive={false} /></ReactFlow></div>
          <div className="hops card" data-testid="hops">
            {events.map((e, i) => (
              <div key={e.seq} className={`hop ${cur === e ? "sel" : ""}`} onClick={() => { setSel(i); setRaw(null); }} data-testid="hop">
                <span className="t" title={e.source_time_us ? `BMC clock ${new Date(e.source_time_us / 1000).toISOString().slice(11, 23)} (probes batch differently, so this can differ from arrival order)` : "orchestrator clock"}>{e.t_ms} ms{e.source_time_us ? <span data-testid="bmc-time" style={{ color: "var(--ink3)" }}> · BMC {new Date(e.source_time_us / 1000).toISOString().slice(14, 23)}</span> : null}</span>
                <span className="dot" style={{ background: e.status === "fail" ? "var(--bad)" : colour(e.plane) }} />
                <span>{e.title_plain} <span style={{ color: "var(--ink3)" }}>· {e.source.probe}</span></span>
              </div>
            ))}
            <div ref={bottom} />
          </div>
        </div>
        <aside className="card detail" data-testid="detail">
          {!cur ? <p>Waiting for the first event…</p> : (
            <dl>
              <dt>What is happening</dt><dd><b>{cur.title_plain}</b><br />{cur.plain ?? cur.result}</dd>
              {cur.analogy && <><dt>Like</dt><dd className="analogy">“{cur.analogy}”</dd></>}
              <dt>Path</dt><dd className="mono">{cur.from} → {cur.to} · {cur.kind} · {cur.status}</dd>
              {eng && <><dt>Engineering detail</dt><dd className="mono">{cur.detail_eng ?? "—"}</dd><dt>Result</dt><dd className="mono">{cur.result}</dd></>}
              {cur.sample && <dd className="err">SAMPLE DATA</dd>}
              <dt>Where this came from</dt>
              <dd><span className="mono">{cur.source.probe} @ {cur.source.ref}</span><br /><button onClick={() => openDrawer(cur)} data-testid="open-source">Show raw record</button></dd>
            </dl>
          )}
          {cur?.bytes_hex && cur.fields && <BytesView hex={cur.bytes_hex} fields={cur.fields} />}
          {raw !== null && <pre data-testid="source-drawer">{JSON.stringify(raw, null, 2)}</pre>}
        </aside>
      </div>
      {events.some((e) => e.sample) && <div className="sample-mark" data-testid="sample-watermark">SAMPLE</div>}
    </>
  );
}
