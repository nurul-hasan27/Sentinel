/** StoryFlow.tsx — Story mode: the run as a top-to-bottom flowchart of chapters (wake the BMC, send an error, cut the cable...), ending in a conclusion.
 *  Plain English: each story step is one card; arrows join them; what the BMC decided or what went wrong shows under the card; the last card says what the whole run proved.
 *  Links: src/screens/Journey.tsx, docs/DEMO_SYSTEM.md (trace schema: "step N started" / "passed" markers) */
import { useEffect, useMemo, useRef } from "react";
import type { Plane, TraceEvent } from "../types";

interface Note { i: number; text: string; kind: "decision" | "fail" | "event" | "recovery" }
interface Chapter { n: number; start: number; end: number; title: string; plain: string; plane: Plane; status: "passed" | "failed" | "open"; notes: Note[] }

const MARK = /^step \d+ started$|^passed$|^failed$/;
const KEY = /verdict|graded|refus|denied|\bDENY\b|\bALLOW\b|caught|detected|resumed|switch|noticed|quarantin|tamper|no answer|failover|took over|cut/i;
const RECOVERY = /resumed|switch(ing)? to|failover|took over/i;
const short = (s: string, _n = 0) => s;   // nothing is cut: the whole sentence is shown
const readable = (e: TraceEvent) => {
  const r = String(e.result ?? "");
  const bad = !r || r.startsWith("{") || r.startsWith("[") || r.length > 140 || /^(ok|passed|failed|HTTP \d+)$/.test(r);
  return short(bad ? e.title_plain : `${e.title_plain}: ${r}`);
};

export function buildChapters(events: TraceEvent[]): Chapter[] {
  const starts = events.map((e, i) => (/^step \d+ started$/.test(String(e.result)) ? i : -1)).filter((i) => i >= 0);
  return starts.map((s, k) => {
    const end = k + 1 < starts.length ? starts[k + 1] - 1 : events.length - 1;
    const st = events[s];
    const mark = events.slice(s, end + 1).find((e) => e.block_id === st.block_id && e.kind === "result" && (e.result === "passed" || e.result === "failed"));
    const notes: Note[] = [];
    for (let i = s + 1; i <= end && notes.length < 6; i++) {
      const e = events[i];
      if (MARK.test(String(e.result)) || e.title_plain === "Presenter pause" || /witness confirms/.test(e.title_plain) || /^A state value changed/.test(e.title_plain)) continue;
      const fail = e.status === "fail", dec = e.kind === "decision", rec = RECOVERY.test(e.title_plain);
      if (fail || dec || rec || KEY.test(e.title_plain)) {
        const text = readable(e);
        if (!notes.some((n) => n.text === text)) {
          notes.push({ i, text, kind: fail ? "fail" : dec ? "decision" : rec ? "recovery" : "event" });
        }
      }
    }
    return { n: k + 1, start: s, end, title: st.title_plain, plain: st.plain ?? "", plane: st.plane, status: mark ? (mark.result as "passed" | "failed") : "open", notes };
  });
}

interface Props { events: TraceEvent[]; idx: number; finished: boolean; aim?: string; colorOf: (p: Plane) => string; onPick: (i: number) => void }

