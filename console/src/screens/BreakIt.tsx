/** BreakIt.tsx — Break it: two saved runs of the same situation side by side, one with the safeguard and one with something broken or taken away.
 *  Plain English: pick a pair and see, from the recorded traces only, how the runs differ: their numbers, their route and every hop that changed.
 *  Links: canvas board "Stories · Break it"; docs/adr/0054-console-from-canvas.md */
import { useMemo, useState, type CSSProperties } from "react";
import { api } from "../api";
import { Bar, CardsSkeleton, Chip, Empty, ErrorBox, PageHead, Section, Skeleton, tone, type Tone } from "../ui/kit";
import { load, useData } from "../ui/useData";
import type { NodeInfo, RunInfo, TraceEvent } from "../types";

/** The pairs this screen knows how to read. Which run is which is decided from the saved traces, never typed in. */
interface Pair { key: string; label: string; what: string; plane: string; t: Tone; icon: "forge" | "restart" | "key";
  base: { story: string; name: string; not?: RegExp }; broke: { story: string; name: string; match?: RegExp }; outcome: RegExp }
const PAIRS: Pair[] = [
  { key: "forged", label: "A forged part, with and without the identity check", plane: "Trust", t: "tru", icon: "forge",
    what: "The same part with a copied certificate is plugged in. One build asks it to prove who it is; the other build never asks.",
    base: { story: "forged-part-refused", name: "Fixed build", not: /NO provisioned trust anchors/ }, broke: { story: "forged-part-refused", name: "Unfixed build", match: /NO provisioned trust anchors/ },
    outcome: /^device\.use .* is (DENY|ALLOW)/ },
  { key: "restart", label: "The BMC restarts: prepared or the classic way", plane: "Lifecycle", t: "lif", icon: "restart",
    what: "The BMC goes away for its own restart while a model rack keeps running. Prepared: safe fans and a host watchdog. Classic: nothing.",
    base: { story: "e38-bmc-restart-prepared", name: "Prepared" }, broke: { story: "e37-bmc-restart-classic", name: "Classic" },
    outcome: /^The BMC is back after/ },
  { key: "tpm", label: "The ledger key's TPM is cleared, or removed", plane: "Shield", t: "shi", icon: "key",
    what: "The evidence key lives in an emulated TPM. Two runs take the TPM away in two different ways; the BMC must keep working safely in both.",
    base: { story: "e42-tpm-ledger-key", name: "TPM cleared", not: /tpm-removed/ }, broke: { story: "e42-tpm-ledger-key", name: "TPM removed", match: /tpm-removed/ },
    outcome: /^Key source after 'tpm-(cleared|removed)'/ },
];

const STEPISH = /^step \d+ started$|^passed$|^failed$/;
const significant = (e: TraceEvent) => (e.kind === "decision" || e.kind === "result" || e.kind === "error" || e.status === "fail") && !STEPISH.test(e.result ?? "");
const norm = (s: string) => s.replace(/\d+(\.\d+)?/g, "#").replace(/\s+/g, " ").trim();
const ms = (v: number) => (v < 1000 ? `${Math.round(v)} ms` : `${(v / 1000).toFixed(1)} s`);
const when = (id: string) => { const m = /^(\d{4})(\d{2})(\d{2})T(\d{2})(\d{2})/.exec(id); return m ? `${m[1]}-${m[2]}-${m[3]} ${m[4]}:${m[5]} UTC` : id; };
const newest = (rs: RunInfo[]) => [...rs].sort((a, b) => b.run_id.localeCompare(a.run_id));
const trace = (id: string) => load(`trace:${id}`, () => api.trace(id)).then((t) => t.events);
const hay = (ev: TraceEvent[]) => ev.map((e) => `${e.title_plain} ${e.result}`).join("\n");

