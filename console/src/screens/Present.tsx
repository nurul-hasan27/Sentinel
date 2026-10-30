import { useEffect, useState } from "react";
import { api } from "../api";
import type { TraceEvent } from "../types";

/** Presenter mode: a recorded run one step at a time, big text, keyboard driven (Right/Space = next, Left = back, Escape = leave). Replay only; says so on screen. Design: canvas board 09. */
export default function Present({ runId }: { runId?: string }) {
  const [ev, setEv] = useState<TraceEvent[] | null>(null);
  const [i, setI] = useState(0);
  const [id, setId] = useState(runId);
  useEffect(() => { (async () => { const rid = id ?? (await api.runs())[0]?.run_id; if (!rid) { setEv([]); return; } setId(rid); const t = await api.trace(rid); setEv(t.events.filter((e) => e.kind !== "process" || e.plain)); })().catch(() => setEv([])); }, [id]);
  useEffect(() => {
    const k = (e: KeyboardEvent) => {
      if (e.key === "ArrowRight" || e.key === " ") { e.preventDefault(); setI((x) => Math.min(x + 1, Math.max((ev?.length ?? 1) - 1, 0))); }
      else if (e.key === "ArrowLeft") setI((x) => Math.max(x - 1, 0));
      else if (e.key === "Escape") location.hash = "#/";
    };
    addEventListener("keydown", k); return () => removeEventListener("keydown", k);
  }, [ev]);
  if (ev === null) return <p>Loading…</p>;
  if (!ev.length) return <p data-testid="present-empty">No saved run to present yet.</p>;
  const e = ev[Math.min(i, ev.length - 1)];
  return (
    <div data-testid="present" style={{ textAlign: "center", padding: "6vh 4vw" }}>
      <div className="mono" style={{ color: "var(--ink3)" }}>REPLAY OF A SAVED RUN · {id} · step {i + 1} of {ev.length}</div>
      <h1 style={{ fontSize: "clamp(32px, 5vw, 64px)", margin: "24px 0" }} data-testid="present-title">{e.title_plain}</h1>
      <p style={{ fontSize: "clamp(18px, 2.4vw, 30px)" }}>{e.plain ?? e.result}</p>
      {e.analogy && <p style={{ fontSize: "clamp(16px, 2vw, 24px)", color: "var(--ink2)" }}><em>{e.analogy}</em></p>}
      <p className={e.status === "fail" ? "err" : "okc"}>{e.status === "fail" ? "FAILED" : "OK"} · {e.result}</p>
      <div className="row" style={{ justifyContent: "center" }}><button onClick={() => setI((x) => Math.max(x - 1, 0))}>Back</button><button className="primary" onClick={() => setI((x) => Math.min(x + 1, ev.length - 1))} data-testid="present-next">Next</button></div>
      <p style={{ color: "var(--ink3)" }}>Emulated, not real hardware. Keys: → or Space next, ← back, Esc leave.</p>
    </div>
  );
}
