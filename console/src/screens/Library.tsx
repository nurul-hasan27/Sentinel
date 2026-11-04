/** Library.tsx — every story file, grouped by the job it tests, with filters, search, replay of saved runs and (on the server) live runs.
 *  Plain English: the shelf of all test scripts; pick one to replay a saved run, or run it live when the console has a bench behind it.
 *  Links: design canvas board "Library", src/content/overview.ts, docs/adr/0054-console-from-canvas.md */
import { useMemo, useState, type CSSProperties } from "react";
import { api, STATIC, STATIC_NOTE } from "../api";
import { useData } from "../ui/useData";
import { CardsSkeleton, Chip, ErrorBox, PageHead, Skeleton, tone, type Tone } from "../ui/kit";
import { FLAGSHIP_NAMES, GROUPS, cleanTitle, storyFamily, storyGroup, storyLabel, storyStatus, type GroupId } from "../content/overview";
import type { BlockInfo, RunInfo, StoryInfo } from "../types";

const css = `
.lib-chips{display:flex;gap:2px;padding:4px;border-radius:9999px;max-width:100%}
.lib-chip{display:inline-flex;align-items:center;gap:7px;border:0;padding:8px 14px;min-height:38px;border-radius:9999px;font-size:13.5px;white-space:nowrap;font-weight:500;color:var(--ink2);background:transparent}
.lib-chip[aria-pressed="true"]{font-weight:600;color:var(--ink);background:var(--thumb);box-shadow:var(--thumbS)}
.lib-card{position:relative;display:flex;flex-direction:column;border-radius:16px;padding:18px;border:1px solid var(--line);background:var(--card);min-width:0}
.lib-file{display:flex;align-items:center;gap:8px;padding:8px 0;border-top:1px solid var(--line);flex-wrap:wrap}
.lib-file:first-of-type{margin-top:12px}
.lib-run{min-height:32px;padding:5px 11px;font-size:12.5px;border-radius:9999px}
.lib-replay{display:inline-flex;align-items:center;gap:6px;font-size:12.5px;font-weight:600;color:#fff;background:#0075de;text-decoration:none;padding:6px 12px;border-radius:9999px;min-height:32px}
.lib-replay:hover{color:#fff}
.acc-head{display:flex;align-items:center;gap:12px;width:100%;text-align:left;background:var(--card);border:1px solid var(--line);border-radius:16px;padding:14px 18px;min-height:56px;cursor:pointer;transition:box-shadow .25s,border-color .25s}
.acc-head:hover{box-shadow:0 4px 14px rgba(20,24,40,.08)}
.acc-head[aria-expanded="true"]{border-color:var(--blue);box-shadow:0 6px 18px rgba(0,117,222,.12)}
.acc-chev{transition:transform .4s cubic-bezier(.2,.8,.2,1);flex:none}
.acc-head[aria-expanded="true"] .acc-chev{transform:rotate(180deg)}
.acc-body{display:grid;grid-template-rows:0fr;opacity:0;visibility:hidden;transition:grid-template-rows .45s cubic-bezier(.2,.8,.2,1),opacity .3s ease,visibility 0s .45s}
.acc-body[data-open="1"]{grid-template-rows:1fr;opacity:1;visibility:visible;transition:grid-template-rows .45s cubic-bezier(.2,.8,.2,1),opacity .4s ease .05s,visibility 0s}
.acc-inner{overflow:hidden;min-height:0}
@media (prefers-reduced-motion:reduce){.acc-body,.acc-chev{transition:none}}
`;

const gc = (t: Tone | "navy", part: "" | "T" | "I" = "") =>
  t === "navy" ? (part === "T" ? "var(--blueT)" : part === "I" ? "var(--blue)" : "#02093a") : part === "" ? tone(t).c : part === "T" ? tone(t).t : tone(t).i;

interface Family { key: string; group: GroupId; label: string; parent: StoryInfo; files: StoryInfo[]; status: "built" | "prototype"; saved: boolean; text: string }

function readPlane(): string {
  try { const v = sessionStorage.getItem("sentinel-lib-plane"); sessionStorage.removeItem("sentinel-lib-plane"); return v || "all"; } catch { return "all"; }
}