/** Chooses the two runs of a pair from the saved runs (reading traces where the story is the same) and loads both traces. */
async function resolve(p: Pair, runs: RunInfo[]) {
  const pick = async (side: Pair["base"] | Pair["broke"], cands: RunInfo[], exclude?: string) => {
    for (const r of newest(cands)) {
      if (r.run_id === exclude) continue;
      const ev = await trace(r.run_id);
      const h = hay(ev);
      if ("match" in side && side.match && !side.match.test(h)) continue;
      if ("not" in side && side.not && side.not.test(h)) continue;
      return { run: r, events: ev };
    }
    return null;
  };
  const broke = await pick(p.broke, runs.filter((r) => r.story === p.broke.story));
  const base = await pick(p.base, runs.filter((r) => r.story === p.base.story), broke?.run.run_id);
  return base && broke ? { base, broke } : null;
}

/** Longest-common-subsequence alignment of the two runs' significant hops (numbers ignored when matching). */
function diffRows(a: TraceEvent[], b: TraceEvent[]) {
  const A = a.filter(significant).slice(0, 120), B = b.filter(significant).slice(0, 120);
  const ka = A.map((e) => norm(e.title_plain)), kb = B.map((e) => norm(e.title_plain));
  const L = Array.from({ length: A.length + 1 }, () => new Array<number>(B.length + 1).fill(0));
  for (let i = A.length - 1; i >= 0; i--) for (let j = B.length - 1; j >= 0; j--) L[i][j] = ka[i] === kb[j] ? L[i + 1][j + 1] + 1 : Math.max(L[i + 1][j], L[i][j + 1]);
  const rows: { l?: TraceEvent; r?: TraceEvent; kind: "same" | "changed" | "left" | "right" }[] = [];
  let i = 0, j = 0;
  while (i < A.length || j < B.length) {
    if (i < A.length && j < B.length && ka[i] === kb[j]) { rows.push({ l: A[i], r: B[j], kind: A[i].title_plain === B[j].title_plain && A[i].status === B[j].status ? "same" : "changed" }); i++; j++; }
    else if (j < B.length && (i >= A.length || L[i][j + 1] >= L[i + 1][j])) { rows.push({ r: B[j++], kind: "right" }); }
    else rows.push({ l: A[i++], kind: "left" });
  }
  return rows;
}

function Icon({ k }: { k: Pair["icon"] }) {
  if (k === "forge") return <svg viewBox="0 0 48 48" width="44" height="44" aria-hidden="true"><rect x="4" y="7" width="32" height="25" rx="4" fill="#fff" stroke="#d6d2cc" strokeWidth="1.5" /><path d="M9 14h17M9 19h12M9 24h8" stroke="#b9b3ac" strokeWidth="2.5" strokeLinecap="round" /><circle cx="33" cy="27" r="9" fill="#6d4fe8" /><text x="33" y="31.5" fontSize="12" fontWeight="700" textAnchor="middle" fill="#fff" fontFamily="sans-serif">?</text></svg>;
  if (k === "key") return <svg viewBox="0 0 48 48" width="44" height="44" aria-hidden="true"><rect x="10" y="20" width="28" height="20" rx="5" fill="#cf3a23" /><path d="M16 20v-5a8 8 0 0 1 16 0v5" stroke="#a8260f" strokeWidth="4" fill="none" strokeLinecap="round" /><circle cx="24" cy="29" r="3.5" fill="#fff" /><path d="M24 31v4" stroke="#fff" strokeWidth="2.5" strokeLinecap="round" /></svg>;
  return <svg viewBox="0 0 48 48" width="44" height="44" aria-hidden="true"><path d="M36 19a13 13 0 0 0-23.5-3" stroke="#22b573" strokeWidth="5" strokeLinecap="round" fill="none" /><path d="M12 27a13 13 0 0 0 23.5 3" stroke="#0b6e43" strokeWidth="5" strokeLinecap="round" fill="none" /><path d="M10 9v8h8" stroke="#22b573" strokeWidth="5" strokeLinecap="round" strokeLinejoin="round" fill="none" /><path d="M38 37v-8h-8" stroke="#0b6e43" strokeWidth="5" strokeLinecap="round" strokeLinejoin="round" fill="none" /></svg>;
}

