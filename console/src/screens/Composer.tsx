import { useEffect, useState } from "react";
import { api, STATIC, STATIC_NOTE } from "../api";
import type { BlockInfo } from "../types";

const START = "story: my-story\ntitle: \"My story\"\nsteps:\n  - use: system/bmc-boot\n";

export default function Composer() {
  const [blocks, setBlocks] = useState<BlockInfo[]>([]);
  const [text, setText] = useState(START);
  const [name, setName] = useState("my-story");
  const [q, setQ] = useState("");
  const [msg, setMsg] = useState<{ ok: boolean; text: string } | null>(null);
  useEffect(() => { api.blocks().then(setBlocks).catch(() => {}); }, []);
  useEffect(() => {
    const t = setTimeout(() => { api.validate(text).then((r) => setMsg(r.ok ? { ok: true, text: `Valid: ${r.steps} steps` } : { ok: false, text: r.error ?? "invalid" })).catch((e) => setMsg({ ok: false, text: String(e) })); }, 300);
    return () => clearTimeout(t);
  }, [text]);

  const add = (b: BlockInfo) => setText((t) => t.trimEnd() + `\n  - use: ${b.id}\n`);
  const hit = (b: BlockInfo) => !q || (b.id + " " + b.title_plain + " " + b.summary_plain).toLowerCase().includes(q.toLowerCase());
  const planes = [...new Set(blocks.filter(hit).map((b) => b.plane))];
  async function save() { try { const r = await api.save(name, text); setMsg({ ok: true, text: `Saved ${r.saved}` }); } catch (e) { setMsg({ ok: false, text: String(e) }); } }
  async function run() {
    try { await api.save(name, text); const r = await api.startRun(name.endsWith(".yaml") ? name : name + ".yaml"); location.hash = `#/run/live/${r.run_id}`; }
    catch (e) { setMsg({ ok: false, text: String(e) }); }
  }
  return (
    <>
      <h1>Story composer</h1>
      <p>Add blocks, edit the story, and see impossible orders rejected as you type.</p>
      <div className="journey">
        <div>
          <input value={name} onChange={(e) => setName(e.target.value)} aria-label="story file name" data-testid="story-name" />
          <textarea value={text} onChange={(e) => setText(e.target.value)} aria-label="story yaml" data-testid="story-yaml" />
          <p data-testid="validation" className={msg?.ok ? "okc" : "err"}>{msg?.text}</p>
          <div className="row"><button onClick={save} disabled={STATIC} title={STATIC ? STATIC_NOTE : undefined} data-testid="save">Save</button><button className="primary" disabled={STATIC || !msg?.ok} onClick={run} title={STATIC ? STATIC_NOTE : undefined} data-testid="run">Save and run live</button>{STATIC && <span data-testid="static-note" style={{ color: "var(--ink3)" }}>{STATIC_NOTE}</span>}</div>
        </div>
        <aside className="card">
          <h2 style={{ marginTop: 0 }}>Blocks</h2>
          <input value={q} onChange={(e) => setQ(e.target.value)} placeholder="Search blocks (name, id, words)" aria-label="search blocks" data-testid="palette-search" />
          <div className="palette" data-testid="palette">
            {planes.map((p) => (
              <div key={p}><b style={{ color: `var(--p-${p})` }}>{p}</b>
                {blocks.filter((b) => b.plane === p && hit(b)).map((b) => (
                  <button key={b.id} className="pitem" onClick={() => add(b)} data-testid={`add-${b.id}`} title={b.summary_plain}>
                    {b.title_plain} <span className="badge">{b.status}</span><br /><span className="mono">{b.id}</span>
                    {b.requires.length > 0 && <span className="mono"> · needs {b.requires.join(", ")}</span>}
                  </button>
                ))}
              </div>
            ))}
          </div>
        </aside>
      </div>
    </>
  );
}
