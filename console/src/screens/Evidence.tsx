/** Evidence.tsx — the evidence ledger of a saved run: where each event came from, the hash chain, an independent check, and a tamper demo.
 *  Plain English: a black box nobody can quietly edit; change one record (in your browser) and watch the check point at it.
 *  Links: design canvas board Evidence, orchestrator/sentinel/ledger_verify.py, docs/adr/0012 (ledger), 0037 (witness), 0046 (TPM key), 0054-console-from-canvas.md */
import { useEffect, useMemo, useState } from "react";
import { api } from "../api";
import { load, useData } from "../ui/useData";
import { Bar, CardsSkeleton, Chip, Empty, ErrorBox, PageHead, Section, Skeleton, Source, Spinner, planeTone, tone } from "../ui/kit";
import type { LedgerInfo, RunInfo } from "../types";

type Entry = LedgerInfo["entries"][number];

/** 64-bit FNV-1a over a string, as 16 hex digits. Browser arithmetic for the demo only; the BMC uses SHA-256 and Ed25519. */
function fnv(s: string): string {
  let h = 0xcbf29ce484222325n; const p = 0x100000001b3n, m = (1n << 64n) - 1n;
  for (let i = 0; i < s.length; i++) { h ^= BigInt(s.charCodeAt(i)); h = (h * p) & m; }
  return h.toString(16).padStart(16, "0");
}
const content = (e: { type: string; ts?: string; body: Record<string, unknown> }) => JSON.stringify({ type: e.type, ts: e.ts ?? "", body: e.body });

/** Builds the browser chain: each fingerprint covers the record's content and the previous fingerprint. */
function chain(entries: { type: string; ts?: string; body: Record<string, unknown> }[]) {
  const out: { fp: string; prev: string }[] = []; let prev = "0".repeat(16);
  for (const e of entries) { const fp = fnv(prev + content(e)); out.push({ fp, prev }); prev = fp; }
  return out;
}

const PREFERRED = ["e32b-hold-release-redfish", "forged-part-refused", "bad-night-in-the-rack", "e05-fatal-drain"];
const ledgerOf = (id: string) => load(`ledger:${id}`, () => api.ledger(id));

