import { useEffect, useState } from "react";
import { api } from "../api";
import type { LedgerInfo, RunInfo, TraceEvent } from "../types";

export default function Evidence({ runId }: { runId?: string }) {
  const [runs, setRuns] = useState<RunInfo[]>([]);
  const [events, setEvents] = useState<TraceEvent[]>([]);
  useEffect(() => { api.runs().then(setRuns).catch(() => {}); }, []);
  useEffect(() => { if (runId) api.trace(runId).then((t) => setEvents(t.events)).catch(() => setEvents([])); }, [runId]);
  const [ledger, setLedger] = useState<LedgerInfo | null>(null);
  useEffect(() => { setLedger(null); if (runId) api.ledger(runId).then(setLedger).catch(() => setLedger(null)); }, [runId]);
  const [checked, setChecked] = useState<LedgerInfo | null>(null);
  useEffect(() => { setChecked(null); }, [runId]);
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
          {ledger && (
            <div data-testid="ledger">
              <h2>Evidence ledger</h2>
              <p><span className={`badge ${ledger.ok ? "ok" : "fail"}`} data-testid="ledger-status">{ledger.ok ? "LEDGER VERIFIED" : `TAMPERING AT ENTRY ${ledger.first_bad_index}`}</span> {ledger.summary}</p>
              <p><button data-testid="ledger-verify" onClick={() => runId && api.verifyLedger(runId).then(setChecked).catch(() => {})}>Verify now</button>
                {checked && <span data-testid="ledger-verify-result" className={`badge ${checked.ok ? "ok" : "fail"}`}> {checked.ok ? "VERIFIED" : `BROKEN AT ENTRY ${checked.first_bad_index}`} at {checked.checked_at} · file sha256 {checked.file_sha256?.slice(0, 12)}… · {checked.witness_used ? "witness used" : "no witness"}</span>}</p>
              <table><thead><tr><th>#</th><th>type</th><th>hash</th><th>previous</th></tr></thead><tbody>
                {ledger.entries.map((e, i) => (
                  <tr key={i} data-testid={`ledger-row-${e.index}`} style={e.index === ledger.first_bad_index && !ledger.ok ? { background: "#fdd" } : undefined}>
                    <td>{e.index}</td><td>{e.type}</td><td className="mono">{e.hash}</td><td className="mono">{e.prev}</td></tr>))}
              </tbody></table>
              <p className="muted">Checked by an independent program on this computer. Software signing key; emulated, not real hardware.</p>
            </div>)}
          <p><a href={`#/run/replay/${runId}`}>Replay this run</a></p>
        </div>
      )}
    </>
  );
}
