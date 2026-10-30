import StoryRun from "./StoryRun";
import { useEffect, useState } from "react";
import { api } from "../api";
import type { ThermalDoc, TraceEvent } from "../types";
import ThermalChart from "./ThermalChart";

/** "Blind window": the same BMC restart without and with preparation, side by side, the rack temperature drawn from each run's own recorded curve. A MODEL rack, not hardware. */
type Col = { runId: string; doc: ThermalDoc; events: TraceEvent[] } | null;

function useNewest(story: string, given?: string) {
  const [col, setCol] = useState<Col | "none" | null>(null);
  useEffect(() => {
    (async () => {
      const ids = given ? [given] : (await api.runs()).filter((r) => r.story === story).map((r) => r.run_id);
      for (const id of ids) {
        const doc = await api.thermal(id).catch(() => null);
        if (doc) { const t = await api.trace(id); setCol({ runId: id, doc, events: t.events }); return; }
      }
      setCol("none");
    })().catch(() => setCol("none"));
  }, [story, given]);
  return col;
}

function Column({ title, col, note }: { title: string; col: Col | "none" | null; note: string }) {
  if (col === null) return <section className="card"><h2>{title}</h2><p>Loading…</p></section>;
  if (col === "none") return <section className="card" data-testid="blind-missing"><h2>{title}</h2><p>No recorded run with a temperature curve yet.</p></section>;
  const steps = col.events.filter((e) => e.block_id === "lifecycle/bmc-self-update" && !/started$|^passed$/.test(e.result ?? "") && !/^Restart the BMC/.test(e.title_plain));
  const res = steps[steps.length - 1];
  return (
    <section className="card" data-testid={`blind-col-${title.split(" ")[0].toLowerCase()}`}>
      <h2>{title}</h2>
      <p className="mono">{col.runId}</p>
      <p>{note}</p>
      <ThermalChart doc={col.doc} title={title} />
      <p data-testid="blind-outcome"><strong>Outcome:</strong> {res ? `${res.title_plain} — ${res.result}` : "(no result event)"}</p>
      <ol>{steps.map((e) => <li key={e.seq} className={e.status === "fail" ? "err" : ""}>{e.title_plain} <span style={{ color: "var(--ink3)" }}>· {e.result}</span></li>)}</ol>
    </section>
  );
}

export default function BlindWindow({ classicRun, preparedRun }: { classicRun?: string; preparedRun?: string }) {
  const a = useNewest("e37-bmc-restart-classic", classicRun), b = useNewest("e38-bmc-restart-prepared", preparedRun);
  return (
    <>
      <h1>The blind window of a BMC restart</h1>
      <p>When the BMC restarts, nothing watches the fans, pumps or leak sensors for about two minutes. Left: a plain restart. Right: the same restart after the Coordinator prepared (safe fan setting, a watchdog on the host, a note of where the cooling unit's log had got) and caught up afterwards.
        <strong> Bench-emulated restart of the same image and a model rack: not a real update-manager test; fan behaviour during a real BMC reset is unverified.</strong></p>
      <div style={{ display: "grid", gridTemplateColumns: "1fr 1fr", gap: 16 }}>
        <Column title="Classic restart" col={a} note="No preparation." />
        <Column title="Prepared restart" col={b} note="Coordinator prepares, then catches up." />
      </div>
      <div style={{ marginTop: 16 }}><StoryRun story="e31e-staged-update-survives-bmc-reboot" title="A half-done update survives a BMC reboot (E31e)" testid="blind-resume" /></div>
    </>
  );
}
