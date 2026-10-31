/** Planned.tsx — placeholder for a screen that is designed but not built; says PLANNED and simulates nothing.
 *  Plain English: an honest "not here yet" page instead of a fake one.
 *  Links: docs/adr/0054-console-from-canvas.md */
import { Chip } from "../ui/kit";

export default function Planned({ name }: { name?: string }) {
  return (
    <div className="page">
      <div className="card rise" data-testid="planned-screen" style={{ maxWidth: 720, margin: "40px auto", textAlign: "center", padding: 40, border: "1.5px dashed var(--line2)" }}>
        <Chip kind="planned">PLANNED</Chip>
        <h1 className="h2" style={{ marginTop: 14 }}>{name || "This screen"}</h1>
        <p className="lede" style={{ margin: "12px auto 0", fontSize: 16 }}>This screen is in the design but not built yet. It arrives in a later phase; nothing here is simulated.</p>
        <a className="btn gbtn" href="#/" style={{ marginTop: 22 }}>Back to the overview</a>
      </div>
    </div>
  );
}
