import { useEffect, useState } from "react";
import { api } from "../api";

/** Soak, footprint and CVE triage. Empty ("not measured yet") until the real runs exist; once evidence/P09 has them, shows them as saved, failures included: the screen says "not measured yet" and shows nothing invented. Design: canvas board 16. */
type Doc = Record<string, unknown> | null;
export default function Soak() {
  const [d, setD] = useState<{ soak: Doc; footprint: Doc; vex: Doc } | null>(null);
  useEffect(() => { api.soak().then(setD).catch(() => setD({ soak: null, footprint: null, vex: null })); }, []);
  const box = (title: string, doc: Doc | undefined, id: string) => (
    <section className="card" data-testid={id}>
      <h2>{title}</h2>
      {d === null ? <p>Loading…</p> : !doc ? <p data-testid={id + "-empty"}><span className="badge">PLANNED</span> Not measured yet. This box fills from <span className="mono">evidence/P09</span> once the run exists.</p> :
        <table><tbody>{Object.entries(doc).map(([k, v]) => <tr key={k}><td className="mono">{k}</td><td>{typeof v === "object" ? JSON.stringify(v) : String(v)}</td></tr>)}</tbody></table>}
    </section>);
  return (<>
    <h1>Soak and footprint <span className="badge" data-testid="soak-badge">{d && (d.soak || d.footprint || d.vex) ? "MEASURED · EMULATED" : "PLANNED"}</span></h1>
    <p>What it costs and whether it stays up. Emulated BMC; the numbers come from run bundles, never typed in.</p>
    <div style={{ display: "grid", gridTemplateColumns: "1fr 1fr 1fr", gap: 16 }}>
      {box("24 h soak", d?.soak, "soak-box")}{box("Image footprint", d?.footprint, "footprint-box")}{box("CVE triage (VEX)", d?.vex, "vex-box")}
    </div>
  </>);
}
