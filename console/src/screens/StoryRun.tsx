/** StoryRun.tsx — finds the newest saved run of a story and shows its key events as a compact step list.
 *  Plain English: "what happened in this recorded run", read from its trace file only; shared by the Features screens.
 *  Links: docs/adr/0054-console-from-canvas.md */
import { useMemo, useState, type ReactNode } from "react";
import { api } from "../api";
import type { TraceEvent } from "../types";
import { useData } from "../ui/useData";
import { Chip, Empty, ErrorBox, Skeleton, StepRow } from "../ui/kit";

export interface Found { runId: string; ok: boolean; events: TraceEvent[] }

/** The newest saved run of `story` (or exactly `given`) that has a non-empty trace; "none" when there is none. */
export async function newestRun(story: string, given?: string): Promise<Found | "none"> {
  const runs = (await api.runs()).filter((r) => (given ? r.run_id === given : r.story === story));
  for (const r of runs) {
    const t = await api.trace(r.run_id).catch(() => null);
    if (t && t.events.length) return { runId: r.run_id, ok: r.ok, events: t.events };
  }
  return "none";
}

/** Cached: the same story asked twice on a page (or on a revisit) costs one request. */
export function useNewest(story: string, given?: string) {
  return useData<Found | "none">(`newest:${story}:${given ?? ""}`, () => newestRun(story, given));
}

const NOISE = /pushed an event|log entry now exists|A state value changed|Subscribed to the BMC's live event stream|^Presenter pause$/;
/** The events worth showing: what the BMC and the devices did, not the runner's own "step started/passed" bookkeeping or boot chatter. */
export function keyEvents(events: TraceEvent[], keep?: RegExp): TraceEvent[] {
  return events.filter((e) => {
    if (e.source.probe === "orchestrator" && /^(step \d+ started|passed)$/.test(e.result ?? "")) return false;
    if (keep) return keep.test(e.title_plain);
    if (NOISE.test(e.title_plain)) return false;
    if (e.kind === "process" && (e.source.probe === "emulator" || e.source.probe === "journal")) return false;
    return true;
  });
}

/** The "PASSED · replay of a saved run" line every Features card carries. */
export function RunLine({ f }: { f: Found }) {
  return (
    <div className="row small" style={{ gap: 8, marginTop: 6 }}>
      <span className="mono faint" style={{ overflowWrap: "anywhere" }}>{f.runId}</span>
      <Chip kind={f.ok ? "ok" : "bad"}>{f.ok ? "PASSED" : "FAILED"}</Chip>
      <span className="faint">replay of a saved run</span>
    </div>
  );
}

export function StoryRunSkeleton() {
  return <div className="stack" style={{ gap: 10, marginTop: 14 }}>{Array.from({ length: 5 }, (_, i) => <Skeleton key={i} h={34} />)}</div>;
}

export default function StoryRun({ story, runId, title, keep, testid, limit = 10, right, children }:
  { story: string; runId?: string; title: string; keep?: RegExp; testid: string; limit?: number; right?: ReactNode; children?: ReactNode }) {
  const { data: f, error } = useNewest(story, runId);
  const [all, setAll] = useState(false);
  const rows = useMemo(() => (f && f !== "none" ? keyEvents(f.events, keep) : []), [f, keep]);
  const shown = all ? rows : rows.slice(0, limit);
  return (
    <section className="card" data-testid={testid}>
      <div className="row" style={{ justifyContent: "space-between", alignItems: "start" }}>
        <h3 className="h3">{title}</h3>{right}
      </div>
      {error ? <ErrorBox error={error} /> : f === undefined ? <StoryRunSkeleton /> : f === "none" ? (
        <div style={{ marginTop: 12 }}><Empty testid={testid + "-missing"}>No saved run of <span className="mono">{story}</span> in this copy. Run it, then reload.</Empty></div>
      ) : (
        <>
          <RunLine f={f} />
          {children}
          <div style={{ marginTop: 8 }}>
            {shown.map((e, i) => <StepRow key={e.seq} n={i + 1} title={e.title_plain} result={e.result} status={e.status === "fail" ? "fail" : e.status === "skipped" ? "skipped" : "ok"} />)}
          </div>
          {rows.length > limit && (
            <button type="button" className="btn ghost sm" style={{ marginTop: 12 }} aria-expanded={all} onClick={() => setAll(!all)}>
              {all ? "Show fewer" : `Show all ${rows.length} recorded steps`}
            </button>
          )}
        </>
      )}
    </section>
  );
}