function TamperDemo({ runId, ledger }: { runId: string; ledger: LedgerInfo }) {
  const entries = ledger.entries;
  const stored = useMemo(() => chain(entries), [entries]);
  const [copy, setCopy] = useState(entries);
  const [storedFp, setStoredFp] = useState(stored.map((s) => s.fp));
  const [sel, setSel] = useState(0);
  const [sneaky, setSneaky] = useState(false);
  const [showAll, setShowAll] = useState(false);
  useEffect(() => { setCopy(entries); setStoredFp(stored.map((s) => s.fp)); setSel(0); }, [entries, stored]);
  const now = useMemo(() => chain(copy), [copy]);
  /** First record whose own fingerprint no longer matches, or whose link to the previous stored fingerprint is broken. */
  let firstBad: number | null = null, why = "";
  for (let i = 0; i < copy.length && firstBad === null; i++) {
    const prevStored = i ? storedFp[i - 1] : "0".repeat(16);
    if (fnv(prevStored + content(copy[i])) !== storedFp[i]) { firstBad = i; why = i && storedFp[i - 1] !== stored[i - 1].fp ? "its link to the previous record is broken" : "its content no longer matches its fingerprint"; }
  }
  const tampered = copy !== entries;
  const tamper = () => {
    const i = sel;
    const c = copy.map((e, k) => (k === i ? { ...e, body: { ...e.body, note: "edited quietly" } } : e));
    setCopy(c);
    if (sneaky) { const fp = storedFp.slice(); fp[i] = fnv((i ? storedFp[i - 1] : "0".repeat(16)) + content(c[i])); setStoredFp(fp); }
  };
  const restore = () => { setCopy(entries); setStoredFp(stored.map((s) => s.fp)); };
  const rec = copy[sel];
  const shown = showAll ? copy : copy.slice(0, 40);
  const kinds = useMemo(() => { const m: Record<string, number> = {}; for (const e of entries) m[e.type] = (m[e.type] ?? 0) + 1; return Object.entries(m).sort((a, b) => b[1] - a[1]); }, [entries]);
  const serverBad = !ledger.ok ? ledger.first_bad_index : null;

  return (<>
    <div className="row" style={{ justifyContent: "space-between", marginBottom: 12 }}>
      <span className="small muted">{entries.length} records · click one to open it</span>
      <span className="row tiny faint" style={{ gap: 12 }}><span className="row" style={{ gap: 5 }}><span className="dot" style={{ background: "var(--ok)" }} />verified</span><span className="row" style={{ gap: 5 }}><span className="dot" style={{ background: "var(--bad)" }} />broken</span><span className="row" style={{ gap: 5 }}><span className="dot" style={{ background: "var(--muteI)" }} />not trusted after the break</span></span>
    </div>
    <div style={{ display: "grid", gridTemplateColumns: "repeat(auto-fill, minmax(min(170px, 100%), 1fr))", gap: 8 }} data-testid="ledger-chain">
      {shown.map((e, i) => {
        const bad = firstBad === i, after = firstBad !== null && i > firstBad, isServerBad = serverBad !== null && e.index === serverBad;
        const t = planeTone(e.type.startsWith("hold") || e.type.startsWith("release") ? "facility" : e.type === "verdict" ? "trust" : e.type === "decision" ? "core" : e.type === "checkpoint" ? "shield" : "observe");
        return (
          <button key={i} type="button" onClick={() => setSel(i)} aria-pressed={sel === i} data-testid={`ledger-row-${e.index}`}
            aria-label={`Record ${e.index}, ${e.type}${bad ? ", broken" : after ? ", not trusted" : ""}`}
            className={bad ? "shake" : undefined}
            style={{ textAlign: "left", minHeight: 0, padding: "10px 12px", borderRadius: 14, display: "block",
              background: isServerBad ? "#fdd" : bad ? "var(--badT)" : "var(--card)", color: isServerBad ? "#5a0d00" : undefined,
              border: `1px solid ${sel === i ? "var(--blue)" : bad || isServerBad ? "var(--bad)" : "var(--line)"}`, opacity: after ? .45 : 1,
              boxShadow: sel === i ? "0 0 0 3px var(--blueT)" : `inset 3px 0 0 ${tone(t).c}` }}>
            <div className="row" style={{ justifyContent: "space-between", flexWrap: "nowrap", gap: 6 }}><span className="mono" style={{ fontWeight: 600, fontSize: 11 }}>#{e.index} {e.type}</span><span className="dot" style={{ width: 8, height: 8, background: bad || isServerBad ? "var(--bad)" : after ? "var(--muteI)" : "var(--ok)" }} /></div>
            <div className="mono faint" style={{ fontSize: 10.5, marginTop: 4, overflow: "hidden", textOverflow: "ellipsis", whiteSpace: "nowrap" }}>hash {e.hash.slice(0, 10)}… · prev {e.prev.slice(0, 6)}…</div>
          </button>
        );
      })}
    </div>
    {copy.length > 40 && <div className="row" style={{ justifyContent: "center", marginTop: 10 }}><button className="btn sm" onClick={() => setShowAll(!showAll)}>{showAll ? "Show fewer" : `Show all ${copy.length} records`}</button></div>}

    {rec && (
      <div className="grid g2" style={{ marginTop: 16 }}>
        <div className="card stack" style={{ gap: 10 }}>
          <div className="row" style={{ justifyContent: "space-between" }}><h3 className="h3">Record #{rec.index} · {rec.type}</h3>{firstBad === sel ? <Chip kind="bad">broken</Chip> : firstBad !== null && sel > firstBad ? <Chip>not trusted</Chip> : <Chip kind="ok">verified</Chip>}</div>
          <pre style={{ maxHeight: 220 }}>{JSON.stringify(rec.body, null, 2)}</pre>
          <table><tbody>
            <tr><td className="small muted">Stored hash (BMC, SHA-256, shortened)</td><td className="mono" style={{ overflowWrap: "anywhere" }}>{rec.hash}</td></tr>
            <tr><td className="small muted">Browser fingerprint, stored</td><td className="mono">{storedFp[sel]}</td></tr>
            <tr><td className="small muted">Browser fingerprint, recomputed</td><td className="mono" style={{ color: now[sel].fp !== storedFp[sel] ? "var(--badI)" : undefined }}>{fnv((sel ? storedFp[sel - 1] : "0".repeat(16)) + content(rec))}</td></tr>
          </tbody></table>
        </div>
        <div className="card stack" style={{ gap: 12 }}>
          <div className="row" style={{ justifyContent: "space-between" }}><h3 className="h3">Tamper demo</h3><span className="tiny faint">changes a copy in your browser only</span></div>
          <div className="row">
            <button className="btn sm" onClick={tamper} style={{ borderColor: "var(--bad)", color: "var(--badI)" }}>Tamper with record #{rec.index}</button>
            <button className="btn sm" onClick={restore} disabled={!tampered}>Restore</button>
            <button className="btn sm" onClick={() => setSneaky(!sneaky)} aria-pressed={sneaky} style={sneaky ? { background: "var(--warnT)", color: "var(--warnI)" } : undefined}>Sneaky: also rewrite its hash</button>
          </div>
          <p className="small muted" style={{ margin: 0 }}>{sneaky ? "Rewriting the record's own fingerprint hides the edit there, but the next record still points at the old one, so the chain breaks one step later." : "Editing one field changes that record's fingerprint, so the check stops at exactly that record."}</p>
          <div className="term" data-testid="browser-verify">
            <div style={{ color: "#8b93c9" }}>$ sentinel-ledger verify {runId}.jsonl  <span style={{ opacity: .7 }}># browser copy</span></div>
            {copy.slice(0, firstBad === null ? Math.min(copy.length, 6) : firstBad + 1).slice(-6).map((e, i, arr) => {
              const idx = copy.indexOf(e); const isBad = idx === firstBad;
              return <div key={idx} style={{ color: isBad ? "#ff8f7a" : "#9fe6c2" }}>{isBad ? `✗ entry ${e.index}: ${why}` : `✓ entry ${e.index} ok`}{!isBad && i === arr.length - 1 && firstBad === null && copy.length > 6 ? ` … ${copy.length - 6} more ok` : ""}</div>;
            })}
            <div style={{ marginTop: 6, fontWeight: 600, color: firstBad === null ? "#9fe6c2" : "#ff8f7a" }}>{firstBad === null ? `CHAIN OK: ${copy.length} entries` : `CHAIN BROKEN at entry ${copy[firstBad].index}; ${copy.length - firstBad - 1} later entries not trusted`}</div>
          </div>
        </div>
      </div>
    )}

    <div className="grid g260" style={{ marginTop: 16 }}>
      {[["STEP 1", "Every record gets a fingerprint", "A hash is a short fingerprint of the record's exact content. Change one letter and the fingerprint changes completely."],
        ["STEP 2", "Each one includes the last", "Every record stores the previous record's fingerprint, so the records are linked like a chain."],
        ["STEP 3", "Edit one, the chain breaks there", "The verifier recomputes every fingerprint and names the exact record that no longer matches."]].map(([n, t, b], i) => (
        <div key={n} className={`card tight rise d${i + 1}`}><div className="mono faint" style={{ fontWeight: 600, letterSpacing: ".06em" }}>{n}</div><h3 className="h3" style={{ marginTop: 6, fontSize: 16 }}>{t}</h3><p className="small muted" style={{ margin: "6px 0 0" }}>{b}</p></div>
      ))}
      <div className="card tight"><h3 className="h3" style={{ fontSize: 16 }}>Records by kind</h3>
        <div className="stack" style={{ gap: 6, marginTop: 10 }}>{kinds.slice(0, 6).map(([k, n]) => <div key={k}><div className="row small" style={{ justifyContent: "space-between" }}><span className="mono">{k}</span><b>{n}</b></div><Bar pct={n / kinds[0][1] * 100} h={5} /></div>)}</div>
      </div>
    </div>
  </>);
}