export default function StoryFlow({ events, idx, finished, aim, colorOf, onPick }: Props) {
  const chapters = useMemo(() => buildChapters(events), [events]);
  const box = useRef<HTMLDivElement>(null);
  const curCh = chapters.reduce((a, c, k) => (c.start <= idx ? k : a), -1);
  useEffect(() => {
    const el = box.current?.querySelector<HTMLElement>(`[data-ch="${curCh}"]`);
    if (el && box.current) box.current.scrollTo({ top: Math.max(0, el.offsetTop - 60), behavior: "smooth" });
  }, [curCh, chapters.length]);

  const atEnd = chapters.length > 0 && idx >= events.length - 1;
  const passed = chapters.filter((c) => c.status === "passed").length, failed = chapters.filter((c) => c.status === "failed").length;
  const seen = new Set<string>();
  const keyNotes = chapters.flatMap((c) => c.notes.filter((x) => x.kind !== "event").map((x) => ({ ...x, n: c.n }))).filter((x) => (seen.has(x.text) ? false : (seen.add(x.text), true)));
  const allOk = failed === 0 && chapters.length > 0 && passed === chapters.length;

  if (!chapters.length) return <div className="small muted" style={{ padding: 20 }}>This run has no story steps to draw. Switch to Inspect to see the messages.</div>;
  return (
    <div ref={box} data-testid="story-flow" style={{ height: "100%", overflowY: "auto", padding: "10px 22px 18px", scrollbarWidth: "thin", position: "relative" }}>
      {aim && <div className="small" style={{ background: "var(--blueT)", color: "var(--ink)", borderRadius: 12, padding: "10px 14px", marginBottom: 12, lineHeight: 1.5 }}><b style={{ color: "var(--blue)" }}>What this story shows · </b>{short(aim, 320)}</div>}
      {chapters.map((c, k) => {
        const reached = c.start <= idx, cur = k === curCh;
        const col = colorOf(c.plane);
        const bad = c.status === "failed";
        const notes = reached ? c.notes.filter((x) => x.i <= idx) : [];
        const isDecision = notes.some((x) => x.kind === "decision");
        const line = bad ? "var(--bad)" : reached ? "var(--ok)" : "var(--line2)";
        return (
          <div key={c.n} data-ch={k} data-testid="story-step" data-state={cur ? "current" : reached ? "done" : "later"}>
            {k > 0 && (
              <div aria-hidden="true" style={{ display: "flex", justifyContent: "center", height: 22, opacity: reached ? 1 : 0.35 }}>
                <svg viewBox="0 0 20 22" width="20" height="22"><path d="M10 0v15M4 10l6 8 6-8" fill="none" stroke={line} strokeWidth="2.4" strokeLinecap="round" strokeLinejoin="round" /></svg>
              </div>
            )}
            <button type="button" onClick={() => onPick(c.start)} title={`Jump to step ${c.n}`}
              style={{ display: "block", width: "100%", textAlign: "left", cursor: "pointer", background: cur ? "var(--card2)" : "var(--card)", border: `${cur ? 2.5 : 1.5}px solid ${cur ? "var(--blue)" : reached ? col : "var(--line2)"}`, borderLeft: `7px solid ${col}`, borderRadius: 14, padding: "11px 14px", opacity: reached ? 1 : 0.5, boxShadow: cur ? "0 6px 18px rgba(0,117,222,.18)" : "none", transition: "opacity .3s, box-shadow .3s" }}>
              <div style={{ display: "flex", alignItems: "center", gap: 10 }}>
                <span style={{ flex: "none", width: 28, height: 28, borderRadius: 9, display: "inline-flex", alignItems: "center", justifyContent: "center", fontWeight: 700, fontSize: 13, background: reached ? col : "var(--muteT)", color: reached ? "#fff" : "var(--muteI)" }}>{c.n}</span>
                <b style={{ fontSize: 15.5, flex: 1, lineHeight: 1.3 }}>{c.title}</b>
                {isDecision && <span className="chip" style={{ background: "var(--blueT)", color: "var(--blue)", fontSize: 11 }}>◆ DECISION</span>}
                {reached && c.status !== "open" && <span className="chip" style={{ background: bad ? "var(--badT)" : "var(--okT)", color: bad ? "var(--badI)" : "var(--okI)", fontSize: 11 }}>{bad ? "✗ FAILED" : "✓ DONE"}</span>}
                {cur && !atEnd && <span className="chip" style={{ background: "var(--blue)", color: "#fff", fontSize: 11 }}>NOW</span>}
              </div>
              {reached && c.plain && <div className="muted" style={{ fontSize: 13.5, lineHeight: 1.5, margin: "6px 0 0 38px" }}>{short(c.plain, 170)}</div>}
              {notes.map((x) => (
                <div key={x.i} style={{ display: "flex", gap: 8, margin: "6px 0 0 38px", fontSize: 13, lineHeight: 1.4, color: x.kind === "fail" ? "var(--badI)" : x.kind === "decision" ? "var(--blue)" : x.kind === "recovery" ? "var(--okI)" : "var(--ink2)" }}>
                  <span aria-hidden="true">{x.kind === "fail" ? "⚠" : x.kind === "decision" ? "◆" : x.kind === "recovery" ? "✓" : "↳"}</span>
                  <span><b>{x.kind === "fail" ? "Problem shown: " : x.kind === "decision" ? "Decided: " : x.kind === "recovery" ? "Recovered: " : "Then: "}</b>{x.text}</span>
                </div>
              ))}
            </button>
          </div>
        );
      })}
      <div aria-hidden="true" style={{ display: "flex", justifyContent: "center", height: 22, opacity: atEnd ? 1 : 0.35 }}>
        <svg viewBox="0 0 20 22" width="20" height="22"><path d="M10 0v15M4 10l6 8 6-8" fill="none" stroke={atEnd ? (allOk ? "var(--ok)" : "var(--bad)") : "var(--line2)"} strokeWidth="2.4" strokeLinecap="round" strokeLinejoin="round" /></svg>
      </div>
      <div data-testid="story-conclusion" data-state={atEnd ? "shown" : "waiting"} style={{ borderRadius: 16, padding: "14px 16px", border: `2px solid ${atEnd ? (allOk ? "var(--ok)" : "var(--bad)") : "var(--line2)"}`, background: atEnd ? (allOk ? "var(--okT)" : "var(--badT)") : "transparent", opacity: atEnd ? 1 : 0.5 }}>
        <div style={{ fontWeight: 700, fontSize: 16 }}>{atEnd ? (allOk ? "✓ Conclusion: every step passed" : `Conclusion: ${passed} of ${chapters.length} steps passed${failed ? `, ${failed} failed` : ""}`) : "Conclusion appears when the run reaches its end"}</div>
        {atEnd && <>
          <div className="small" style={{ marginTop: 6, lineHeight: 1.5 }}>{chapters.length} steps ran on the emulated BMC{finished ? "" : " (still running)"}. Key moments, in order:</div>
          <ul style={{ margin: "6px 0 0", paddingLeft: 20, display: "grid", gap: 3, fontSize: 13.5 }}>
            {keyNotes.slice(0, 8).map((x) => <li key={x.i}><b>Step {x.n}</b> · {x.text}</li>)}
            {!keyNotes.length && <li>No decisions or failures were recorded; the steps simply ran and their checks passed.</li>}
          </ul>
          <div className="tiny muted" style={{ marginTop: 8 }}>Emulated, not real hardware.</div>
        </>}
      </div>
    </div>
  );
}
