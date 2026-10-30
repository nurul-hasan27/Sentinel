import type { PowerDoc, ThermalDoc, LedgerInfo, BlockInfo, Mode, NodeInfo, RunInfo, StoryInfo, TraceEvent } from "./types";

async function j<T>(url: string, init?: RequestInit): Promise<T> {
  const r = await fetch(url, init);
  if (!r.ok) throw new Error(`${r.status} ${await r.text()}`);
  return r.json();
}
export const api = {
  blocks: () => j<BlockInfo[]>("/api/blocks"),
  nodes: () => j<Record<string, NodeInfo>>("/api/nodes"),
  stories: () => j<StoryInfo[]>("/api/stories"),
  storyText: (f: string) => j<{ yaml_text: string }>(`/api/stories/${f}`),
  soak: () => j<{ soak: Record<string, unknown> | null; footprint: Record<string, unknown> | null; vex: Record<string, unknown> | null }>("/api/soak"),
  facts: () => j<Record<string, number>>("/api/facts"),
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
const post = (body: unknown): RequestInit => ({ method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify(body) });

/** Same event stream for live and replay: the console cannot tell the difference except via `mode`. */
export interface Waiting { step: number; label: string }
export function openStream(mode: Mode, runId: string, onEvent: (e: TraceEvent) => void, onDone: (err: string | null) => void,
                           onWaiting?: (w: Waiting | null) => void): () => void {
  const proto = location.protocol === "https:" ? "wss" : "ws";
  const ws = new WebSocket(`${proto}://${location.host}/ws/${mode === "live" ? "run" : "replay"}/${runId}`);
  ws.onmessage = (m) => {
    const d = JSON.parse(m.data);
    if (d.type === "event") onEvent(d.event);
    else if (d.type === "waiting") onWaiting?.({ step: d.step, label: d.label });
    else if (d.type === "resumed") onWaiting?.(null);
    else if (d.type === "done") onDone(d.error);
    else if (d.type === "error") onDone(d.message);
  };
  ws.onerror = () => onDone("connection error");
  return () => ws.close();
}
