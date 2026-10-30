import { useState } from "react";
import { api } from "../api";

/** Data contract: paste trace lines (JSON, one event per line) and see whether the console could play them. Same required fields as docs/DEMO_SYSTEM.md. Design: canvas board 08. */
const REQUIRED = ["schema", "scenario_id", "run_id", "seq", "t_ms", "ts", "plane", "block_id", "from", "to", "kind", "title_plain", "result", "status", "source"];
export function check(text: string): { errors: string[]; events: number } {
  const errors: string[] = []; let events = 0, last = -1, lastT = -1;
  text.split("\n").filter((l) => l.trim()).forEach((l, i) => {
    let e: Record<string, unknown>;
    try { e = JSON.parse(l); } catch { errors.push(`line ${i + 1}: not valid JSON`); return; }
    events++;
    const miss = REQUIRED.filter((k) => e[k] === undefined || e[k] === null || e[k] === "");
    if (miss.length) errors.push(`line ${i + 1}: missing ${miss.join(", ")}`);
    if (typeof e.seq === "number") { if (e.seq <= last) errors.push(`line ${i + 1}: seq goes backwards`); last = e.seq; }
    if (typeof e.t_ms === "number") { if (e.t_ms < lastT) errors.push(`line ${i + 1}: t_ms goes backwards`); lastT = e.t_ms; }
    const bytes = String(e.bytes_hex ?? "").trim().split(/\s+/).filter(Boolean).length;
    for (const f of (e.fields as { name: string; byte_range: [number, number] | null }[] | undefined) ?? []) if (f.byte_range && (f.byte_range[1] >= bytes || f.byte_range[0] > f.byte_range[1])) errors.push(`line ${i + 1}: field ${f.name} range ${f.byte_range} does not fit ${bytes} bytes`);
  });
  if (!events) errors.push("no events found");
  return { errors, events };
}
export default function DataContract() {
  const [text, setText] = useState("");
  const r = check(text);
  async function load() { const runs = await api.runs(); if (runs[0]) { const t = await api.trace(runs[0].run_id); setText(t.events.slice(0, 5).map((e) => JSON.stringify(e)).join("\n")); } }
  return (<>
    <h1>Data contract <span className="badge">BUILT</span></h1>
    <p>The console plays one kind of file: a trace, one JSON event per line. Paste some and see what is missing. "Load five real events" takes them from the newest saved run.</p>
    <div className="row"><button onClick={load} data-testid="dc-load">Load five real events</button></div>
    <textarea value={text} onChange={(e) => setText(e.target.value)} aria-label="trace lines" data-testid="dc-text" />
    <p data-testid="dc-result" className={r.errors.length ? "err" : "okc"}>{text.trim() ? (r.errors.length ? `${r.errors.length} problem(s)` : `Ready to play: ${r.events} events`) : "Nothing pasted yet."}</p>
    <ul>{r.errors.slice(0, 12).map((x, i) => <li key={i} className="err">{x}</li>)}</ul>
    <p style={{ color: "var(--ink3)" }}>Required: <span className="mono">{REQUIRED.join(", ")}</span>. Sample events must carry <span className="mono">"sample": true</span>.</p>
  </>);
}
