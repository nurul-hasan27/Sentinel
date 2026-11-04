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
export interface StoryInfo { file: string; story: string; title: string; audience_note?: string; vars: Record<string, unknown>; steps: number; uses?: string[] }
export interface RunInfo { run_id: string; story: string; ok: boolean; date: string; image_label?: string }
export interface NodeInfo { label: string; plane: Plane; where: "bmc" | "host" | "external"; icon: string }
export type Mode = "live" | "replay";

export interface LedgerInfo { checked_at?: string; file_sha256?: string; witness_used?: boolean; ok: boolean; summary: string; first_bad_index: number | null; reason: string | null;
  entries: { index: number | null; type: string; ts?: string; hash: string; prev: string; body: Record<string, unknown> }[] }

export interface LedgerVerified extends LedgerInfo { checked_at: string; file_sha256: string; witness_used: boolean }

/** The model rack's temperature curve kept with a run (P07a, H1): [model time s, temperature C, effective fan duty %]. A MODEL, not hardware. */
export interface ThermalDoc {
  model: boolean; label: string; limit_c: number; start_c: number; samples: [number, number, number][];
  marks: { restart_s?: number; back_s?: number; prepared_s?: number }; alarms: { alarm: string; after_s: number; t: number; temp_c: number }[];
  host_tripped: boolean; max_temp_c: number; board_on_bmc_loss: string;
}

/** Saved hardware-kit results and CVE triage rows (evidence/P09), from /api/proof. */
export interface HwkitStep { step: string; ok: boolean; status: string | null; [k: string]: unknown }
export interface ProofDoc {
  hwkit: Record<string, { result: { kind: string; targets: string[]; hardware_claim: unknown; steps: Record<string, { step: string; ok: boolean; status: string | null }> }; steps: Record<string, HwkitStep> }>;
  vex_rows: { id: string; component: string; cvss: string; status: string; justification: string; reason: string; evidence: string }[] | null;
}

export interface PowerDoc {
  model: boolean; label: string; budget_w: number; samples: [number, number, number, number][]; // t, power W, demand W, cap W (-1 = none)
  marks: { surge_s?: number; cap_set_s?: number | null }; peak_w: number; first_over_s: number | null; under_after_s: number | null; cap_w: number | null;
}
