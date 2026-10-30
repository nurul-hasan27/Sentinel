import { useEffect, useState } from "react";
import { api } from "../api";
import type { PowerDoc, TraceEvent } from "../types";
import PowerChart from "./PowerChart";
import StoryRun from "./StoryRun";

/** "Rack": the backup-BMC failover (what happened, step by step, from the recorded run) and the power surge (the model's own curve). EMULATED BMCs, MODEL power. */
type Load<T> = T | "none" | null;

async function newest<T>(story: string, given: string | undefined, fetchOne: (id: string) => Promise<T | null>): Promise<Load<{ runId: string; v: T }>> {
  const ids = given ? [given] : (await api.runs()).filter((r) => r.story === story).map((r) => r.run_id);
  for (const id of ids) { const v = await fetchOne(id).catch(() => null); if (v) return { runId: id, v }; }
  return "none";
}

export default function Rack({ failoverRun, powerRun }: { failoverRun?: string; powerRun?: string }) {
  const [fo, setFo] = useState<Load<{ runId: string; v: TraceEvent[] }>>(null);
  const [pw, setPw] = useState<Load<{ runId: string; v: PowerDoc }>>(null);
  useEffect(() => {
    newest("e25-bmc-failover", failoverRun, async (id) => { const t = await api.trace(id); const ev = t.events.filter((e) => e.block_id?.startsWith("scale/") && e.plane === "scale"); return ev.length ? ev : null; }).then(setFo).catch(() => setFo("none"));
    newest("e26-surge-capping", powerRun, (id) => api.power(id)).then(setPw).catch(() => setPw("none"));
  }, [failoverRun, powerRun]);
  const key = (e: TraceEvent) => /took over|in charge after|holds are|stepped down|pair is formed|answered the leak|killed|paused/.test(e.title_plain);
  return (
    <>
      <h1>Rack: a backup BMC and a power surge</h1>
      <p>Two emulated BMCs work as a pair; when the one in charge dies, its partner takes over and keeps the safety hold. Separately, a model rack's power surges past its budget and the BMC caps it.
        <strong> Prototype of a backup-BMC design (not IBM's product); emulated BMCs; power is a model with fixed numbers.</strong></p>
      <div style={{ display: "grid", gridTemplateColumns: "1fr 1fr", gap: 16 }}>
        <section className="card" data-testid="rack-failover">
          <h2>Failover of the BMC in charge</h2>
          {fo === null ? <p>Loading…</p> : fo === "none" ? <p data-testid="rack-failover-missing">No recorded failover run yet.</p> : (
            <>
              <p className="mono">{fo.runId}</p>
              <ol>{fo.v.filter(key).map((e) => <li key={e.seq} className={e.status === "fail" && !/killed|paused/.test(e.title_plain) ? "err" : ""}>{e.title_plain} <span style={{ color: "var(--ink3)" }}>· {e.result}</span></li>)}</ol>
            </>)}
        </section>
        <section className="card" data-testid="rack-power">
          <h2>Power surge and cap</h2>
          {pw === null ? <p>Loading…</p> : pw === "none" ? <p data-testid="rack-power-missing">No recorded power run yet.</p> : (<><p className="mono">{pw.runId}</p><PowerChart doc={pw.v} /></>)}
        </section>
      </div>
      <div style={{ display: "grid", gridTemplateColumns: "1fr 1fr", gap: 16, marginTop: 16 }}>
        <StoryRun story="e24b-satellite-restart-and-holds" title="A rack BMC restarts and its holds are read (E24b)" testid="rack-restart" />
        <StoryRun story="e40b-metrics-vs-redfish" title="Power: monitoring page equals Redfish (E40b)" testid="rack-metrics" />
      </div>
    </>
  );
}