function RunSummary({ runId }: { runId: string }) {
  const tr = useData(`trace:${runId}`, () => api.trace(runId));
  const lg = useData(`ledger:${runId}`, () => api.ledger(runId));
  const [checked, setChecked] = useState<LedgerInfo | null>(null);
  const [busy, setBusy] = useState(false);
  const [vErr, setVErr] = useState("");
  useEffect(() => { setChecked(null); setVErr(""); }, [runId]);
  const events = tr.data?.events ?? [];
  const probes = useMemo(() => Object.entries(events.reduce<Record<string, number>>((m, e) => { m[e.source.probe] = (m[e.source.probe] ?? 0) + 1; return m; }, {})).sort((a, b) => b[1] - a[1]), [events]);
  const fail = events.filter((e) => e.status === "fail").length;
  const ledger = lg.data;
  async function verify() {
    setBusy(true); setVErr("");
    try { setChecked(await api.verifyLedger(runId)); } catch (e) { setVErr(String(e)); } finally { setBusy(false); }
  }
  return (<>
    <div className="grid g2">
      <div className="card" data-testid="evidence-summary">
        {tr.loading ? <><Skeleton h={18} w="60%" /><Skeleton h={120} style={{ marginTop: 14 }} /></> : tr.error ? <ErrorBox error={tr.error} /> : (<>
          <div className="mono faint" style={{ overflowWrap: "anywhere" }}>{runId}</div>
          <div className="row" style={{ marginTop: 10 }}><Chip kind={fail ? "bad" : "ok"}>{fail ? `${fail} FAILED HOP(S)` : "ALL HOPS OK"}</Chip><span className="small">{events.length} events</span><Chip kind="emu">emulated · not real hardware</Chip></div>
          <h3 className="h3" style={{ marginTop: 16, fontSize: 15 }}>Where every event came from</h3>
          <div className="stack" style={{ gap: 8, marginTop: 10 }}>
            {probes.map(([p, n]) => <div key={p}><div className="row small" style={{ justifyContent: "space-between" }}><span className="mono">{p}</span><b>{n}</b></div><Bar pct={n / probes[0][1] * 100} t="sig" h={6} /></div>)}
          </div>
          <div className="row" style={{ marginTop: 16 }}><a className="btn sm" href={`#/run/replay/${runId}`}>Replay this run</a></div>
        </>)}
      </div>
      <div className="card" data-testid="ledger">
        {lg.loading ? <><Skeleton h={18} w="50%" /><Skeleton h={90} style={{ marginTop: 14 }} /></> : !ledger ? <Empty testid="ledger-missing">No evidence ledger was copied into this run bundle.</Empty> : (<>
          <div className="row" style={{ justifyContent: "space-between" }}><h3 className="h3">Verifier</h3>
            <Chip kind={ledger.ok ? "ok" : "bad"} testid="ledger-status">{ledger.ok ? "LEDGER VERIFIED" : `TAMPERING AT ENTRY ${ledger.first_bad_index}`}</Chip></div>
          <p className="small muted" style={{ margin: "10px 0 0", overflowWrap: "anywhere" }}>{ledger.summary}{ledger.reason ? ` · ${ledger.reason}` : ""}</p>
          <div className="row" style={{ marginTop: 14 }}>
            <button className="btn sm primary" onClick={verify} disabled={busy} data-testid="ledger-verify">{busy ? <span className="spinner" style={{ borderTopColor: "#fff" }} /> : null}Verify now</button>
          </div>
          {vErr && <div className="errbox" style={{ marginTop: 10 }}>{vErr}</div>}
          {checked && <div data-testid="ledger-verify-result" className="card2 pop" style={{ marginTop: 12, fontSize: 13.5, overflowWrap: "anywhere" }}>
            <Chip kind={checked.ok ? "ok" : "bad"}>{checked.ok ? "VERIFIED" : `BROKEN AT ENTRY ${checked.first_bad_index}`}</Chip> at {checked.checked_at} · file sha256 {checked.file_sha256?.slice(0, 12)}… · {checked.witness_used ? "witness used" : "no witness"}</div>}
          <p className="tiny faint" style={{ marginTop: 12 }}>Checked by an independent program on this computer (SHA-256 chain, Ed25519 checkpoints). Software signing key; emulated, not real hardware.</p>
        </>)}
      </div>
    </div>
    {ledger && (
      <Section eyebrow="The chain" title="Click a record, then try to change it">
        <TamperDemo runId={runId} ledger={ledger} />
      </Section>
    )}
  </>);
}

