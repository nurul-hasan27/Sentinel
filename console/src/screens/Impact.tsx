import { useState } from "react";

/** Impact calculator: plain arithmetic on numbers the visitor types in. These are the visitor's assumptions, not measurements; the screen says so. Design: canvas board 07. */
export default function Impact() {
  const [n, setN] = useState({ racks: 20, incidents: 6, hours: 4, cost: 5000, share: 30 });
  const set = (k: keyof typeof n) => (e: React.ChangeEvent<HTMLInputElement>) => setN({ ...n, [k]: Number(e.target.value) || 0 });
  const avoided = n.racks * n.incidents * n.hours * (n.share / 100);
  const field = (k: keyof typeof n, label: string) => (<label style={{ display: "block", margin: "8px 0" }}>{label}<br /><input type="number" min={0} value={n[k]} onChange={set(k)} data-testid={"imp-" + k} /></label>);
  return (<>
    <h1>Impact calculator <span className="badge">BUILT</span></h1>
    <p><strong>Your numbers in, arithmetic out.</strong> These are assumptions you type; the demo measured none of them. The share of incidents a safety response would prevent has to come from your own data.</p>
    <div className="card" style={{ maxWidth: 520 }}>
      {field("racks", "Racks")}{field("incidents", "Incidents per rack per year")}{field("hours", "Hours of downtime per incident")}{field("cost", "Cost per downtime hour")}{field("share", "Share of incidents prevented (%)")}
      <p data-testid="imp-result"><b>{avoided.toLocaleString()}</b> downtime hours avoided per year · <b>{(avoided * n.cost).toLocaleString()}</b> in cost</p>
      <p style={{ color: "var(--ink3)" }}>Hours avoided = racks × incidents × hours × share.</p>
    </div>
  </>);
}
