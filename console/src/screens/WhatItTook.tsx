import { useEffect, useState } from "react";
import { api } from "../api";

/** What it took: counts of what exists now, read from the repository's files by the server. Design: canvas board 06. Hours and cost are in docs/COST-LEDGER.md, not here. */
export default function WhatItTook() {
  const [f, setF] = useState<Record<string, number> | null>(null);
  useEffect(() => { api.facts().then(setF).catch(() => setF({})); }, []);
  const rows: [string, string, string][] = [["blocks", "Blocks", "drop-in steps with a manifest and a README"], ["stories", "Stories", "step-by-step demos"], ["saved_runs", "Saved runs on this host", "run bundles in runs/"], ["evidence_bundles", "Evidence bundles", "curated copies in evidence/"], ["adrs", "Decision records", "docs/adr"], ["phases_closed", "Phases with a report", "docs/phases/*/REPORT.md"]];
  return (<>
    <h1>What it took <span className="badge">BUILT</span></h1>
    <p>What exists right now, counted from the files on this host. Time and money spent are in the cost ledger, not guessed here.</p>
    <div style={{ display: "grid", gridTemplateColumns: "repeat(3, 1fr)", gap: 16 }} data-testid="facts">
      {f === null ? <p>Loading…</p> : rows.map(([k, l, d]) => (<section className="card" key={k}><div style={{ fontSize: 34, fontWeight: 700 }} data-testid={"fact-" + k}>{f[k] ?? "–"}</div><b>{l}</b><div style={{ color: "var(--ink3)" }}>{d}</div></section>))}
    </div>
  </>);
}
