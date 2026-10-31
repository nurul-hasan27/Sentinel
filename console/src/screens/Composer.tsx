/** Composer.tsx — the story composer: snap blocks from the library into a story, see each step's needs and gives, and get the orchestrator's check as you type.
 *  Plain English: a story is an ordered list of blocks; a block whose needs are not met by an earlier step is refused before anything runs.
 *  Links: canvas board "Stories · Composer"; orchestrator/sentinel/story.py (the real checker); docs/adr/0054-console-from-canvas.md */
import { useEffect, useMemo, useState } from "react";
import { api, STATIC, STATIC_NOTE } from "../api";
import { Chip, Dot, Empty, ErrorBox, PageHead, Section, Skeleton, Stat, planeTone, tone } from "../ui/kit";
import { useData } from "../ui/useData";
import type { BlockInfo } from "../types";

const START = "story: my-story\ntitle: \"My story\"\nsteps:\n  - use: system/bmc-boot\n";
const GROUP_ORDER = ["system", "core", "signal", "trust", "shield", "lifecycle", "facility", "scale", "observe", "fault"];
const group = (b: BlockInfo) => b.id.split("/")[0];

/** Reads the step list out of the YAML text: blocks and presenter pauses, in order (a light reading for display; the server's checker is the judge). */
function readSteps(text: string) {
  const lines = text.split("\n");
  const out: { kind: "use" | "pause"; id?: string; text?: string; with?: string }[] = [];
  lines.forEach((l, i) => {
    let m = /^\s*-\s*use:\s*([\w./-]+)/.exec(l);
    if (m) { const w = /^\s*with:\s*(.+)$/.exec(lines[i + 1] ?? ""); out.push({ kind: "use", id: m[1], with: w?.[1] }); return; }
    m = /^\s*-\s*pause:\s*"?(.*?)"?\s*$/.exec(l);
    if (m) out.push({ kind: "pause", text: m[1] });
  });
  return out;
}

