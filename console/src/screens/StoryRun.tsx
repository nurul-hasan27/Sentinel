import { useEffect, useState } from "react";
import { api } from "../api";
import type { TraceEvent } from "../types";

/** Shows the newest saved run of one story: key events in order, from the trace file only. Shared by the Peer, TPM, Hold-release and Rack screens. */
export interface Found { runId: string; ok: boolean; events: TraceEvent[] }

export async function newestRun(story: string, given?: string): Promise<Found | "none"> {
  const runs = (await api.runs()).filter((r) => (given ? r.run_id === given : r.story === story));
  for (const r of runs) {
    const t = await api.trace(r.run_id).catch(() => null);
    if (t && t.events.length) return { runId: r.run_id, ok: r.ok, events: t.events };
  }
  return "none";
}

export function useNewest(story: string, given?: string) {
  const [f, setF] = useState<Found | "none" | null>(null);
  useEffect(() => { newestRun(story, given).then(setF).catch(() => setF("none")); }, [story, given]);
  return f;
}

export default function StoryRun({ story, runId, title, keep, testid }: { story: string; runId?: string; title: string; keep?: RegExp; testid: string }) {
  const f = useNewest(story, runId);
  return (
    <section className="card" data-testid={testid}>
      <h2>{title}</h2>
      {f === null ? <p>Loading…</p> : f === "none" ? <p data-testid={testid + "-missing"}>No saved run of <span className="mono">{story}</span> yet. Run it, then reload.</p> : (
        <>
          <p className="mono">{f.runId} · <span className={f.ok ? "okc" : "err"}>{f.ok ? "PASSED" : "FAILED"}</span> · replay of a saved run</p>
          <ol>{f.events.filter((e) => e.kind !== "process" && (!keep || keep.test(e.title_plain))).slice(0, 60).map((e) => (
            <li key={e.seq} className={e.status === "fail" ? "err" : ""}>{e.title_plain}{e.result ? <span style={{ color: "var(--ink3)" }}> · {e.result}</span> : null}</li>))}</ol>
        </>)}
    </section>
  );
}
