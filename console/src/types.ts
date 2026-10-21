export type Plane = "core" | "signal" | "trust" | "shield" | "lifecycle" | "facility" | "scale" | "system" | "observe";
export interface TraceEvent {
  schema: string; scenario_id: string; run_id: string; seq: number; t_ms: number; ts: string;
  plane: Plane; block_id: string; from: string; to: string; kind: "send" | "process" | "decision" | "result" | "error";
  title_plain: string; result: string; status: "ok" | "fail" | "skipped";
  source: { probe: string; ref: string }; source_time_us?: number;
  detail_eng?: string; plain?: string; analogy?: string; component?: string; sample?: boolean;
  bytes_hex?: string; fields?: { name: string; value: unknown; byte_range: [number, number] | null }[];
  correlation?: Record<string, unknown>; metrics?: Record<string, unknown>;
}
export interface BlockInfo {
  id: string; plane: Plane; kind: string; status: "built" | "prototype" | "planned"; title_plain: string; summary_plain: string;
  analogy: string; summary_eng: string; requires: string[]; provides: string[];
  params: Record<string, { type: string; enum?: string[]; default: unknown; minimum?: number }>;
}
export interface StoryInfo { file: string; story: string; title: string; audience_note?: string; vars: Record<string, unknown>; steps: number }
export interface RunInfo { run_id: string; story: string; ok: boolean; date: string }
export interface NodeInfo { label: string; plane: Plane; where: "bmc" | "host" | "external"; icon: string }
export type Mode = "live" | "replay";

export interface LedgerInfo { checked_at?: string; file_sha256?: string; witness_used?: boolean; ok: boolean; summary: string; first_bad_index: number | null; reason: string | null;
  entries: { index: number | null; type: string; ts?: string; hash: string; prev: string; body: Record<string, unknown> }[] }

export interface LedgerVerified extends LedgerInfo { checked_at: string; file_sha256: string; witness_used: boolean }