export default function Composer() {
  const blocksQ = useData("blocks", api.blocks);
  const storiesQ = useData("stories", api.stories);
  const blocks = blocksQ.data ?? [];
  const [text, setText] = useState(START);
  const [name, setName] = useState("my-story");
  const [q, setQ] = useState("");
  const [grp, setGrp] = useState<string | null>(null);
  const [msg, setMsg] = useState<{ ok: boolean; text: string } | null>(null);
  const [checking, setChecking] = useState(false);
  const [busy, setBusy] = useState<"" | "save" | "run" | "load">("");
  const [example, setExample] = useState("");

  useEffect(() => {
    setChecking(true);
    let live = true;
    const t = setTimeout(() => {
      api.validate(text).then((r) => live && setMsg(r.ok ? { ok: true, text: `Valid: ${r.steps} steps` } : { ok: false, text: r.error ?? "invalid" }))
        .catch((e) => live && setMsg({ ok: false, text: String(e) })).finally(() => live && setChecking(false));
    }, 300);
    return () => { live = false; clearTimeout(t); };
  }, [text]);

  const byId = useMemo(() => new Map(blocks.map((b) => [b.id, b])), [blocks]);
  const add = (b: BlockInfo) => setText((t) => t.trimEnd() + `\n  - use: ${b.id}\n`);
  const hit = (b: BlockInfo) => !q || (b.id + " " + b.title_plain + " " + b.summary_plain).toLowerCase().includes(q.toLowerCase());
  const groups = useMemo(() => {
    const ids = [...new Set(blocks.map(group))].sort((a, b) => (GROUP_ORDER.indexOf(a) + 99) % 99 - (GROUP_ORDER.indexOf(b) + 99) % 99 || a.localeCompare(b));
    return ids.map((g) => ({ g, all: blocks.filter((b) => group(b) === g) }));
  }, [blocks]);
  const shown = groups.filter((x) => !grp || x.g === grp).map((x) => ({ ...x, items: x.all.filter(hit) })).filter((x) => x.items.length);
  const shownN = shown.reduce((s, x) => s + x.items.length, 0);

  // the step cards: which earlier step gives each need (display only; the server check below is authoritative)
  const steps = useMemo(() => {
    const given = new Map<string, number>();
    let n = 0;
    return readSteps(text).map((s) => {
      n++;
      if (s.kind === "pause") return { ...s, n, b: undefined as BlockInfo | undefined, needs: [] as { cap: string; by: number | undefined }[], gives: [] as string[], known: true, missing: [] as string[] };
      const b = byId.get(s.id!);
      const needs = (b?.requires ?? []).map((c) => ({ cap: c, by: given.get(c) }));
      const missing = needs.filter((x) => x.by === undefined).map((x) => x.cap);
      for (const c of b?.provides ?? []) if (!given.has(c)) given.set(c, n);
      return { ...s, n, b, needs, gives: b?.provides ?? [], known: !!b, missing };
    });
  }, [text, byId]);

  async function loadExample(file: string) {
    setExample(file);
    if (!file) return;
    setBusy("load");
    try { const r = await api.storyText(file); setText(r.yaml_text); setName(file.replace(/\.yaml$/, "")); }
    catch (e) { setMsg({ ok: false, text: String(e) }); } finally { setBusy(""); }
  }
  async function save() { setBusy("save"); try { const r = await api.save(name, text); setMsg({ ok: true, text: `Saved ${r.saved}` }); } catch (e) { setMsg({ ok: false, text: String(e) }); } finally { setBusy(""); } }
  async function run() {
    setBusy("run");
    try { await api.save(name, text); const r = await api.startRun(name.endsWith(".yaml") ? name : name + ".yaml"); location.hash = `#/run/live/${r.run_id}`; }
    catch (e) { setMsg({ ok: false, text: String(e) }); setBusy(""); }
  }
  const built = blocks.filter((b) => b.status === "built").length, proto = blocks.filter((b) => b.status === "prototype").length;
  const bad = !checking && msg && !msg.ok;

  return (
    <div className="page">
      <section style={{ display: "flex", flexWrap: "wrap", gap: 20, alignItems: "end", justifyContent: "space-between" }}>
        <PageHead eyebrow="Stories · Composer" title="Snap blocks into a story." highlight="Wrong order is refused." hl="tru"
          lede="Every feature is a block: a drop-in step with a plain-English title, what it needs before it can run, and what it gives the steps after it. A story is an ordered list of blocks. The checker refuses a story before anything starts if a block's needs are not met by an earlier step." />
        {STATIC && (
          <div className="rise" style={{ display: "flex", flexDirection: "column", gap: 8, alignItems: "end" }}>
            <Chip kind="emu"><span className="dot" style={{ width: 8, height: 8, background: "var(--ink3)" }} />REPLAY-ONLY COPY</Chip>
            <span className="small muted" style={{ maxWidth: 320, textAlign: "right" }}>Checking, saving or running a new story needs the server. The block library and the stories here are real.</span>
          </div>
        )}
      </section>

      <section className="grid g220 rise d1" style={{ marginTop: 26 }}>
        {blocksQ.loading ? [0, 1, 2, 3].map((i) => <Skeleton key={i} h={118} r={20} />) : <>
          <Stat value={blocks.length} label="blocks in the library" sub="from blocks/*/*/block.yaml" />
          <Stat value={built} label="built" sub="runs against the emulated BMC" t="ok" />
          <Stat value={proto} label="prototype" sub="works in the emulator, with stated limits" t="warn" />
          <Stat value={groups.length} label="groups" sub="six planes plus core, observe, fault, system" />
        </>}
      </section>

      <section style={{ marginTop: 22, display: "flex", flexWrap: "wrap", gap: 16, alignItems: "start" }}>
        {/* ---------- block library ---------- */}
        <div className="card rise d2" style={{ flex: "1 1 400px", minWidth: 0, display: "flex", flexDirection: "column", gap: 14 }}>
          <div className="row" style={{ justifyContent: "space-between" }}>
            <h2 className="h3">Block library</h2>
            <span className="mono small muted">{shownN} shown</span>
          </div>
          <label style={{ display: "flex", flexDirection: "column", gap: 6, fontWeight: 600, color: "var(--ink2)", fontSize: 12.5 }}>Search blocks
            <input type="search" value={q} onChange={(e) => setQ(e.target.value)} placeholder="leak, ledger, update…" aria-label="search blocks" data-testid="palette-search" />
          </label>
          <div role="group" aria-label="Filter by group" style={{ display: "flex", flexWrap: "wrap", gap: 6 }}>
            {[{ g: null as string | null, n: blocks.length }, ...groups.map((x) => ({ g: x.g as string | null, n: x.all.length }))].map(({ g, n }) => {
              const on = grp === g; const t = g ? planeTone(g) : "blue";
              return (
                <button key={g ?? "all"} type="button" className="gbtn" aria-pressed={on} onClick={() => setGrp(g)}
                  style={{ display: "inline-flex", alignItems: "center", gap: 6, minHeight: 32, padding: "5px 11px", borderRadius: 9999, fontSize: 12.5, fontWeight: 600, border: `1px solid ${on ? tone(t).c : "var(--line2)"}`, background: on ? tone(t).t : "var(--card)", color: on ? tone(t).i : "var(--ink2)" }}>
                  {g && <Dot t={t} size={7} />}{g ?? "all"} <span className="mono" style={{ fontSize: 11, opacity: .75 }}>{n}</span>
                </button>
              );
            })}
          </div>
          <div className="palette" data-testid="palette" style={{ maxHeight: 900, gap: 14, paddingRight: 4 }}>
            {blocksQ.loading && [0, 1, 2, 3, 4].map((i) => <Skeleton key={i} h={86} r={14} />)}
            {blocksQ.error ? <ErrorBox error={blocksQ.error} /> : null}
            {shown.map((x) => (
              <div key={x.g} style={{ display: "grid", gap: 8 }}>
                <div className="mono" style={{ display: "flex", alignItems: "center", gap: 8, fontSize: 11, fontWeight: 600, letterSpacing: ".06em", color: "var(--ink3)", textTransform: "uppercase" }}><Dot t={planeTone(x.g)} size={8} />{x.g} · {x.items.length}</div>
                {x.items.map((b) => (
                  <button key={b.id} type="button" className="pitem lift" onClick={() => add(b)} data-testid={`add-${b.id}`} title={`Add to the story: ${b.summary_plain}`}
                    style={{ display: "block", width: "100%", padding: "12px 14px", borderRadius: 14, background: "var(--card2)", border: "1px solid var(--line)", minHeight: 0 }}>
                    <span style={{ display: "flex", justifyContent: "space-between", gap: 10, alignItems: "start" }}>
                      <span style={{ fontSize: 14, fontWeight: 600, lineHeight: 1.35 }}>{b.title_plain}</span>
                      <Chip kind={b.status}>{b.status}</Chip>
                    </span>
                    <span className="mono" style={{ display: "block", fontSize: 11.5, color: "var(--ink2)", marginTop: 4 }}>{b.id}</span>
                    {(b.requires.length > 0 || b.provides.length > 0) && (
                      <span style={{ display: "flex", flexWrap: "wrap", gap: 5, marginTop: 8 }}>
                        {b.requires.map((c) => <span key={"n" + c} className="mono" style={{ fontSize: 10.5, padding: "2px 7px", borderRadius: 6, background: "var(--warnT)", color: "var(--warnI)" }}>needs {c}</span>)}
                        {b.provides.map((c) => <span key={"g" + c} className="mono" style={{ fontSize: 10.5, padding: "2px 7px", borderRadius: 6, background: "var(--okT)", color: "var(--okI)" }}>gives {c}</span>)}
                      </span>
                    )}
                  </button>
                ))}
              </div>
            ))}
            {!blocksQ.loading && shownN === 0 && <Empty>No block matches. Clear the search or pick another group.</Empty>}
          </div>
        </div>

        {/* ---------- story editor ---------- */}
        <div style={{ flex: "999 1 560px", minWidth: 0, display: "flex", flexDirection: "column", gap: 16 }}>
          <div className="card rise d2">
            <div className="row" style={{ justifyContent: "space-between", gap: 10 }}>
              <div style={{ minWidth: 0 }}>
                <div className="mono small muted">{steps.length} steps · {steps.filter((s) => s.kind === "use").length} blocks, {steps.filter((s) => s.kind === "pause").length} presenter pauses</div>
                <h2 className="h3" style={{ marginTop: 4, fontSize: 19 }}>Your story</h2>
              </div>
              <label className="row small" style={{ gap: 8, fontWeight: 600, color: "var(--ink2)" }}>Start from
                <select value={example} onChange={(e) => loadExample(e.target.value)} aria-label="start from an existing story" style={{ maxWidth: 260 }} disabled={!storiesQ.data}>
                  <option value="">a blank story</option>
                  {(storiesQ.data ?? []).map((s) => <option key={s.file} value={s.file}>{s.file.replace(/\.yaml$/, "")}</option>)}
                </select>
                {busy === "load" && <span className="spinner" />}
              </label>
            </div>
            <div className="grid g2" style={{ marginTop: 14, gap: 14 }}>
              <div style={{ display: "grid", gap: 8, alignContent: "start" }}>
                <label className="small muted" style={{ fontWeight: 600 }} htmlFor="story-name">File name</label>
                <input id="story-name" value={name} onChange={(e) => setName(e.target.value)} aria-label="story file name" data-testid="story-name" />
                <label className="small muted" style={{ fontWeight: 600 }} htmlFor="story-yaml">Story (YAML)</label>
                <textarea id="story-yaml" value={text} onChange={(e) => setText(e.target.value)} aria-label="story yaml" data-testid="story-yaml" spellCheck={false} style={{ minHeight: 320 }} />
              </div>
              <ol style={{ listStyle: "none", margin: 0, padding: 0, display: "flex", flexDirection: "column", gap: 8, maxHeight: 460, overflow: "auto" }} aria-label="steps of the story">
                {steps.length === 0 && <Empty>Add a block from the library, or type “- use: …” under steps.</Empty>}
                {steps.map((s) => {
                  const refused = s.kind === "use" && (!s.known || s.missing.length > 0);
                  return (
                    <li key={s.n} className={refused ? "shake" : "fade"} style={{ display: "flex", gap: 12, alignItems: "start", padding: "10px 12px", borderRadius: 14, background: refused ? "var(--badT)" : "var(--card2)", border: `1px solid ${refused ? "var(--bad)" : "var(--line)"}` }}>
                      <span className="mono" style={{ flex: "none", width: 26, height: 26, borderRadius: 8, display: "flex", alignItems: "center", justifyContent: "center", fontSize: 12, fontWeight: 600, background: s.kind === "pause" ? "var(--muteT)" : tone(planeTone(s.id?.split("/")[0] ?? "")).t, color: s.kind === "pause" ? "var(--muteI)" : tone(planeTone(s.id?.split("/")[0] ?? "")).i }}>{s.n}</span>
                      <div style={{ minWidth: 0, flex: 1 }}>
                        {s.kind === "pause" ? <div className="small muted" style={{ fontStyle: "italic" }}>Presenter pause: “{s.text}”</div> : <>
                          <div style={{ display: "flex", flexWrap: "wrap", gap: 8, alignItems: "baseline" }}>
                            <span style={{ fontSize: 14, fontWeight: 600 }}>{s.b?.title_plain ?? "Unknown block"}</span>
                            <span className="mono tiny muted" style={{ overflowWrap: "anywhere" }}>{s.id}</span>
                          </div>
                          {s.with && <div className="mono tiny faint" style={{ marginTop: 4, overflowWrap: "anywhere" }}>with {s.with}</div>}
                          <div style={{ display: "flex", flexWrap: "wrap", gap: 5, marginTop: 6 }}>
                            {s.needs.map((x) => <span key={x.cap} className="mono" style={{ fontSize: 10.5, padding: "2px 7px", borderRadius: 6, background: x.by ? "var(--okT)" : "var(--bad)", color: x.by ? "var(--okI)" : "#fff" }}>{x.by ? `needs ${x.cap} · from step ${x.by}` : `needs ${x.cap} · not given earlier`}</span>)}
                            {s.gives.map((c) => <span key={c} className="mono" style={{ fontSize: 10.5, padding: "2px 7px", borderRadius: 6, background: "var(--muteT)", color: "var(--muteI)" }}>gives {c}</span>)}
                          </div>
                        </>}
                      </div>
                      {s.kind === "use" && <Chip kind={refused ? "bad" : "ok"}>{!s.known ? "unknown" : refused ? "refused" : "ok"}</Chip>}
                    </li>
                  );
                })}
              </ol>
            </div>
          </div>

          <div className="card rise d3" style={{ background: checking ? "var(--card)" : msg?.ok ? "var(--okT)" : bad ? "var(--badT)" : "var(--card)", border: `1px solid ${msg?.ok && !checking ? "var(--ok)" : bad ? "var(--bad)" : "var(--line)"}`, transition: "background .3s ease" }}>
            <div className="row" style={{ gap: 10 }}>
              {checking ? <span className="spinner" /> : msg?.ok
                ? <svg className="pop" viewBox="0 0 24 24" width="26" height="26" aria-hidden="true"><circle cx="12" cy="12" r="10" fill="#1a9e62" /><path d="M7.5 12.5l3 3 6-6.5" stroke="#fff" strokeWidth="2.4" fill="none" strokeLinecap="round" strokeLinejoin="round" /></svg>
                : <svg className="pop" viewBox="0 0 24 24" width="26" height="26" aria-hidden="true"><circle cx="12" cy="12" r="10" fill="#e03a22" /><path d="M8.5 8.5l7 7M15.5 8.5l-7 7" stroke="#fff" strokeWidth="2.4" strokeLinecap="round" /></svg>}
              <span style={{ fontSize: 17, fontWeight: 700 }}>{checking ? "Checking the story…" : msg?.ok ? "The checker accepts this story" : "The checker refuses this story"}</span>
            </div>
            <div className="term" style={{ marginTop: 12, display: "flex", flexDirection: "column", gap: 4, overflowWrap: "anywhere" }}>
              <span style={{ color: "#9aa3c7" }}>$ load {name.endsWith(".yaml") ? name : name + ".yaml"}</span>
              <span data-testid="validation" className={msg?.ok ? "okc" : "err"} style={{ color: msg?.ok ? "#7fe3b2" : "#ffa293" }}>{msg?.text}</span>
            </div>
            <div className="row" style={{ marginTop: 14 }}>
              <button className="btn" onClick={save} disabled={STATIC || busy !== ""} title={STATIC ? STATIC_NOTE : undefined} data-testid="save">{busy === "save" && <span className="spinner" style={{ width: 14, height: 14 }} />}Save</button>
              <button className="btn primary" disabled={STATIC || !msg?.ok || checking || busy !== ""} onClick={run} title={STATIC ? STATIC_NOTE : !msg?.ok ? "The checker must accept the story first" : undefined} data-testid="run">
                {busy === "run" && <span className="spinner" style={{ width: 14, height: 14, borderTopColor: "#fff" }} />}Save and run live
              </button>
              {STATIC && <span data-testid="static-note" className="small faint">{STATIC_NOTE}</span>}
            </div>
          </div>

          <div className="card rise d3">
            <h2 className="h3">What the checker refuses</h2>
            <ul style={{ margin: "12px 0 0", paddingLeft: 18, fontSize: 14, color: "var(--ink2)", lineHeight: 1.6 }}>
              <li>A block whose needs are not provided by an earlier step.</li>
              <li>An unknown block, or a block marked planned (it cannot run yet).</li>
              <li>A parameter outside the block's declared schema.</li>
              <li>An expected output the block does not produce.</li>
            </ul>
            <div className="tiny faint" style={{ marginTop: 10 }}>Rules from orchestrator/sentinel/story.py. Nothing in a refused story is started. The step cards above are a quick reading for display; the box above is the checker's own answer.</div>
          </div>
        </div>
      </section>

      <p className="footnote">Block list, status and needs/gives read from the block manifests in the repository. Emulated BMC, not real hardware.</p>
    </div>
  );
}
