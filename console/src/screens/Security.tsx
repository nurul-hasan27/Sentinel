/** Security.tsx — the CVE triage of the firmware image (VEX) and the default-versus-hardened comparison.
 *  Plain English: every serious public advisory that names a part of the image, with a written status; reachability is NOT tested.
 *  Links: design canvas board Security, evidence/P09/vex, docs/adr/0051-vex-triage-method.md, docs/adr/0054-console-from-canvas.md */
import { useMemo, useState } from "react";
import { api } from "../api";
import { useData } from "../ui/useData";
import { CardsSkeleton, Chip, Empty, ErrorBox, PageHead, Section, Skeleton, Source } from "../ui/kit";
import { HARDENING, HARDENING_SOURCE, LIMITS, SOURCE, STEPS } from "../content/security";

const ST = [
  { k: "affected", label: "affected", sub: "version in range", c: "var(--bad)", chip: "bad" },
  { k: "fixed", label: "fixed", sub: "our version has the fix", c: "var(--ok)", chip: "ok" },
  { k: "not_affected", label: "not affected", sub: "with a written reason", c: "var(--sig)", chip: "blue" },
  { k: "under_investigation", label: "open", sub: "under investigation", c: "var(--warn)", chip: "warn" },
] as const;
const PAGE = 15;

