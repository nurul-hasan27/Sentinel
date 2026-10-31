import { useEffect, useState } from "react";
import Picker from "./screens/Picker";
import Journey from "./screens/Journey";
import Evidence from "./screens/Evidence";
import Composer from "./screens/Composer";
import Planned from "./screens/Planned";
import Compare from "./screens/Compare";
import BlindWindow from "./screens/BlindWindow";
import Rack from "./screens/Rack";
import BreakIt from "./screens/BreakIt";
import WhatItTook from "./screens/WhatItTook";
import Impact from "./screens/Impact";
import DataContract from "./screens/DataContract";
import Present from "./screens/Present";
import Soak from "./screens/Soak";
import { Peer, Tpm, Release } from "./screens/StageA";
import { STATIC, STATIC_NOTE } from "./api";
import type { Mode } from "./types";

const PLANNED: string[] = [];
const LABELS: Record<string, string> = { "bug-vs-fix": "Bug vs fix", "break-it": "Break it", "what-it-took": "What it took", impact: "Impact", "data-contract": "Data", presenter: "Present", peer: "Peer failover", tpm: "TPM key", release: "Hold release", soak: "Soak" };

function useHash() {
  const [h, setH] = useState(location.hash || "#/");
  useEffect(() => { const f = () => setH(location.hash || "#/"); addEventListener("hashchange", f); return () => removeEventListener("hashchange", f); }, []);
  return h.replace(/^#\/?/, "").split("/");
}

export default function App() {
  const [a, b, c] = useHash();
  let screen;
  if (a === "run" && (b === "live" || b === "replay") && c) screen = <Journey key={b + c} mode={b as Mode} runId={c} />;
  else if (a === "evidence") screen = <Evidence runId={b} />;
  else if (a === "compare") screen = <Compare fixedRun={b} unfixedRun={c} />;
  else if (a === "blind") screen = <BlindWindow classicRun={b} preparedRun={c} />;
  else if (a === "rack") screen = <Rack failoverRun={b} powerRun={c} />;
  else if (a === "break-it") screen = <BreakIt />;
  else if (a === "what-it-took") screen = <WhatItTook />;
  else if (a === "impact") screen = <Impact />;
  else if (a === "data") screen = <DataContract />;
  else if (a === "present") screen = <Present runId={b} />;
  else if (a === "peer") screen = <Peer run={b} />;
  else if (a === "tpm") screen = <Tpm clearRun={b} removedRun={c} />;
  else if (a === "release") screen = <Release run={b} />;
  else if (a === "soak") screen = <Soak />;
  else if (a === "composer") screen = <Composer />;
  else if (a === "planned") screen = <Planned name={LABELS[b] ?? b} />;
  else screen = <Picker />;
  const active = a || "scenarios";
  return (
    <>
      <div className="banner" data-testid="emulated-banner">EMULATED · NOT REAL HARDWARE{STATIC && <span data-testid="static-banner"> · {STATIC_NOTE.toUpperCase()}</span>}</div>
      <nav>
        <span className="brand">Sentinel</span>
        <a href="#/" className={active === "scenarios" ? "active" : ""}>Scenarios</a>
        <a href="#/composer" className={active === "composer" ? "active" : ""}>Composer</a>
        <a href="#/evidence" className={active === "evidence" ? "active" : ""}>Evidence</a>
        <a href="#/compare" className={active === "compare" ? "active" : ""}>Bug vs fix</a>
        <a href="#/blind" className={active === "blind" ? "active" : ""}>Blind window</a>
        <a href="#/rack" className={active === "rack" ? "active" : ""}>Rack</a>
        {([["break-it", "Break it"], ["peer", "Peer"], ["tpm", "TPM key"], ["release", "Hold release"], ["soak", "Soak"], ["what-it-took", "What it took"], ["impact", "Impact"], ["data", "Data"], ["present", "Present"]] as const).map(([h, l]) => <a key={h} href={`#/${h}`} className={active === h ? "active" : ""}>{l}</a>)}
        {PLANNED.map((p) => <a key={p} href={`#/planned/${p}`} className="planned">{LABELS[p]}</a>)}
      </nav>
      <main>{screen}</main>
    </>
  );
}
