/** WhatItTook.tsx — what exists now (counted from the files), how it was built phase by phase, and the mistakes that cost time.
 *  Plain English: the effort behind the demo, counted rather than claimed.
 *  Links: design canvas board Effort, src/content/effort.ts, docs/adr/0054-console-from-canvas.md */
import { useMemo } from "react";
import { api } from "../api";
import { useData } from "../ui/useData";
import { CardsSkeleton, Chip, CountUp, ErrorBox, PageHead, Section, Skeleton, Source, Stat, planeTone, tone } from "../ui/kit";
import { CLOUD_SPEND, FAILS, FAILS_SOURCE, PHASES, PHASES_SOURCE, REUSE, REUSE_SOURCE } from "../content/effort";

const FACTS: [string, string, string][] = [
  ["blocks", "Blocks", "drop-in steps with a manifest and a README"], ["stories", "Story files", "every test is a story"],
  ["saved_runs", "Saved runs here", "run bundles this console can replay"], ["evidence_bundles", "Evidence bundles", "curated run bundles in evidence/"],
  ["adrs", "Decision records", "docs/adr"], ["phases_closed", "Phase reports", "docs/phases/*/REPORT.md"],
];

export default function WhatItTook() {
  const facts = useData("facts", api.facts);
  const blocks = useData("blocks", api.blocks);
  const planes = useMemo(() => {
    const m = new Map<string, { b: number; p: number }>();
    for (const b of blocks.data ?? []) { const k = b.id.split("/")[0]; const x = m.get(k) ?? { b: 0, p: 0 }; if (b.status === "built") x.b++; else x.p++; m.set(k, x); }
    return [...m.entries()].map(([name, v]) => ({ name, ...v, n: v.b + v.p })).sort((a, b) => b.n - a.n);
  }, [blocks.data]);
  const maxN = Math.max(1, ...planes.map((p) => p.n));
  const built = planes.reduce((a, p) => a + p.b, 0), proto = planes.reduce((a, p) => a + p.p, 0);
  const reuseTotal = REUSE.reduce((a, r) => a + r.n, 0);

  return (
    <div className="page">
      <PageHead eyebrow="What it took" title="Not an easy fix." highlight="Here's why." hl="tru"
        lede="What exists now, counted from the project's own files, how it was built over the phases, and the mistakes that cost time on the way." />
      {facts.error ? <div style={{ marginTop: 20 }}><ErrorBox error={facts.error} /></div> : null}

      <Section first testid="facts">
        {facts.loading ? <CardsSkeleton n={6} h={110} /> : (
          <div className="grid g220">
            {FACTS.map(([k, l, s], i) => (
              <div key={k} className={`rise d${Math.min(6, i + 1)}`}>
                <Stat value={<span data-testid={"fact-" + k}>{facts.data?.[k] !== undefined ? <CountUp to={facts.data[k]} /> : "–"}</span>} label={l} sub={k === "blocks" && built + proto ? `${built} built · ${proto} prototype` : s} />
              </div>
            ))}
            <div className="rise d6"><Stat value={CLOUD_SPEND.value} label="Cloud spend, all phases" sub={CLOUD_SPEND.sub} /></div>
          </div>
        )}
      </Section>

      <div className="grid g2" style={{ marginTop: 16 }}>
        <div className="card">
          <div className="row" style={{ justifyContent: "space-between" }}><h3 className="h3">Blocks by plane</h3><span className="row tiny faint" style={{ gap: 12 }}><span className="row" style={{ gap: 5 }}><span className="dot" style={{ background: "var(--ok)" }} />built</span><span className="row" style={{ gap: 5 }}><span className="dot" style={{ background: "var(--warn)" }} />prototype</span></span></div>
          {blocks.loading ? <Skeleton h={220} style={{ marginTop: 14 }} /> : (
            <div className="stack" style={{ gap: 8, marginTop: 14 }}>
              {planes.map((p) => (
                <div key={p.name} className="row" style={{ flexWrap: "nowrap", gap: 10 }}>
                  <span className="row small" style={{ width: 92, gap: 6, flex: "none" }}><span className="dot" style={{ background: tone(planeTone(p.name)).c, width: 8, height: 8 }} />{p.name}</span>
                  <div style={{ flex: 1, display: "flex", height: 14, borderRadius: 9999, overflow: "hidden", background: "var(--muteT)" }}>
                    <div style={{ width: `${p.n / maxN * 100}%`, display: "flex" }} className="grow">
                      <i style={{ width: `${p.b / p.n * 100}%`, background: "var(--ok)" }} /><i style={{ flex: 1, background: "var(--warn)" }} />
                    </div>
                  </div>
                  <span className="mono small" style={{ width: 24, textAlign: "right" }}>{p.n}</span>
                </div>
              ))}
            </div>
          )}
        </div>
        <div className="card">
          <h3 className="h3">Reused versus built</h3>
          <div className="tiny faint" style={{ marginTop: 4 }}>Decisions in the reuse register</div>
          <div style={{ display: "flex", height: 40, borderRadius: 12, overflow: "hidden", marginTop: 14 }} role="img" aria-label={REUSE.map((r) => `${r.n} ${r.label}`).join(", ")}>
            {REUSE.map((r, i) => <div key={r.label} className={`grow d${i + 1}`} style={{ width: `${r.n / reuseTotal * 100}%`, background: tone(r.t).c, color: r.t === "fac" || r.t === "lif" ? "#191918" : "#fff", display: "flex", alignItems: "center", justifyContent: "center", fontWeight: 700, fontSize: 13 }}>{r.n}</div>)}
          </div>
          <div className="grid g220" style={{ gap: 8, marginTop: 12 }}>{REUSE.map((r) => <span key={r.label} className="row small" style={{ gap: 6 }}><span className="dot" style={{ background: tone(r.t).c }} />{r.label}</span>)}</div>
          <p className="small muted" style={{ marginTop: 14 }}>Upstream code is never edited in place: changes live as patches applied through our own layer.</p>
          <p className="tiny faint">Source: {REUSE_SOURCE}</p>
        </div>
      </div>

      <Section eyebrow="How it was built" title="Twelve phases: P00 to P09 closed, P10 built and awaiting sign-off"
        lede="Actual dates from the phase tags. The phases closed between 20 October and 3 November 2026; the last phase (P10) is built and waits for sign-off.">
        <div className="card" style={{ padding: "8px 22px" }}>
          {PHASES.map((p, i) => (
            <div key={p.id} className="row" style={{ flexWrap: "nowrap", gap: 14, padding: "11px 0", borderBottom: i < PHASES.length - 1 ? "1px solid var(--line)" : undefined }}>
              <span className="mono" style={{ fontWeight: 600, width: 46, flex: "none" }}>{p.id}</span>
              <span style={{ flex: 1, minWidth: 0 }}>{p.name}</span>
              <span className="mono small faint" style={{ whiteSpace: "nowrap" }}>{p.date}</span>
              <Chip kind={p.open ? "warn" : "ok"}>{p.open ? "open" : "closed"}</Chip>
            </div>
          ))}
        </div>
        <p className="tiny faint" style={{ marginTop: 8 }}>Source: {PHASES_SOURCE}</p>
      </Section>

      <Section eyebrow="What failed before it worked" eyebrowTone="shi" title="Real mistakes, from the phase logs"
        lede="Each was written down when it happened: the error, the cause, the fix and the time lost.">
        <div className="grid">
          {FAILS.map((f) => (
            <div key={f.what} className="card lift">
              <div className="row" style={{ justifyContent: "space-between" }}><Chip>{f.phase}</Chip><span className="tiny faint">time lost {f.lost}</span></div>
              <h3 className="h3" style={{ marginTop: 10, fontSize: 16 }}>{f.what}</h3>
              <p className="small muted" style={{ margin: "6px 0 0" }}>{f.cause}</p>
              <p className="small" style={{ margin: "10px 0 0", paddingTop: 10, borderTop: "1px solid var(--line)" }}><b>Fix:</b> {f.fix}</p>
            </div>
          ))}
        </div>
      </Section>
      <Source>counts from the server (blocks, stories, saved runs, evidence/, docs/adr, phase reports); {FAILS_SOURCE}; cloud spend {CLOUD_SPEND.source}. Emulated system, not real hardware.</Source>
    </div>
  );
}
