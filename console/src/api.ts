import type { PowerDoc, ProofDoc, ThermalDoc, LedgerInfo, BlockInfo, Mode, NodeInfo, RunInfo, StoryInfo, TraceEvent } from "./types";

/** Replay-only build (make demo-static): same screens, but every answer is a saved JSON file next to the page. No server, no runs. */
export const STATIC = import.meta.env.VITE_STATIC === "1";
export const STATIC_NOTE = "replay of a saved emulator run, not real hardware";
const off = (what: string) => Promise.reject(new Error(`${what} is switched off: ${STATIC_NOTE}`));
const sj = <T>(path: string) => j<T>(`./data/${path}.json`);

async function j<T>(url: string, init?: RequestInit): Promise<T> {
  const r = await fetch(url, init);
  if (!r.ok) throw new Error(`${r.status} ${await r.text()}`);
  return r.json();
}
const liveApi = {
  blocks: () => j<BlockInfo[]>("/api/blocks"),
  nodes: () => j<Record<string, NodeInfo>>("/api/nodes"),
  stories: () => j<StoryInfo[]>("/api/stories"),
  storyText: (f: string) => j<{ yaml_text: string }>(`/api/stories/${f}`),
  soak: () => j<{ soak: Record<string, unknown> | null; footprint: Record<string, unknown> | null; footprint_s19?: Record<string, unknown> | null; idle_s19?: Record<string, unknown> | null; vex: Record<string, unknown> | null }>("/api/soak"),
  facts: () => j<Record<string, number>>("/api/facts"),
  proof: () => j<ProofDoc>("/api/proof"),
  runs: () => j<RunInfo[]>("/api/runs"),
  trace: (id: string) => j<{ events: TraceEvent[] }>(`/api/runs/${id}/trace`),
  thermal: (id: string) => j<ThermalDoc>(`/api/runs/${id}/thermal`),
  power: (id: string) => j<PowerDoc>(`/api/runs/${id}/power`),
  ledger: (id: string) => j<LedgerInfo>(`/api/runs/${id}/ledger`),
  verifyLedger: (id: string) => j<LedgerInfo>(`/api/runs/${id}/ledger/verify`, { method: "POST" }),
  raw: (id: string, name: string, ref: string) => j<Record<string, unknown>>(`/api/runs/${id}/raw/${name}?ref=${encodeURIComponent(ref)}`),
  validate: (yaml_text: string) => j<{ ok: boolean; error?: string; steps?: number }>("/api/validate", post({ yaml_text, vars: {} })),
  save: (name: string, yaml_text: string) => j<{ saved: string }>("/api/stories", post({ name, yaml_text })),
  startRun: (story: string, step = false) => j<{ run_id: string }>("/api/run", post({ story, vars: {}, step })),
  next: (runId: string) => j<{ ok: boolean }>(`/api/run/${runId}/next`, { method: "POST" }),
};
const staticApi: typeof liveApi = {
  blocks: () => sj("blocks"),
  nodes: () => sj("nodes"),
  stories: () => sj("stories"),
  storyText: (f) => sj(`stories/${f}`),
  soak: () => sj("soak"),
  facts: () => sj("facts"),
  proof: () => sj("proof"),
  runs: () => sj("runs"),
  trace: (id) => sj(`runs/${id}/trace`),
  thermal: (id) => sj(`runs/${id}/thermal`),
  power: (id) => sj(`runs/${id}/power`),
  ledger: (id) => sj(`runs/${id}/ledger`),
  verifyLedger: (id) => sj(`runs/${id}/ledger`),
  raw: () => off("The raw record drawer"),
  validate: async () => ({ ok: false, error: `Checking a story needs the server: ${STATIC_NOTE}` }),
  save: () => off("Saving a story"),
  startRun: () => off("Running a story"),
  next: () => off("Running a story"),
};
export const api = STATIC ? staticApi : liveApi;
const post = (body: unknown): RequestInit => ({ method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify(body) });

/** Same event stream for live and replay: the console cannot tell the difference except via `mode`. */
export interface Waiting { step: number; label: string }
export function openStream(mode: Mode, runId: string, onEvent: (e: TraceEvent) => void, onDone: (err: string | null) => void,
                           onWaiting?: (w: Waiting | null) => void): () => void {
  if (STATIC) return staticStream(mode, runId, onEvent, onDone);
  const proto = location.protocol === "https:" ? "wss" : "ws";
  const ws = new WebSocket(`${proto}://${location.host}/ws/${mode === "live" ? "run" : "replay"}/${runId}`);
  let finished = false, closing = false;
  const end = (err: string | null) => { if (finished) return; finished = true; onDone(err); };
  ws.onmessage = (m) => {
    const d = JSON.parse(m.data);
    if (d.type === "event") onEvent(d.event);
    else if (d.type === "waiting") onWaiting?.({ step: d.step, label: d.label });
    else if (d.type === "resumed") onWaiting?.(null);
    else if (d.type === "done") end(d.error);
    else if (d.type === "error") end(d.message);
  };
  ws.onerror = () => end("connection error");
  // P10: a connection that closes before "done" is a dropped run (the cloud bench may have gone to sleep), not a run that is still going
  ws.onclose = () => { if (!closing) end("connection lost: the bench closed the connection before the run finished"); };
  return () => { closing = true; ws.close(); };
}

/** Plays the saved trace at the same pace the server replay uses (50 ms per event). */
function staticStream(mode: Mode, runId: string, onEvent: (e: TraceEvent) => void, onDone: (err: string | null) => void): () => void {
  let stop = false;
  (async () => {
    if (mode === "live") { onDone(`Live runs are switched off: ${STATIC_NOTE}`); return; }
    const t = await staticApi.trace(runId);
    for (const e of t.events) { if (stop) return; onEvent(e); await new Promise((r) => setTimeout(r, 50)); }
    if (!stop) onDone(null);
  })().catch((e) => { if (!stop) onDone(String(e)); });
  return () => { stop = true; };
}