export default function Security() {
  const soak = useData("soak", api.soak);
  const proof = useData("proof", api.proof);
  const vex = soak.data?.vex as { advisories_cvss7?: number; all_findings?: number; by_status?: Record<string, number>; note?: string } | null | undefined;
  const rows = proof.data?.vex_rows ?? null;
  const [status, setStatus] = useState<string>("all");
  const [part, setPart] = useState<string>("all");
  const [q, setQ] = useState("");
  const [shown, setShown] = useState(PAGE);

  const byPart = useMemo(() => {
    const m = new Map<string, Record<string, number>>();
    for (const r of rows ?? []) { const x = m.get(r.component) ?? {}; x[r.status] = (x[r.status] ?? 0) + 1; m.set(r.component, x); }
    return [...m.entries()].map(([name, c]) => ({ name, c, n: Object.values(c).reduce((a, b) => a + b, 0) })).sort((a, b) => b.n - a.n || a.name.localeCompare(b.name));
  }, [rows]);
  const filtered = useMemo(() => (rows ?? []).filter((r) => (status === "all" || r.status === status) && (part === "all" || r.component === part)
    && (!q || `${r.id} ${r.component} ${r.reason} ${r.justification}`.toLowerCase().includes(q.toLowerCase()))), [rows, status, part, q]);
  const by = vex?.by_status ?? {};
  const total = vex?.advisories_cvss7 ?? rows?.length ?? 0;
  const loading = soak.loading || proof.loading;

  return (
    <div className="page">
      <PageHead eyebrow="Security triage" title="Known security flaws in the software, sorted" highlight="honestly." hl="shi"
        lede={<>Our firmware contains open-source parts, and public lists (CVEs) record security flaws found in some of them. We listed every reported flaw that names a part of our image, checked the serious ones against the running image, and gave each a status and a written reason. <b>This is a to-do list, not a list of break-ins: we did not test whether anyone could actually use a flaw against this BMC.</b></>}>
        <div className="grid g220" style={{ marginTop: 16 }} data-testid="security-howto">
          {[["affected", "The part's version is one the report says is hit. Needs a fix or a closer look.", "var(--bad)"], ["fixed", "Our version already contains the fix.", "var(--ok)"], ["not affected", "The flawed part is not in our image, or is not used. The reason is written down.", "var(--sig)"], ["open", "Still being checked.", "var(--warn)"]].map(([t, d, c]) => (
            <div key={t} className="card tight" style={{ boxShadow: `inset 0 3px 0 ${c}` }}><b style={{ textTransform: "capitalize" }}>{t}</b><div className="small muted" style={{ marginTop: 4 }}>{d}</div></div>
          ))}
        </div>
      </PageHead>
      {(soak.error || proof.error) ? <div style={{ marginTop: 20 }}><ErrorBox error={soak.error ?? proof.error} /></div> : null}

      <Section first eyebrow="From all findings to a decision" testid="security-summary">
        {loading ? <CardsSkeleton n={3} h={110} /> : !vex ? <Empty testid="security-empty">Not measured yet: no triage in <span className="mono">evidence/P09/vex</span>.</Empty> : (<>
          <div className="grid g220">
            {[["Reported flaws that name a part of our image", vex.all_findings], ["Serious ones (score 7 or more out of 10)", total], ["Serious ones with a status and a written reason", `${rows?.length ?? total} of ${total}`]].map(([l, v], i) => (
              <div key={String(l)} className={`stat lift rise d${i + 1}`}><div className="l" style={{ marginTop: 0 }}>{l}</div><div className="v" style={{ marginTop: 6 }}>{String(v ?? "–")}</div></div>
            ))}
          </div>
          <div className="card" style={{ marginTop: 16 }}>
            <h3 className="h3">The {total} serious flaws by status (click a colour to filter the list below)</h3>
            <div style={{ display: "flex", height: 40, borderRadius: 12, overflow: "hidden", marginTop: 14 }} role="img" aria-label={ST.map((s) => `${by[s.k] ?? 0} ${s.label}`).join(", ")}>
              {ST.map((s, i) => (by[s.k] ?? 0) > 0 && (
                <button key={s.k} type="button" className={`grow d${i + 1}`} onClick={() => { setStatus(status === s.k ? "all" : s.k); setShown(PAGE); }} aria-pressed={status === s.k}
                  title={`Show only ${s.label}`} style={{ width: `${(by[s.k] ?? 0) / total * 100}%`, border: 0, borderRadius: 0, minHeight: 40, background: s.c, color: s.k === "under_investigation" || s.k === "fixed" ? "#191918" : "#fff", fontWeight: 700, padding: 0, opacity: status === "all" || status === s.k ? 1 : .35 }}>{by[s.k]}</button>
              ))}
            </div>
            <div className="grid g220" style={{ marginTop: 14, gap: 10 }}>
              {ST.map((s) => <div key={s.k} className="row small" style={{ gap: 8 }}><span className="dot" style={{ background: s.c }} /><b>{s.label} {by[s.k] ?? 0}</b><span className="faint">{s.sub}</span></div>)}
            </div>
          </div>
        </>)}
      </Section>

      <Section eyebrow="By part of the image" title={`Which software part carries the ${total || ""}`} lede="A part is one piece of open-source software inside the firmware. Click a row to filter the list below.">
        {loading ? <Skeleton h={320} r={20} /> : !rows ? <Empty>No triage rows saved.</Empty> : (
          <div className="card" style={{ padding: 0, overflow: "hidden" }}>
            <div className="scrollx"><table style={{ minWidth: 640 }}>
              <thead><tr><th>Part</th><th style={{ width: "34%" }}>Split</th>{ST.map((s) => <th key={s.k} style={{ textAlign: "right" }}>{s.label}</th>)}</tr></thead>
              <tbody>{byPart.map((p) => (
                <tr key={p.name} style={{ cursor: "pointer", background: part === p.name ? "var(--card2)" : undefined }} onClick={() => { setPart(part === p.name ? "all" : p.name); setShown(PAGE); }}>
                  <td className="mono" style={{ fontWeight: 600 }}>{p.name}</td>
                  <td><div style={{ display: "flex", height: 10, borderRadius: 9999, overflow: "hidden", background: "var(--muteT)", width: `${Math.max(8, p.n / byPart[0].n * 100)}%` }}>
                    {ST.map((s) => (p.c[s.k] ?? 0) > 0 && <i key={s.k} className="grow" style={{ width: `${p.c[s.k] / p.n * 100}%`, background: s.c }} />)}</div></td>
                  {ST.map((s) => <td key={s.k} className="mono" style={{ textAlign: "right", color: p.c[s.k] ? "var(--ink)" : "var(--ink3)" }}>{p.c[s.k] ?? "·"}</td>)}
                </tr>))}</tbody>
            </table></div>
          </div>
        )}
      </Section>

      <Section eyebrow="Every serious flaw" title="Look one up" right={<span className="small muted">{filtered.length} of {rows?.length ?? 0}</span>}>
        {rows && (<>
          <div className="row" style={{ marginBottom: 14 }}>
            <label className="row small" style={{ gap: 6 }}><span className="muted">Status</span>
              <select value={status} onChange={(e) => { setStatus(e.target.value); setShown(PAGE); }} data-testid="vex-filter-status">
                <option value="all">all</option>{ST.map((s) => <option key={s.k} value={s.k}>{s.label}</option>)}</select></label>
            <label className="row small" style={{ gap: 6 }}><span className="muted">Part</span>
              <select value={part} onChange={(e) => { setPart(e.target.value); setShown(PAGE); }}>
                <option value="all">all</option>{byPart.map((p) => <option key={p.name} value={p.name}>{p.name}</option>)}</select></label>
            <input type="search" placeholder="Search by flaw ID, part or reason" aria-label="Search advisories" value={q} onChange={(e) => { setQ(e.target.value); setShown(PAGE); }} style={{ flex: "1 1 220px" }} />
          </div>
          <div className="card" style={{ padding: 0, overflow: "hidden" }}>
            <div className="scrollx"><table style={{ minWidth: 720 }} data-testid="vex-table">
              <thead><tr><th>Flaw ID</th><th>Part</th><th style={{ textAlign: "right" }}>Score (0-10)</th><th>Status</th><th>Why</th></tr></thead>
              <tbody>
                {filtered.slice(0, shown).map((r) => {
                  const s = ST.find((x) => x.k === r.status);
                  return (<tr key={r.id + r.component}>
                    <td className="mono" style={{ whiteSpace: "nowrap" }}>{r.id}</td><td className="mono">{r.component}</td><td className="mono" style={{ textAlign: "right" }}>{r.cvss}</td>
                    <td><Chip kind={(s?.chip ?? "emu") as never}>{s?.label ?? r.status}</Chip></td>
                    <td className="small muted" style={{ overflowWrap: "anywhere" }}>{r.justification ? <span className="mono" style={{ fontSize: 11 }}>{r.justification} · </span> : null}{r.reason}</td></tr>);
                })}
                {filtered.length === 0 && <tr><td colSpan={5} className="muted">Nothing matches.</td></tr>}
              </tbody>
            </table></div>
          </div>
          {filtered.length > shown && <div className="row" style={{ justifyContent: "center", marginTop: 14 }}><button className="btn sm" onClick={() => setShown(shown + PAGE * 2)}>Show more ({filtered.length - shown} left)</button></div>}
        </>)}
      </Section>

      <Section eyebrow="How each status was decided" title="By looking inside the running image, in three steps">
        <div className="grid g260">
          {STEPS.map((s, i) => <div key={s.n} className={`card rise d${i + 1}`}><div className="mono faint" style={{ fontWeight: 600, letterSpacing: ".06em" }}>{s.n}</div><h3 className="h3" style={{ marginTop: 6 }}>{s.title}</h3><p className="small muted" style={{ margin: "6px 0 0" }}>{s.body}</p></div>)}
        </div>
        <div className="card" style={{ marginTop: 16, boxShadow: "inset 0 3px 0 var(--warn)" }}>
          <h3 className="h3">What this does not show</h3>
          <ul className="small muted" style={{ margin: "10px 0 0", paddingLeft: 18, lineHeight: 1.6 }}>{LIMITS.map((x) => <li key={x}>{x}</li>)}</ul>
        </div>
      </Section>

      <Section eyebrow="Hardening" eyebrowTone="shi" title="Two builds of the firmware: default and hardened"
        lede="The hardened build switches off risky features and refuses bad firmware. Measured in the Shield phase on the emulated BMC. The score is our own ten-question checklist based on public guidance, not a certification.">
        <div className="card" style={{ padding: 0, overflow: "hidden" }}>
          <div className="scrollx"><table style={{ minWidth: 560 }}>
            <thead><tr><th>What was checked</th><th>Default build</th><th>Hardened build</th></tr></thead>
            <tbody>{HARDENING.map((h) => <tr key={h.check}><td>{h.check}</td><td className="mono" style={{ color: h.good ? "var(--badI)" : undefined }}>{h.def}</td><td className="mono" style={{ color: h.good ? "var(--okI)" : undefined, fontWeight: h.good ? 600 : 400 }}>{h.hard}</td></tr>)}</tbody>
          </table></div>
        </div>
        <p className="small muted" style={{ marginTop: 12 }}>A clean run of random bad input does not prove no bug exists. The hardened build needs one local patch so that a failed signature check stops activation. Source: {HARDENING_SOURCE}.</p>
      </Section>
      <Source>{SOURCE}. {vex?.note ?? ""} Emulated BMC (QEMU AST2600), not real hardware.</Source>
    </div>
  );
}
