import { useEffect, useState } from "react";
import { api } from "../api";
import type { RunInfo } from "../types";

/** Break it: every saved run of a story, side by side, so the fault variants of one scenario can be compared. Only real saved runs are listed. Design: canvas board 04. */
export default function BreakIt() {
  const [runs, setRuns] = useState<RunInfo[] | null>(null);
  const [story, setStory] = useState("");
  useEffect(() => { api.runs().then(setRuns).catch(() => setRuns([])); }, []);
  const stories = [...new Set((runs ?? []).map((r) => r.story))].sort();
  const shown = (runs ?? []).filter((r) => r.story === story);
  return (<>
    <h1>Break it <span className="badge">BUILT</span></h1>
    <p>Pick a story and see every saved run of it: the clean run and the runs where something was broken. Open any of them as a replay or compare two. Nothing here is generated; a story with one run shows one run.</p>
    <select value={story} onChange={(e) => setStory(e.target.value)} aria-label="story" data-testid="breakit-story">
      <option value="">Choose a story…</option>{stories.map((s) => <option key={s} value={s}>{s}</option>)}
    </select>
    {runs === null ? <p>Loading…</p> : story && (
      <table data-testid="breakit-runs"><thead><tr><th>Run</th><th>Result</th><th>Saved</th><th /></tr></thead><tbody>
        {shown.map((r, i) => (<tr key={r.run_id}><td className="mono">{r.run_id}</td><td className={r.ok ? "okc" : "err"}>{r.ok ? "passed" : "failed"}</td><td>{r.date.slice(0, 16).replace("T", " ")}</td>
          <td><a href={`#/run/replay/${r.run_id}`}>Replay</a>{i > 0 && <> · <a href={`#/compare/${shown[0].run_id}/${r.run_id}`}>Compare with newest</a></>}</td></tr>))}
      </tbody></table>)}
  </>);
}
