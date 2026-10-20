import { useEffect, useState } from "react";
import { api } from "../api";
import type { TraceEvent } from "../types";

/** "Bug vs fix": the same story run against two builds, side by side. Every row is a real trace event with its probe. */
function Column({ title, runId, events }: { title: string; runId: string; events: TraceEvent[] }) {
  const trust = events.filter((e) => e.plane === "trust" && e.source.probe !== "orchestrator");
  const answers = events.filter((e) => e.kind === "decision" && e.plane === "trust");
  const final = answers[answers.length - 1];
  return (
    <section className="card" data-testid={`compare-${title.split(" ")[0].toLowerCase()}`}>
      <h2>{title}</h2>
      <p className="mono">{runId}</p>
      <p data-testid="compare-outcome"><strong>Final answer:</strong> {final ? `${final.title_plain} — ${final.result}` : "no decision was made (the build never judged the device)"}</p>
      <table><tbody>
        {trust.map((e) => (
          <tr key={e.seq} className={e.status === "fail" ? "fail" : ""} data-testid="compare-hop">
            <td className="mono">{e.t_ms} ms</td><td>{e.status === "ok" ? "✓" : "✗"} {e.title_plain}</td><td className="mono">via {e.source.probe}</td>
          </tr>
        ))}
      </tbody></table>
    </section>
  );
}

/** Without ids: the newest recorded runs of the flagship story are sorted into fixed / unfixed by what their own trace says
 *  ("The BMC has NO provisioned trust anchors" can only come from the unfixed build). */
function useAutoPair() {
  const [pair, setPair] = useState<{ fixed?: string; unfixed?: string } | null>(null);
  useEffect(() => {
    (async () => {
      const runs = (await api.runs()).filter((r) => r.story === "forged-part-refused").slice(0, 6);
      const out: { fixed?: string; unfixed?: string } = {};
      for (const r of runs) {
        const t = await api.trace(r.run_id).catch(() => null);
        if (!t) continue;
        const un = t.events.some((e) => e.title_plain.startsWith("The BMC has NO provisioned trust anchors"));
        if (un && !out.unfixed) out.unfixed = r.run_id;
        if (!un && !out.fixed) out.fixed = r.run_id;
      }
      setPair(out);
    })().catch(() => setPair({}));
  }, []);
  return pair;
}

export default function Compare({ fixedRun, unfixedRun }: { fixedRun?: string; unfixedRun?: string }) {
  const auto = useAutoPair();
  const fx = fixedRun ?? auto?.fixed, un = unfixedRun ?? auto?.unfixed;
  const [a, setA] = useState<TraceEvent[] | null>(null);
  const [b, setB] = useState<TraceEvent[] | null>(null);
  useEffect(() => {
    if (fx) api.trace(fx).then((t) => setA(t.events)).catch(() => setA([]));
    if (un) api.trace(un).then((t) => setB(t.events)).catch(() => setB([]));
  }, [fx, un]);
  return (
    <>
      <h1>Bug vs fix</h1>
      <p>The same story, the same forged part, two builds of the BMC software. Left: with the fixes. Right: the open-source chain as it stood before identity checking existed, without trust anchors. On the right the BMC never asks the device who it is, so nothing stops the part (its "allow" is the absence of any check, not a decision about this device).</p>
      {(!fixedRun && auto && (!auto.fixed || !auto.unfixed)) ? <p data-testid="compare-missing">Needs one recorded run of the flagship story on each build.</p> : (!a || !b || !fx || !un) ? <p>Loading…</p> : (
        <div style={{ display: "grid", gridTemplateColumns: "1fr 1fr", gap: 16 }}>
          <Column title="Fixed build" runId={fx} events={a} />
          <Column title="Unfixed build" runId={un} events={b} />
        </div>
      )}
    </>
  );
}