const ROW_STYLE: Record<string, CSSProperties> = {
  same: { background: "var(--card2)", border: "1px solid var(--line)" },
  changed: { background: "var(--facT)", border: "1px solid rgba(255,177,16,.45)" },
  left: { background: "var(--muteT)", border: "1px solid var(--line2)" },
  right: { background: "var(--okT)", border: "1px solid var(--line)" },
};

function Comparison({ p, runs, nodes }: { p: Pair; runs: RunInfo[]; nodes: Record<string, NodeInfo> }) {
  const res = useData(`breakit:${p.key}:${runs.length}`, () => resolve(p, runs));
  const view = useMemo(() => {
    const d = res.data;
    if (!d) return null;
    const stats = (ev: TraceEvent[]) => ({ hops: ev.length, fails: ev.filter((e) => e.status === "fail").length, decisions: ev.filter((e) => e.kind === "decision").length, len: ev.length ? ev[ev.length - 1].t_ms - ev[0].t_ms : 0 });
    const a = stats(d.base.events), b = stats(d.broke.events);
    const out = (ev: TraceEvent[]) => { const e = [...ev].reverse().find((x) => p.outcome.test(x.title_plain)) ?? [...ev].reverse().find(significant); return e ? e.title_plain : "—"; };
    const route = (ev: TraceEvent[]) => {
      const seen: { id: string; fail: boolean }[] = [];
      for (const e of ev) for (const id of [e.from, e.to]) { const s = seen.find((x) => x.id === id); if (!s) seen.push({ id, fail: e.status === "fail" && id === e.to }); else if (e.status === "fail" && id === e.to) s.fail = true; }
      return seen.slice(0, 10);
    };
    const rows = diffRows(d.base.events, d.broke.events);
    const t0a = d.base.events[0]?.t_ms ?? 0, t0b = d.broke.events[0]?.t_ms ?? 0;
    const differ = rows.filter((r) => r.kind !== "same").slice(0, 4).map((r) =>
      r.kind === "right" ? `Only with ${p.broke.name}: ${r.r!.title_plain}` : r.kind === "left" ? `Only with ${p.base.name}: ${r.l!.title_plain}` : `${p.base.name}: ${r.l!.title_plain} · ${p.broke.name}: ${r.r!.title_plain}`);
    return { a, b, outA: out(d.base.events), outB: out(d.broke.events), routeA: route(d.base.events), routeB: route(d.broke.events), rows, t0a, t0b, differ };
  }, [res.data, p]);

  if (res.loading) return <div style={{ display: "grid", gap: 12, marginTop: 16 }}><Skeleton h={56} r={16} /><CardsSkeleton n={4} h={110} /><Skeleton h={260} r={22} /></div>;
  if (res.error) return <ErrorBox error={res.error} />;
  if (!res.data || !view) return <Empty testid="breakit-pair-missing">The two saved runs for this pair are not here.</Empty>;
  const { base, broke } = res.data;
  const metrics = [
    { label: "Hops recorded", a: view.a.hops, b: view.b.hops, f: String },
    { label: "Hops that failed", a: view.a.fails, b: view.b.fails, f: String },
    { label: "Decisions made", a: view.a.decisions, b: view.b.decisions, f: String },
    { label: "Run length", a: view.a.len, b: view.b.len, f: ms },
  ];
  const lab = (id: string) => nodes[id]?.label ?? id;
  const Route = ({ r, name, bad }: { r: { id: string; fail: boolean }[]; name: string; bad?: boolean }) => (
    <div style={{ display: "flex", alignItems: "center", gap: 8, flexWrap: "wrap" }}>
      <span style={{ width: 110, fontSize: 12.5, fontWeight: 600, color: bad ? "var(--badI)" : "var(--ink2)" }}>{name}</span>
      {r.map((s, i) => (
        <span key={s.id} className="pop" style={{ display: "inline-flex", alignItems: "center", gap: 8, animationDelay: `${i * 0.05}s` }}>
          <span style={{ fontSize: 12.5, fontWeight: 600, padding: "5px 10px", borderRadius: 10, background: s.fail ? "var(--badT)" : "var(--card2)", color: s.fail ? "var(--badI)" : "var(--ink)", border: `1px solid ${s.fail ? "var(--bad)" : "var(--line)"}` }}>{lab(s.id)}</span>
          {i < r.length - 1 && <svg viewBox="0 0 16 16" width="12" height="12" aria-hidden="true"><path d="M3 8h9M9 4l4 4-4 4" stroke="var(--ink3)" strokeWidth="2" fill="none" strokeLinecap="round" strokeLinejoin="round" /></svg>}
        </span>
      ))}
    </div>
  );
  return (
    <div className="fade">
      <div className="card tight row" style={{ marginTop: 16, gap: 10 }}>
        <span style={{ fontWeight: 600 }}>{p.label}</span>
        <span className="mono small" style={{ padding: "4px 9px", borderRadius: 8, background: "var(--muteT)", color: "var(--ink2)", overflowWrap: "anywhere" }}>{p.base.name} {base.run.run_id}</span>
        <span className="small muted">vs</span>
        <span className="mono small" style={{ padding: "4px 9px", borderRadius: 8, background: "var(--badT)", color: "var(--badI)", overflowWrap: "anywhere" }}>{p.broke.name} {broke.run.run_id}</span>
        <span style={{ flex: 1 }} />
        <span className="small muted">recorded {when(broke.run.run_id)} · emulated, not real hardware</span>
        <Chip kind={base.run.ok && broke.run.ok ? "ok" : "bad"}>{base.run.ok && broke.run.ok ? "both saved runs passed" : "a saved run failed"}</Chip>
      </div>

      <div className="grid g220" style={{ marginTop: 16 }}>
        {metrics.map((m) => {
          const max = Math.max(m.a, m.b, 1);
          return (
            <div key={m.label} className="card tight rise">
              <div className="small muted" style={{ fontWeight: 500 }}>{m.label}</div>
              <div style={{ display: "grid", gap: 10, marginTop: 14 }}>
                {[[p.base.name, m.a, "lif"], [p.broke.name, m.b, "bad"]].map(([n, v, t]) => (
                  <div key={String(n)} style={{ display: "grid", gridTemplateColumns: "90px minmax(0,1fr) auto", gap: 10, alignItems: "center" }}>
                    <span className="tiny" style={{ color: t === "bad" ? "var(--badI)" : "var(--ink2)", fontWeight: t === "bad" ? 600 : 400 }}>{n}</span>
                    <Bar pct={(Number(v) / max) * 100} t={t as Tone} h={12} />
                    <span className="mono" style={{ fontSize: 13, fontWeight: 600 }}>{m.f(Number(v))}</span>
                  </div>
                ))}
              </div>
            </div>
          );
        })}
        <div className="rise" style={{ padding: 18, borderRadius: 18, background: "#02093a", color: "#fff" }}>
          <div className="small" style={{ color: "rgba(255,255,255,.75)", fontWeight: 500 }}>Outcome, from the trace</div>
          <div className="tiny" style={{ color: "rgba(255,255,255,.7)", marginTop: 12 }}>{p.base.name}</div>
          <div style={{ fontSize: 14.5, fontWeight: 600, overflowWrap: "anywhere" }}>{view.outA}</div>
          <div className="tiny" style={{ color: "#ffb110", marginTop: 10 }}>{p.broke.name}</div>
          <div style={{ fontSize: 14.5, fontWeight: 600, overflowWrap: "anywhere" }}>{view.outB}</div>
        </div>
      </div>

      <div className="card rise" style={{ marginTop: 16 }}>
        <div style={{ fontSize: 15, fontWeight: 600 }}>The route each run took</div>
        <div className="small muted" style={{ marginTop: 2 }}>Stops in the order they first appear. A red stop is where a hop failed.</div>
        <div style={{ display: "grid", gap: 14, marginTop: 16 }}>
          <Route r={view.routeA} name={p.base.name} />
          <Route r={view.routeB} name={p.broke.name} bad />
        </div>
      </div>

      <div style={{ marginTop: 16, display: "flex", flexWrap: "wrap", gap: 16, alignItems: "start" }}>
        <div className="card rise" style={{ flex: "999 1 640px", minWidth: 0 }}>
          <div className="row" style={{ gap: 12 }}>
            <span style={{ fontSize: 15, fontWeight: 600 }}>Hop-by-hop difference</span>
            <span style={{ flex: 1 }} />
            <span className="tiny muted" style={{ display: "flex", gap: 12, flexWrap: "wrap" }}>
              {[["same", "var(--muteT)"], ["changed", "var(--fac)"], [`only ${p.broke.name}`, "var(--ok)"], [`only ${p.base.name}`, "var(--ink3)"]].map(([l, c]) => (
                <span key={l} className="row" style={{ gap: 5 }}><span style={{ width: 10, height: 10, borderRadius: 3, background: c, border: "1px solid var(--line2)" }} />{l}</span>
              ))}
            </span>
          </div>
          <div className="small muted" style={{ marginTop: 4 }}>Decisions, results and failures only; numbers are ignored when matching hops.</div>
          <div className="scrollx" style={{ marginTop: 12 }}>
            <div style={{ minWidth: 560, display: "grid", gap: 6 }}>
              <div style={{ display: "grid", gridTemplateColumns: "minmax(0,1fr) 28px minmax(0,1fr)", gap: 10, fontSize: 12, fontWeight: 600, color: "var(--ink2)" }}>
                <span>{p.base.name}</span><span /><span>{p.broke.name}</span>
              </div>
              {view.rows.slice(0, 60).map((r, i) => {
                const cell = (e: TraceEvent | undefined, t0: number, side: "l" | "r") => e ? (
                  <div style={{ display: "flex", gap: 8, alignItems: "baseline", padding: "7px 10px", borderRadius: 10, fontSize: 12.5, ...ROW_STYLE[r.kind === "same" || r.kind === "changed" ? r.kind : side === "l" ? "left" : "right"] }}>
                    <span className="mono faint" style={{ fontSize: 11, minWidth: 54 }}>{ms(e.t_ms - t0)}</span>
                    <span style={{ flex: 1, minWidth: 0, overflowWrap: "anywhere" }}>{e.title_plain}</span>
                    {e.status === "fail" && <span className="mono" style={{ fontSize: 10, fontWeight: 600, padding: "2px 6px", borderRadius: 6, background: "var(--bad)", color: "#fff" }}>FAIL</span>}
                    {e.status === "skipped" && <span className="mono" style={{ fontSize: 10, fontWeight: 600, padding: "2px 6px", borderRadius: 6, background: "var(--ink3)", color: "#fff" }}>SKIPPED</span>}
                  </div>) : <div style={{ border: "1px dashed var(--line)", borderRadius: 10 }} />;
                return (
                  <div key={i} style={{ display: "grid", gridTemplateColumns: "minmax(0,1fr) 28px minmax(0,1fr)", gap: 10, alignItems: "stretch" }}>
                    {cell(r.l, view.t0a, "l")}
                    <span style={{ display: "flex", alignItems: "center", justifyContent: "center", fontSize: 12, fontWeight: 700, color: r.kind === "same" ? "var(--ink3)" : r.kind === "changed" ? "var(--facI)" : "var(--ink2)" }}>{r.kind === "same" ? "=" : r.kind === "changed" ? "≠" : r.kind === "right" ? "+" : "−"}</span>
                    {cell(r.r, view.t0b, "r")}
                  </div>
                );
              })}
              {view.rows.length > 60 && <div className="small muted">{view.rows.length - 60} more rows in the two runs; open them in the Journey player.</div>}
            </div>
          </div>
        </div>
        <aside className="rise d1" style={{ flex: "1 1 340px", minWidth: 0, display: "flex", flexDirection: "column", gap: 14 }}>
          <div style={{ padding: 22, borderRadius: 22, background: "var(--facT)" }}>
            <div className="row" style={{ gap: 10 }}><span className="bob" style={{ display: "flex" }}><svg viewBox="0 0 24 24" width="24" height="24" aria-hidden="true"><path d="M13 2L4 14h7l-1 8 9-12h-7z" fill="#ffb110" stroke="#e89d01" strokeWidth="1.2" strokeLinejoin="round" /></svg></span><span style={{ fontSize: 16, fontWeight: 700, color: "var(--facI)" }}>What the system did differently</span></div>
            <ol style={{ margin: "14px 0 0", padding: 0, listStyle: "none", display: "grid", gap: 10 }}>
              {view.differ.length === 0 ? <li className="small muted">The two runs made the same decisions.</li> : view.differ.map((t, i) => (
                <li key={i} style={{ display: "flex", gap: 10, alignItems: "start", fontSize: 14, lineHeight: 1.45 }}>
                  <span className="mono" style={{ flex: "none", fontSize: 12, fontWeight: 600, width: 24, height: 24, borderRadius: 8, background: "var(--fac)", color: "#2b1b00", display: "flex", alignItems: "center", justifyContent: "center" }}>{i + 1}</span>
                  <span style={{ overflowWrap: "anywhere" }}>{t}</span>
                </li>
              ))}
            </ol>
            <div className="tiny faint" style={{ marginTop: 10 }}>Worked out from the two saved traces, first differences first.</div>
          </div>
          <a className="btn primary" href={`#/run/replay/${broke.run.run_id}`}><svg viewBox="0 0 24 24" width="14" height="14" aria-hidden="true"><path d="M7 4.5v15l12-7.5z" fill="#fff" /></svg>Replay the {p.broke.name.toLowerCase()} run</a>
          <a className="btn" href={`#/run/replay/${base.run.run_id}`}>Replay the {p.base.name.toLowerCase()} run</a>
          <a className="btn ghost" href={`#/evidence/${broke.run.run_id}`}>See the evidence ledger</a>
        </aside>
      </div>
    </div>
  );
}