function SavedRuns({ runs, current }: { runs: RunInfo[]; current?: string }) {
  const PER = 10;
  const [page, setPage] = useState(0);
  const pages = Math.max(1, Math.ceil(runs.length / PER));
  const shown = useMemo(() => runs.slice(page * PER, page * PER + PER), [runs, page]);
  const [res, setRes] = useState<Record<string, LedgerInfo | null>>({});
  useEffect(() => {
    let live = true;
    shown.forEach((r) => ledgerOf(r.run_id).then((l) => live && setRes((m) => ({ ...m, [r.run_id]: l })), () => live && setRes((m) => ({ ...m, [r.run_id]: null }))));
    return () => { live = false; };
  }, [shown]);
  return (
    <div className="card" style={{ padding: 18 }}>
      <div className="scrollx" style={{ marginTop: 14 }}><table style={{ minWidth: 620 }} data-testid="evidence-runs">
        <thead><tr><th>Recorded</th><th>Story</th><th>Run</th><th>Ledger</th><th /></tr></thead>
        <tbody>{shown.map((r) => {
          const l = res[r.run_id];
          return (
            <tr key={r.run_id} style={current === r.run_id ? { background: "var(--card2)" } : undefined}>
              <td className="mono small" style={{ whiteSpace: "nowrap" }}>{/^\d{8}T/.test(r.run_id) ? `${r.run_id.slice(0, 4)}-${r.run_id.slice(4, 6)}-${r.run_id.slice(6, 8)}` : "fixture"}</td>
              <td><a href={`#/evidence/${r.run_id}`} style={{ fontWeight: 600, textDecoration: "none" }}>{r.story}</a></td>
              <td><Chip kind={r.ok ? "ok" : "bad"}>{r.ok ? "PASS" : "FAIL"}</Chip></td>
              <td className="small">{l === undefined ? <Spinner /> : l === null ? <span className="faint">no ledger copied</span> : l.ok ? <span style={{ color: "var(--okI)" }}>verified · {l.entries.length} entries</span> : <span style={{ color: "var(--badI)" }}>broken at entry {l.first_bad_index ?? "?"}</span>}</td>
              <td><a className="small" href={`#/evidence/${r.run_id}`}>Open →</a></td>
            </tr>
          );
        })}</tbody>
      </table></div>
      <div className="row" style={{ justifyContent: "space-between", marginTop: 14 }} data-testid="evidence-pager">
        <span className="small muted">Showing {page * PER + 1}–{Math.min(runs.length, page * PER + PER)} of {runs.length}</span>
        <span className="row" style={{ gap: 8 }}>
          <button type="button" className="btn sm" disabled={page === 0} onClick={() => setPage(page - 1)}>← Previous</button>
          <span className="small muted">page {page + 1} of {pages}</span>
          <button type="button" className="btn sm" disabled={page >= pages - 1} onClick={() => setPage(page + 1)}>Next →</button>
        </span>
      </div>
    </div>
  );
}

