/** status.ts — is the cloud bench awake? (P10)
 *  Plain English: asks the cloud bench "are you there?" and turns every possible answer, including no answer at all, into one clear state with a
 *  plain sentence and an engineering sentence. A browser cannot tell "the VM is asleep" from "the network is blocked", so both read "sleeping or
 *  unreachable". Nothing here starts or stops the cloud machine.
 *  Links: orchestrator/sentinel/server.py (/api/health), docs/DEMO-LIVE-SERVER.md, docs/adr/0058-status-page-without-cloud-credentials.md */
import { STATIC } from "../api";

export type BenchState = "checking" | "online" | "booting" | "sleeping" | "error" | "unconfigured";

export interface Health { ok: boolean; bench: string; busy: boolean; up_s: number; image: string | null; git: string | null }
export interface Probe {
  state: BenchState; at: number; rtt_ms?: number; http?: number; health?: Health;
  detail: string;       // engineering sentence: what exactly was seen
  since?: string;       // from status.json when the owner published it
}

/** Where the cloud bench lives. In the replay site it is set at build time (VITE_BENCH_URL); in the live console it is the same host. */
export const BENCH_URL: string = ((import.meta.env.VITE_BENCH_URL as string | undefined) ?? (STATIC ? "" : "")).replace(/\/$/, "");
export const STATUS_JSON: string = (import.meta.env.VITE_STATUS_URL as string | undefined) ?? "";

export const COPY: Record<BenchState, { chip: "ok" | "warn" | "bad" | "blue" | "emu"; title: string; plain: string; next: string }> = {
  checking: { chip: "blue", title: "Checking the cloud bench…", plain: "Asking the cloud machine whether it is awake.", next: "This takes a few seconds." },
  online: { chip: "ok", title: "Cloud bench is awake", plain: "The emulator can run a story for you right now.", next: "Pick a story and press Run live." },
  booting: { chip: "warn", title: "Cloud bench is waking up", plain: "The machine is on, but the console on it is not ready yet.", next: "Wait a minute and check again." },
  sleeping: { chip: "warn", title: "Cloud bench is sleeping (or unreachable)", plain: "The cloud machine is switched off to save money, or the network is blocking us. Live runs are not possible right now.",
    next: "You can watch the saved replays instead. They are real recordings of the emulator." },
  error: { chip: "bad", title: "Cloud bench answered, but something is wrong", plain: "The machine is awake but did not give a normal answer.", next: "Try again later; the saved replays still work." },
  unconfigured: { chip: "emu", title: "Live runs are switched off on this site", plain: "This site is free to host, so it has no cloud machine behind it. Every replay here is a real recording of the emulated BMC.", next: "Watch the saved replays. To run stories live yourself, download the image and follow docs/RUN-ANYWHERE.md in the GitHub repository." },
};

/** Turns one health request into a Probe. `fetchImpl` and `now` are parameters so tests can drive every case. */
export async function probeBench(base: string, timeoutMs = 6000, fetchImpl: typeof fetch = fetch.bind(globalThis), now: () => number = Date.now): Promise<Probe> {
  if (STATIC && !base) return { state: "unconfigured", at: now(), detail: "no bench address was set when this site was built (VITE_BENCH_URL)" };
  const t0 = now(), ctl = new AbortController(), timer = setTimeout(() => ctl.abort(), timeoutMs);
  const since = await readStatusFile(fetchImpl, timeoutMs);
  try {
    const r = await fetchImpl(`${base}/api/health`, { cache: "no-store", signal: ctl.signal });
    const rtt = now() - t0;
    if (r.status === 502 || r.status === 503 || r.status === 504) return { state: "booting", at: now(), rtt_ms: rtt, http: r.status, detail: `HTTP ${r.status} from the web server in front of the console`, since };
    if (!r.ok) return { state: "error", at: now(), rtt_ms: rtt, http: r.status, detail: `HTTP ${r.status} from /api/health`, since };
    let j: Health | undefined;
    try { j = await r.json(); } catch { /* not JSON */ }
    if (!j || j.ok !== true || j.bench !== "online") return { state: "error", at: now(), rtt_ms: rtt, http: r.status, detail: "/api/health answered, but not with the expected JSON", since };
    return { state: "online", at: now(), rtt_ms: rtt, http: r.status, health: j, detail: `/api/health ok in ${rtt} ms`, since };
  } catch (e) {
    const timedOut = ctl.signal.aborted;
    return { state: "sleeping", at: now(), detail: timedOut ? `no answer within ${Math.round(timeoutMs / 1000)} s` : `connection failed (${(e as Error).message || "network error"})`, since };
  } finally { clearTimeout(timer); }
}

/** Optional: the owner can publish status.json ({"state":"sleeping","since":"2026-11-03T18:00Z"}); only its `since` text is used, as a hint. */
async function readStatusFile(fetchImpl: typeof fetch, timeoutMs: number): Promise<string | undefined> {
  if (!STATUS_JSON) return undefined;
  try {
    const r = await fetchImpl(STATUS_JSON, { cache: "no-store", signal: AbortSignal.timeout(Math.min(timeoutMs, 3000)) });
    if (!r.ok) return undefined;
    const j = await r.json();
    return typeof j.since === "string" ? j.since : undefined;
  } catch { return undefined; }
}

/** Plain meaning of an error when starting a live run (what the server or network said). */
export function runErrorCopy(message: string): { title: string; plain: string; chip: "bad" | "warn" } {
  const code = Number(/^(\d{3})\b/.exec(message)?.[1] ?? 0);
  if (code === 401) return { title: "Login needed", plain: "The bench asks for a user name and password. Use the live address the owner gave you.", chip: "warn" };
  if (code === 403) return { title: "Read-only account", plain: "This account can watch and replay but not start a run. Ask the owner for an operator account.", chip: "warn" };
  if (code === 429) return { title: "Too many wrong tries", plain: "The bench paused logins from this address for a minute.", chip: "warn" };
  if (code === 409) return { title: "Another run is in progress", plain: "The emulator runs one story at a time. Wait for it to finish.", chip: "warn" };
  if (code >= 500) return { title: "The bench had an error", plain: "The cloud bench could not start the run. Nothing was changed.", chip: "bad" };
  if (code === 422 || code === 400) return { title: "The bench refused this story", plain: "The story was not accepted: " + message.replace(/^\d{3}\s*/, "").slice(0, 160), chip: "bad" };
  return { title: "Lost contact with the bench", plain: "The request did not reach the cloud bench or the connection dropped. The bench may have gone to sleep.", chip: "bad" };
}