export default function BreakIt() {
  const runs = useData("runs", api.runs);
  const nodes = useData<Record<string, NodeInfo>>("nodes", api.nodes).data ?? {};
  const [pick, setPick] = useState<string | null>(null);
  const [story, setStory] = useState("");
  const [sq, setSq] = useState("");
  const [sp, setSp] = useState(0);
  const list = runs.data ?? [];
  const avail = useMemo(() => PAIRS.filter((p) => {
    const a = list.filter((r) => r.story === p.base.story).length, b = list.filter((r) => r.story === p.broke.story).length;
    return p.base.story === p.broke.story ? a >= 2 : a >= 1 && b >= 1;
  }), [list]);
  const cur = avail.find((p) => p.key === pick) ?? avail[0];
  const stories = useMemo(() => [...new Set(list.map((r) => r.story))].sort(), [list]);
  const shown = newest(list.filter((r) => r.story === story));
  const filteredStories = stories.filter((x) => x.toLowerCase().includes(sq.trim().toLowerCase()));
  const spages = Math.max(1, Math.ceil(filteredStories.length / 10));

  return (
    <div className="page">
      <PageHead eyebrow="Stories · Break it" title="Break it on purpose." highlight="Watch it cope." hl="fac"
        lede="Each card puts two saved runs side by side: one where the safeguard is in place, one where something is broken or taken away. Only pairs with both saved runs appear; nothing is generated and nothing is live.">
        <div style={{ marginTop: 14 }}><Chip kind="emu"><span className="dot" style={{ width: 8, height: 8, background: "var(--ink3)" }} />RECORDED RUNS · EMULATED</Chip></div>
      </PageHead>

      <Section first>
        {runs.loading ? <CardsSkeleton n={3} h={200} /> : runs.error ? <ErrorBox error={runs.error} /> : avail.length === 0 ? <Empty testid="breakit-no-pairs">No pair of saved runs is here yet. The list of all runs below still works.</Empty> : (
          <div className="grid g260">
            {avail.map((p, i) => {
              const on = p === cur;
              return (
                <button key={p.key} type="button" className={`lift rise d${i + 1}`} aria-pressed={on} onClick={() => setPick(p.key)}
                  style={{ textAlign: "left", display: "flex", flexDirection: "column", alignItems: "stretch", padding: 22, borderRadius: 22, minHeight: 0, background: on ? tone(p.t).t : "var(--card)", border: `1.5px solid ${on ? tone(p.t).c : "var(--line)"}`, boxShadow: on ? "var(--sh)" : "none" }}>
                  <span style={{ display: "flex", alignItems: "start", justifyContent: "space-between", width: "100%" }}>
                    <Icon k={p.icon} />
                    <span className="chip" style={{ background: "var(--card)", color: tone(p.t).i }}>{p.plane}</span>
                  </span>
                  <span style={{ fontSize: 19, fontWeight: 700, letterSpacing: "-.4px", marginTop: 16, color: "var(--ink)", lineHeight: 1.25 }}>{p.label}</span>
                  <span className="small muted" style={{ lineHeight: 1.5, marginTop: 6, fontSize: 14 }}>{p.what}</span>
                  <span style={{ marginTop: 14, fontSize: 13, fontWeight: 600, color: on ? tone(p.t).i : "var(--blue)" }}>{on ? "Showing below" : "Compare these two runs →"}</span>
                </button>
              );
            })}
          </div>
        )}
        {cur && runs.data && <Comparison key={cur.key} p={cur} runs={runs.data} nodes={nodes} />}
      </Section>

      <Section eyebrow="Every saved run" title="All runs of one story" lede="Pick a story to list every saved run of it, the clean run and any where something was broken. Open one as a replay, or compare two.">
        <div className="card" style={{ padding: 16 }} data-testid="breakit-picker">
          <div className="row" style={{ gap: 10, justifyContent: "space-between" }}>
            <input type="search" placeholder="Search stories" aria-label="Search stories" value={sq} onChange={(e) => { setSq(e.target.value); setSp(0); }} style={{ flex: "1 1 240px", maxWidth: 360 }} />
            <span className="small muted">{filteredStories.length} stories · page {sp + 1} of {spages}</span>
            {runs.loading && <span className="spinner" />}
          </div>
          <div style={{ display: "flex", flexWrap: "wrap", gap: 8, marginTop: 12 }}>
            {filteredStories.slice(sp * 10, sp * 10 + 10).map((s) => (
              <button key={s} type="button" className="btn sm" aria-pressed={story === s} data-testid={`breakit-story-${s}`} onClick={() => setStory(s)}
                style={story === s ? { background: "var(--blue)", color: "#fff", borderColor: "transparent" } : undefined}>{s}</button>
            ))}
            {filteredStories.length === 0 && <span className="small muted">No story matches.</span>}
          </div>
          <div className="row" style={{ justifyContent: "flex-end", gap: 8, marginTop: 12 }}>
            <button type="button" className="btn sm" disabled={sp === 0} onClick={() => setSp(sp - 1)}>← Previous</button>
            <button type="button" className="btn sm" disabled={sp >= spages - 1} onClick={() => setSp(sp + 1)}>Next →</button>
          </div>
        </div>
        {story && (
          <div className="card scrollx fade" style={{ marginTop: 14, padding: 8 }}>
            <table data-testid="breakit-runs"><thead><tr><th>Run</th><th>Result</th><th>Saved</th><th /></tr></thead><tbody>
              {shown.map((r, i) => (
                <tr key={r.run_id}>
                  <td className="mono" style={{ overflowWrap: "anywhere" }}>{r.run_id}</td>
                  <td><Chip kind={r.ok ? "ok" : "bad"}>{r.ok ? "passed" : "failed"}</Chip></td>
                  <td className="small">{r.date.slice(0, 16).replace("T", " ")}</td>
                  <td style={{ whiteSpace: "nowrap" }}><a href={`#/run/replay/${r.run_id}`}>Replay</a>{i > 0 && <> · <a href={`#/compare/${shown[0].run_id}/${r.run_id}`}>Compare with newest</a></>}</td>
                </tr>))}
            </tbody></table>
          </div>
        )}
      </Section>
    </div>
  );
}