export default function Evidence({ runId }: { runId?: string }) {
  const runs = useData("runs", api.runs);
  const pick = useMemo(() => {
    if (runId) return runId;
    const list = runs.data ?? [];
    for (const s of PREFERRED) { const r = list.find((x) => x.story === s && x.ok); if (r) return r.run_id; }
    return list[0]?.run_id;
  }, [runId, runs.data]);
  const tabs = useMemo(() => {
    const list = runs.data ?? [];
    const seen = new Set<string>(); const out: RunInfo[] = [];
    for (const s of PREFERRED) { const r = list.find((x) => x.story === s); if (r && !seen.has(r.run_id)) { seen.add(r.run_id); out.push(r); } }
    if (pick && !seen.has(pick)) { const r = list.find((x) => x.run_id === pick); if (r) out.unshift(r); }
    return out.slice(0, 5);
  }, [runs.data, pick]);

  return (
    <div className="page">
      <PageHead eyebrow="Evidence" title="A black box nobody can quietly" highlight="edit." hl="lif"
        lede="Every event and decision in a run is written to a hash-chained ledger. Each record carries a fingerprint of the one before it, so changing any record breaks the chain at exactly that spot." />

      <Section first>
        {runs.loading ? <CardsSkeleton n={2} h={220} /> : runs.error ? <ErrorBox error={runs.error} /> : !pick ? <Empty>No saved runs here yet.</Empty> : (<>
          {tabs.length > 1 && (
            <div className="seg glass" role="group" aria-label="Recorded run" style={{ marginBottom: 16, flexWrap: "wrap" }}>
              {tabs.map((t) => <button key={t.run_id} type="button" aria-pressed={t.run_id === pick} onClick={() => { location.hash = `#/evidence/${t.run_id}`; }}>{t.story}</button>)}
            </div>
          )}
          <RunSummary key={pick} runId={pick} />
        </>)}
      </Section>

      <Section eyebrow="What the real ledger does" title="Built into the BMC, checked off the BMC">
        <div className="grid g260">
          {[["Hash chain", "built", "One JSON line per event. Each entry's hash is SHA-256 over its content and the previous hash. Merkle roots follow RFC 9162 (ADR 0012)."],
            ["Signed checkpoints", "built", "The Coordinator signs the chain's root with Ed25519 as a C2SP signed note. Cutting entries after the last checkpoint is caught only with the witness."],
            ["Off-box witness", "prototype", "Ledger lines and checkpoints are copied to an independent store that keeps its own copy and cosigns (ADR 0037)."],
            ["Key in the TPM", "prototype", "The signing seed is sealed in an emulated TPM (swtpm). It stops a copied key file, not a hostile root user (ADR 0046)."]].map(([t, s, b]) => (
            <div key={t} className="card lift"><div className="row" style={{ justifyContent: "space-between" }}><h3 className="h3">{t}</h3><Chip kind={s as "built" | "prototype"}>{s}</Chip></div><p className="small muted" style={{ margin: "8px 0 0" }}>{b}</p></div>
          ))}
        </div>
      </Section>

      <Section eyebrow="Saved runs here" title={runs.data ? `${runs.data.length} runs, each with its own ledger check` : "Saved runs"}
        lede={`Ten runs at a time, newest first, with what the verifier says about each run's ledger. Some stories edit one line on purpose at the end, so "broken at entry 1" is the expected result there.`}>
        {runs.loading ? <Skeleton h={300} r={20} /> : runs.data && <SavedRuns runs={runs.data} current={pick} />}
      </Section>
      <Source>the saved run bundles (trace.jsonl, ledger.jsonl, ledger.pub, witness copy), checked by the server's independent verifier. The fingerprints in the tamper demo are a 64-bit FNV-1a computed in your browser so the demo is live arithmetic; the BMC's ledger uses SHA-256 and Ed25519. Emulated BMC (QEMU AST2600), not real hardware.</Source>
    </div>
  );
}
