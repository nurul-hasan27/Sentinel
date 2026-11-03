/** TransportStrip.tsx — the path of a live run, lit by what happened (P10).
 *  Plain English: four boxes, your browser → the cloud bench → the story runner → the emulated BMC. It lights up as the run really moves: request
 *  sent, run accepted (first event came back), blocks running, finished, or the connection dropped. Only shown for live runs.
 *  Links: src/screens/Journey.tsx, src/bench/status.ts, docs/adr/0058-status-page-without-cloud-credentials.md */
export interface Transport { t0: number; first?: number; last?: number; ended?: number }
type Phase = "ok" | "run" | "bad" | "off";

export function transportPhases(t: Transport, events: number, done: string | null | undefined): { id: string; label: string; plain: string; phase: Phase; at?: number }[] {
  const sec = (x?: number) => (x == null ? undefined : Math.round((x - t.t0) / 100) / 10);
  const dropped = typeof done === "string" && /connection|lost|closed|network/i.test(done);
  const failed = typeof done === "string";
  return [
    { id: "browser", label: "Your browser", plain: "Asked the bench to run the story.", phase: "ok", at: 0 },
    { id: "cloud", label: "Cloud bench", plain: events > 0 ? "Accepted the run and is sending events back." : failed ? "No answer." : "Waiting for the bench to accept the run…",
      phase: events > 0 ? "ok" : failed ? "bad" : "run", at: sec(t.first) },
    { id: "runner", label: "Story runner", plain: done === null ? "Finished all steps." : failed ? (dropped ? "Contact lost mid-run." : "Stopped with an error.") : events > 0 ? "Running the blocks one by one." : "Not started.",
      phase: done === null ? "ok" : failed ? "bad" : events > 0 ? "run" : "off", at: sec(done === undefined ? t.last : t.ended) },
    { id: "bmc", label: "Emulated BMC", plain: events > 0 ? "Answering the probes (emulated, not real hardware)." : "Not reached yet.", phase: events > 0 && !failed ? (done === null ? "ok" : "run") : failed ? "bad" : "off" },
  ];
}

const COLOR: Record<Phase, string> = { ok: "var(--okI)", run: "var(--blueI, #2563eb)", bad: "var(--badI, #c0392b)", off: "var(--muteI)" };

export default function TransportStrip({ t, events, done }: { t: Transport; events: number; done: string | null | undefined }) {
  const parts = transportPhases(t, events, done);
  return (
    <div className="card tight" data-testid="transport-strip" style={{ margin: "14px 0" }} aria-label="Path of the live run">
      <div className="row" style={{ gap: 6, flexWrap: "nowrap", overflowX: "auto" }}>
        {parts.map((p, i) => (
          <div key={p.id} className="row" style={{ gap: 6, flexWrap: "nowrap", flex: "1 1 0", minWidth: 150 }} data-testid={`transport-${p.id}`} data-phase={p.phase}>
            {i > 0 && <div style={{ height: 3, flex: "0 0 18px", background: COLOR[p.phase], opacity: p.phase === "off" ? 0.4 : 1 }} />}
            <div style={{ border: `2px solid ${COLOR[p.phase]}`, borderRadius: 12, padding: "8px 10px", flex: 1, minWidth: 0 }}>
              <div style={{ fontWeight: 700, fontSize: 13 }}>{p.label}{p.at != null && <span className="mono faint" style={{ fontWeight: 500 }}> · {p.at}s</span>}</div>
              <div className="tiny muted" style={{ marginTop: 2 }}>{p.plain}</div>
            </div>
          </div>
        ))}
      </div>
    </div>
  );
}
