import { useEffect, useMemo, useRef, useState } from "react";
import { Background, Controls, MarkerType, ReactFlow, type Edge, type Node } from "@xyflow/react";
import "@xyflow/react/dist/style.css";
import { api, openStream, type Waiting } from "../api";
import type { Mode, NodeInfo, Plane, TraceEvent } from "../types";

const RAW: Record<string, string> = { emulator: "serial.jsonl", journal: "journal.jsonl", dbus: "dbus.jsonl", redfish: "redfish.jsonl", qmp: "qmp.jsonl" };
const colour = (p: Plane) => `var(--p-${p})`;
const WHERE_X: Record<string, number> = { host: 0, external: 0, bmc: 380 };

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
      <div className="journey">
        <div>
          <div className="flow" data-testid="flow"><ReactFlow key={rfNodes.length} nodes={rfNodes} edges={rfEdges} fitView nodesDraggable={false}><Background /><Controls showInteractive={false} /></ReactFlow></div>
          <div className="hops card" data-testid="hops">
            {events.map((e, i) => (
              <div key={e.seq} className={`hop ${cur === e ? "sel" : ""}`} onClick={() => { setSel(i); setRaw(null); }} data-testid="hop">
                <span className="t">{e.t_ms} ms</span>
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
          {raw !== null && <pre data-testid="source-drawer">{JSON.stringify(raw, null, 2)}</pre>}
        </aside>
      </div>
      {events.some((e) => e.sample) && <div className="sample-mark" data-testid="sample-watermark">SAMPLE</div>}
    </>
  );
}
