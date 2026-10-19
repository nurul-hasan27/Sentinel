import { useEffect, useState } from "react";
import { api } from "../api";
import type { RunInfo, TraceEvent } from "../types";

export default function Evidence({ runId }: { runId?: string }) {
  const [runs, setRuns] = useState<RunInfo[]>([]);
  const [events, setEvents] = useState<TraceEvent[]>([]);
  useEffect(() => { api.runs().then(setRuns).catch(() => {}); }, []);
  useEffect(() => { if (runId) api.trace(runId).then((t) => setEvents(t.events)).catch(() => setEvents([])); }, [runId]);
  const probes = events.reduce<Record<string, number>>((m, e) => { m[e.source.probe] = (m[e.source.probe] ?? 0) + 1; return m; }, {});
  const fail = events.filter((e) => e.status === "fail").length;
  return (
    <>
      <h1>Evidence</h1>
      {!runId && <><p>Pick a recorded run.</p><ul data-testid="evidence-runs">{runs.map((r) => <li key={r.run_id}><a href={`#/evidence/${r.run_id}`}>{r.run_id}</a> {r.ok ? "✓" : "✗"}</li>)}</ul></>}
      {runId && (
        <div className="card" data-testid="evidence-summary">
          <p className="mono">{runId}</p>
          <p><span className={`badge ${fail ? "fail" : "ok"}`}>{fail ? `${fail} FAILED HOP(S)` : "ALL HOPS OK"}</span> · {events.length} events</p>
          <h2>Where every event came from</h2>
          <table><tbody>{Object.entries(probes).map(([p, n]) => <tr key={p}><td className="mono">{p}</td><td>{n}</td></tr>)}</tbody></table>
          <p><a href={`#/run/replay/${runId}`}>Replay this run</a></p>
        </div>
      )}
    </>
  );
}
