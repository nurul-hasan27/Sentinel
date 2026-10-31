/** JourneyPick.tsx — the Journey player's front page: choose a saved run to replay, newest flagship first.
 *  Plain English: every replayable run as a card; the big one at the top is the newest flagship story.
 *  Links: canvas board "Stories · Journey player"; docs/adr/0054-console-from-canvas.md */
import { useMemo } from "react";
import { api, STATIC, STATIC_NOTE } from "../api";
import { CardsSkeleton, Chip, Empty, ErrorBox, PageHead, Section, Skeleton } from "../ui/kit";
import { prefetch, useData } from "../ui/useData";
import type { RunInfo, StoryInfo } from "../types";

const FLAGSHIPS = ["bad-night-in-the-rack", "flagship-rack-day", "flagship-update-under-fire"];
const when = (r: RunInfo) => { const m = /^(\d{4})(\d{2})(\d{2})T(\d{2})(\d{2})/.exec(r.run_id); return m ? `${m[1]}-${m[2]}-${m[3]} ${m[4]}:${m[5]} UTC` : r.date.slice(0, 16).replace("T", " "); };
const warm = (id: string) => prefetch(`trace:${id}`, () => api.trace(id));

export default function JourneyPick() {
  const runs = useData("runs", api.runs);
  const stories = useData("stories", api.stories);
  const title = (r: RunInfo) => stories.data?.find((s: StoryInfo) => s.story === r.story)?.title ?? r.story;
  const { hero, rest } = useMemo(() => {
    const list = [...(runs.data ?? [])].sort((a, b) => b.run_id.localeCompare(a.run_id));
    const hero = list.find((r) => r.ok && FLAGSHIPS.includes(r.story)) ?? list[0];
    return { hero, rest: list.filter((r) => r !== hero) };
  }, [runs.data]);

  return (
    <div className="page">
      <PageHead eyebrow="Stories · Journey player" title="Pick a run and watch it" highlight="hop by hop." hl="sig"
        lede={<>Every card is a saved run of the emulated BMC. The player shows each message, the decision behind it, the raw bytes and the original record. {STATIC ? "This copy only replays; nothing runs here." : "To start a new run, use the story library."}</>} />

      <Section first>
        {runs.loading ? <Skeleton h={190} r={22} /> : runs.error ? <ErrorBox error={runs.error} /> : !hero ? <Empty>No saved runs yet. Run a story from the story library, then come back.</Empty> : (
          <a href={`#/run/replay/${hero.run_id}`} className="lift rise" data-testid="journey-hero" onMouseEnter={() => warm(hero.run_id)}
            style={{ display: "flex", flexWrap: "wrap", gap: 20, alignItems: "center", justifyContent: "space-between", textDecoration: "none", color: "#fff", background: "#02093a", borderRadius: 24, padding: "28px 30px" }}>
            <div style={{ minWidth: 0, flex: "1 1 460px" }}>
              <div className="mono" style={{ fontSize: 11, fontWeight: 600, letterSpacing: ".06em", color: "#ffd27a" }}>NEWEST FLAGSHIP · SAVED RUN · EMULATED</div>
              <div style={{ fontSize: "clamp(22px, 2.6vw, 30px)", fontWeight: 700, letterSpacing: "-.6px", lineHeight: 1.2, marginTop: 8 }}>{title(hero)}</div>
              <div className="mono" style={{ fontSize: 12, color: "rgba(255,255,255,.72)", marginTop: 8, overflowWrap: "anywhere" }}>{hero.run_id} · {when(hero)} · {hero.ok ? "passed" : "failed"}</div>
            </div>
            <span className="btn" style={{ background: "#0075de", color: "#fff", border: 0, boxShadow: "0 8px 20px rgba(0,117,222,.35)" }}>
              <svg viewBox="0 0 24 24" width="14" height="14" aria-hidden="true"><path d="M7 4.5v15l12-7.5z" fill="#fff" /></svg>Play this run
            </span>
          </a>
        )}
      </Section>

      <Section eyebrow="All saved runs" title="Every run you can replay" right={<Chip kind="emu">{STATIC ? STATIC_NOTE : "SAVED RUNS · EMULATED"}</Chip>}>
        {runs.loading ? <CardsSkeleton n={6} /> : runs.error ? null : rest.length === 0 ? <Empty>No other saved runs.</Empty> : (
          <div className="grid g260" data-testid="journey-runs">
            {rest.map((r, i) => (
              <a key={r.run_id} href={`#/run/replay/${r.run_id}`} className="card tight lift rise" onMouseEnter={() => warm(r.run_id)}
                style={{ textDecoration: "none", color: "var(--ink)", display: "flex", flexDirection: "column", gap: 8, animationDelay: `${Math.min(i, 8) * 0.04}s` }}>
                <div className="row" style={{ justifyContent: "space-between", gap: 8 }}>
                  <span className="mono faint" style={{ fontSize: 11 }}>{when(r)}</span>
                  <Chip kind={r.ok ? "ok" : "bad"}>{r.ok ? "passed" : "failed"}</Chip>
                </div>
                <div style={{ fontWeight: 600, lineHeight: 1.35, fontSize: 15 }}>{title(r)}</div>
                <div className="mono faint" style={{ fontSize: 11, overflowWrap: "anywhere", marginTop: "auto" }}>{r.run_id}</div>
                <span className="small" style={{ color: "var(--blue)", fontWeight: 600 }}>Replay →</span>
              </a>
            ))}
          </div>
        )}
      </Section>
    </div>
  );
}