export default function Library() {
  const stories = useData("stories", api.stories);
  const blocks = useData("blocks", api.blocks);
  const runs = useData("runs", api.runs);
  const [group, setGroup] = useState<string>(readPlane);
  const [status, setStatus] = useState<"all" | "saved" | "built" | "prototype">("all");
  const [q, setQ] = useState("");
  const [stepMode, setStepMode] = useState(false);
  const [busy, setBusy] = useState("");
  const [err, setErr] = useState("");
  const [runLimit, setRunLimit] = useState(50);
  const [open, setOpen] = useState<string>("flagship");   // one drawer open at a time

  const latest = useMemo(() => { const m = new Map<string, RunInfo>(); for (const r of runs.data ?? []) if (!m.has(r.story)) m.set(r.story, r); return m; }, [runs.data]);
  const blockMap = useMemo(() => new Map<string, BlockInfo>((blocks.data ?? []).map((b) => [b.id, b])), [blocks.data]);
  const families = useMemo<Family[]>(() => {
    const by = new Map<string, StoryInfo[]>();
    for (const s of stories.data ?? []) { const k = `${storyGroup(s.story)}|${storyFamily(s.story)}`; by.set(k, [...(by.get(k) ?? []), s]); }
    return [...by.entries()].map(([key, files]) => {
      files.sort((a, b) => Number(/-hardened$/.test(a.story)) - Number(/-hardened$/.test(b.story)) || a.story.localeCompare(b.story));
      const parent = files[0];
      const sts = files.map((f) => storyStatus(f, blockMap));
      return { key, group: storyGroup(parent.story), label: storyLabel(parent.story).replace(/[a-z]$/, "") || FLAGSHIP_NAMES[parent.story] || parent.story.toUpperCase(),
        parent, files, status: sts.includes("prototype") ? "prototype" : "built", saved: files.some((f) => latest.has(f.story)),
        text: files.map((f) => `${f.story} ${f.title} ${f.audience_note ?? ""}`).join(" ").toLowerCase() } as Family;
    }).sort((a, b) => a.parent.story.localeCompare(b.parent.story, undefined, { numeric: true }));
  }, [stories.data, blockMap, latest]);

  const builtStories = useMemo(() => blocks.data ? (stories.data ?? []).filter((s) => storyStatus(s, blockMap) === "built").length : null, [stories.data, blocks.data, blockMap]);
  const savedCount = useMemo(() => (stories.data ?? []).filter((s) => latest.has(s.story)).length, [stories.data, latest]);

  const needle = q.trim().toLowerCase();
  const shown = families.filter((f) => (group === "all" || f.group === group)
    && (status === "all" || (status === "saved" ? f.saved : status === "built" ? f.status === "built" : f.status === "prototype"))
    && (!needle || f.text.includes(needle)));
  const shownFiles = shown.reduce((a, f) => a + f.files.length, 0);

  async function runLive(file: string) {
    setBusy(file); setErr("");
    try { const r = await api.startRun(file, stepMode); location.hash = `#/run/live/${r.run_id}`; }
    catch (e) { setErr(String(e instanceof Error ? e.message : e)); setBusy(""); }
  }

  const loading = stories.loading || (blocks.loading && !blocks.data);
  return (
    <div className="page" style={{ paddingTop: 40 }}>
      <style>{css}</style>
      <section style={{ display: "flex", flexWrap: "wrap", gap: 32, alignItems: "end", justifyContent: "space-between" }}>
        <PageHead eyebrow="Story library" title="Every" highlight="story" hl="sig" after=", sorted by the job it tests."
          lede={<>A story is a script of blocks: switch the BMC on, break something, check the answer. These are all {stories.data ? stories.data.length : "the"} story files in the repository. The {savedCount || "few"} marked <b style={{ color: "var(--ink)" }}>saved run</b> can be replayed here step by step.</>} />
        <div className="rise d1" style={{ display: "grid", gridTemplateColumns: "repeat(3, minmax(0, 1fr))", gap: 10, minWidth: "min(420px, 100%)", flex: "1 1 360px", maxWidth: 480 }}>
          <MiniStat v={stories.data?.length} l="story files" />
          <MiniStat v={builtStories ?? undefined} l="stories using only built blocks" />
          <MiniStat v={runs.data ? savedCount : undefined} l="with a saved run here" />
        </div>
      </section>

      <section className="rise d2 row" style={{ marginTop: 32, gap: 12 }}>
        <div className="glass scrollx lib-chips" role="group" aria-label="Filter by plane">
          {[{ id: "all", name: "All", t: undefined as Tone | "navy" | undefined }, ...GROUPS].map((c) => (
            <button key={c.id} type="button" className="lib-chip gbtn" aria-pressed={group === c.id} onClick={() => { setGroup(c.id); if (c.id !== "all") setOpen(c.id); }}>
              {c.t && <span style={{ width: 9, height: 9, borderRadius: 3, background: gc(c.t) }} />}{c.name}
            </button>
          ))}
        </div>
        <div className="seg glass" role="group" aria-label="Filter by status" style={{ borderRadius: 9999, padding: 4 }}>
          {([["all", "All"], ["saved", "Saved run"], ["built", "Built"], ["prototype", "Prototype"]] as const).map(([k, l]) => (
            <button key={k} type="button" aria-pressed={status === k} onClick={() => setStatus(k)} style={{ borderRadius: 9999 }}>{l}</button>
          ))}
        </div>
        <label style={{ position: "relative", display: "block", flex: "1 1 240px", maxWidth: 360 }}>
          <span style={{ position: "absolute", left: 14, top: "50%", transform: "translateY(-50%)", display: "flex" }}><svg viewBox="0 0 24 24" width="16" height="16" aria-hidden="true"><circle cx="11" cy="11" r="6.5" stroke="var(--ink2)" strokeWidth="2" fill="none" /><path d="M16 16l4 4" stroke="var(--ink2)" strokeWidth="2" strokeLinecap="round" /></svg></span>
          <input type="search" value={q} onChange={(e) => setQ(e.target.value)} placeholder="Search by ID or words, e.g. leak" aria-label="Search stories" style={{ width: "100%", paddingLeft: 40 }} />
        </label>
        <span className="small muted" aria-live="polite">{stories.data ? `${shownFiles} of ${stories.data.length} shown` : ""}</span>
      </section>

      <div className="row small" style={{ marginTop: 16, gap: 16 }}>
        <label className="row" style={{ gap: 8, color: STATIC ? "var(--ink3)" : "var(--ink2)" }} title={STATIC ? STATIC_NOTE : "Live runs wait for “Next step” before each step"}>
          <input type="checkbox" disabled={STATIC} checked={stepMode} onChange={(e) => setStepMode(e.target.checked)} data-testid="step-mode" style={{ width: 18, height: 18 }} />
          Step through live runs (wait for “Next step” before each step)
        </label>
      </div>
      {err && <div style={{ marginTop: 12 }}><ErrorBox error={err} testid="error" /></div>}
      {stories.error ? <div style={{ marginTop: 24 }}><ErrorBox error={stories.error} /></div> : null}

      <div data-testid="story-list">
        {STATIC && <p className="tiny faint" style={{ margin: "14px 0 0" }}>Live runs are switched off here: {STATIC_NOTE}. Stories with a saved run can be replayed.</p>}
        {loading && <div style={{ marginTop: 32 }}><Skeleton h={22} w={220} /><div style={{ marginTop: 14 }}><CardsSkeleton n={6} h={170} /></div></div>}
        {!loading && stories.data && shown.length === 0 && <div className="empty" style={{ marginTop: 28, textAlign: "center", padding: 40 }}>No stories match. Clear the search or pick another plane.</div>}
        {!loading && GROUPS.map((g) => {
          const items = shown.filter((f) => f.group === g.id);
          if (!items.length) return null;
          const n = items.reduce((a, f) => a + f.files.length, 0);
          const isOpen = needle ? true : open === g.id;   // a search opens every drawer that has a match
          return (
            <section key={g.id} style={{ marginTop: 12 }}>
              <button type="button" className="acc-head" aria-expanded={isOpen} aria-controls={`acc-${g.id}`} onClick={() => setOpen(isOpen ? "" : g.id)} data-testid={`drawer-${g.id}`}>
                <span style={{ width: 14, height: 14, borderRadius: 4, background: gc(g.t), flex: "none" }} />
                <h2 style={{ fontSize: 20, fontWeight: 700, letterSpacing: "-.4px", margin: 0 }}>{g.name}</h2>
                <span className="muted" style={{ fontSize: 14, flex: 1, minWidth: 0 }}>{g.job}</span>
                <span className="mono muted" style={{ fontSize: 12, whiteSpace: "nowrap" }}>{n} {n === 1 ? "story" : "stories"}</span>
                <svg className="acc-chev" viewBox="0 0 24 24" width="20" height="20" aria-hidden="true"><path d="M6 9l6 6 6-6" fill="none" stroke="var(--ink2)" strokeWidth="2.4" strokeLinecap="round" strokeLinejoin="round" /></svg>
              </button>
              <div className="acc-body" id={`acc-${g.id}`} data-open={isOpen ? "1" : "0"}><div className="acc-inner"><div className="grid" style={{ gridTemplateColumns: "repeat(auto-fill, minmax(min(320px, 100%), 1fr))", gap: 12, paddingTop: 14 }}>
                {items.map((f) => <FamilyCard key={f.key} f={f} t={g.t} latest={latest} blockMap={blockMap} busy={busy} onRun={runLive} />)}
              </div></div></div>
            </section>
          );
        })}
      </div>

      <section style={{ marginTop: 12 }}>
        <button type="button" className="acc-head" aria-expanded={open === "runs"} aria-controls="acc-runs" onClick={() => setOpen(open === "runs" ? "" : "runs")} data-testid="drawer-runs">
          <span style={{ width: 14, height: 14, borderRadius: 4, background: "var(--blue)", flex: "none" }} />
          <h2 style={{ fontSize: 20, fontWeight: 700, letterSpacing: "-.4px", margin: 0 }}>Recorded runs (replay)</h2>
          <span className="muted" style={{ fontSize: 14, flex: 1, minWidth: 0 }}>Every saved run, newest first</span>
          <span className="mono muted" style={{ fontSize: 12, whiteSpace: "nowrap" }}>{runs.data ? runs.data.length : ""} runs</span>
          <svg className="acc-chev" viewBox="0 0 24 24" width="20" height="20" aria-hidden="true"><path d="M6 9l6 6 6-6" fill="none" stroke="var(--ink2)" strokeWidth="2.4" strokeLinecap="round" strokeLinejoin="round" /></svg>
        </button>
        <div className="acc-body" id="acc-runs" data-open={open === "runs" ? "1" : "0"}><div className="acc-inner" style={{ paddingTop: 14 }}>
        <div className="card" style={{ padding: 0, overflow: "hidden" }}>
          <div className="scrollx">
            <table data-testid="run-list" style={{ minWidth: 640 }}>
              <thead><tr><th>Run</th><th>Story</th><th>Result</th><th>Open</th></tr></thead>
              <tbody>
                {runs.loading && Array.from({ length: 4 }, (_, i) => <tr key={i}><td colSpan={4}><Skeleton h={16} /></td></tr>)}
                {(runs.data ?? []).slice(0, runLimit).map((r) => (
                  <tr key={r.run_id}>
                    <td className="mono" style={{ overflowWrap: "anywhere" }}>{r.run_id}</td>
                    <td>{r.story}</td>
                    <td><Chip kind={r.ok ? "ok" : "fail"}>{r.ok ? "PASSED" : "FAILED"}</Chip></td>
                    <td style={{ whiteSpace: "nowrap" }}><a href={`#/run/replay/${r.run_id}`}>Replay</a> · <a href={`#/evidence/${r.run_id}`}>Evidence</a></td>
                  </tr>
                ))}
                {runs.data && runs.data.length === 0 && <tr><td colSpan={4} className="muted">No saved runs yet.</td></tr>}
              </tbody>
            </table>
          </div>
          {runs.data && runs.data.length > runLimit && <div style={{ padding: 12, textAlign: "center" }}><button type="button" className="btn sm" onClick={() => setRunLimit((n) => n + 50)}>Show more ({runs.data.length - runLimit} left)</button></div>}
        </div>
        </div></div>
      </section>

      <footer className="row small muted" style={{ marginTop: 64, paddingTop: 24, borderTop: "1px solid var(--line)", gap: "12px 24px" }}>
        <span>Read from stories/*.yaml through the console API. A story is <b style={{ color: "var(--ink)" }}>prototype</b> when any block it uses is a prototype, otherwise <b style={{ color: "var(--ink)" }}>built</b>.</span>
        <span><b style={{ color: "var(--ink)" }}>Built</b> = finished to its plan and checked in the emulator. <b style={{ color: "var(--ink)" }}>Prototype</b> = shown working in the emulator, but with known limits listed in its phase report. Neither is proven on real hardware.</span>
        <span>Step counts include the pauses for the narrator. Emulated, not real hardware.</span>
      </footer>
    </div>
  );
}

function MiniStat({ v, l }: { v?: number; l: string }) {
  return <div className="card tight" style={{ padding: "14px 16px" }}><div style={{ fontSize: 28, fontWeight: 700, letterSpacing: "-1px" }}>{v == null ? <Skeleton h={30} w={48} /> : v}</div><div style={{ fontSize: 12.5, color: "var(--ink2)" }}>{l}</div></div>;
}

function FamilyCard({ f, t, latest, blockMap, busy, onRun }: { f: Family; t: Tone | "navy"; latest: Map<string, RunInfo>; blockMap: Map<string, BlockInfo>; busy: string; onRun: (file: string) => void }) {
  const idStyle: CSSProperties = { fontFamily: "var(--mono)", fontSize: 12, fontWeight: 600, padding: "4px 9px", borderRadius: 8, background: gc(t, "T"), color: gc(t, "I") };
  return (
    <article className="lib-card lift" style={{ boxShadow: `inset 0 3px 0 ${gc(t)}` }} title={f.parent.audience_note ?? undefined}>
      <div className="row" style={{ gap: 8, flexWrap: "nowrap" }}>
        <span style={idStyle}>{f.label}</span>
        {f.saved && <span style={{ display: "inline-flex", alignItems: "center", gap: 6, fontSize: 11.5, fontWeight: 600, padding: "4px 9px", borderRadius: 9999, background: "var(--blueT)", color: "var(--blue)" }}><span style={{ position: "relative", width: 7, height: 7, display: "inline-block" }}><span className="ping" style={{ position: "absolute", inset: 0, borderRadius: 9999, background: "var(--blue)" }} /><span style={{ position: "absolute", inset: 0, borderRadius: 9999, background: "var(--blue)" }} /></span>saved run</span>}
        <span style={{ flex: 1 }} />
        <Chip kind={f.status}>{f.status === "built" ? "Built" : "Prototype"}</Chip>
      </div>
      <h3 style={{ fontSize: 16, lineHeight: 1.35, fontWeight: 600, letterSpacing: "-.2px", margin: "14px 0 0" }}>{cleanTitle(f.parent.title)}</h3>
      {f.files.some((s) => /lane-i2c|three-lane-failover|e41b-lane/.test(s.story)) && <p className="small" style={{ margin: "8px 0 0", color: "var(--warnI)" }}>Known limit: the emulated I²C lane sometimes stalls during bring-up; the bench redoes the set-up. Cause not found (3 attempts).</p>}
      <div style={{ marginTop: "auto" }}>
        {f.files.map((s) => {
          const run = latest.get(s.story);
          const hard = /-hardened$/.test(s.story);
          const st = storyStatus(s, blockMap);
          return (
            <div key={s.file} className="lib-file">
              <span className="mono" style={{ fontSize: 11.5, fontWeight: 600, color: "var(--ink2)", minWidth: 0, overflowWrap: "anywhere" }} title={cleanTitle(s.title)}>
                {storyLabel(s.story) || s.story}{hard ? " · hardened" : ""}
              </span>
              <span className="mono faint" style={{ fontSize: 11 }}>{s.steps} steps{st !== f.status ? ` · ${st}` : ""}</span>
              <span style={{ flex: 1 }} />
              {!run && s.story.startsWith("soak-") && <span className="tiny faint" title="These are pieces of the 22-hour soak; its result is on the Soak page">no replay · see Soak page</span>}
              {run && <a className="lib-replay gbtn" href={`#/run/replay/${run.run_id}`} data-testid={`replay-${s.story}`} >Replay<svg viewBox="0 0 24 24" width="11" height="11" aria-hidden="true"><path d="M7 4.5v15l12-7.5z" fill="#fff" /></svg></a>}
              {STATIC
                ? <button type="button" className="btn sm lib-run" disabled data-testid={`run-${s.story}`} title={`Run live (switched off): ${STATIC_NOTE}`} aria-label={`Run ${s.story} live (switched off)`}>Run live</button>
                : <button type="button" className="btn sm lib-run" disabled={!!busy} onClick={() => onRun(s.file)} data-testid={`run-${s.story}`} aria-label={`Run ${s.story} live`}>{busy === s.file ? <><span className="spinner" style={{ width: 13, height: 13 }} />Starting…</> : "Run live"}</button>}
            </div>
          );
        })}
      </div>
    </article>
  );
}
