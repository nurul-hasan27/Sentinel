import { useEffect, useState } from "react";
import { api, STATIC, STATIC_NOTE } from "../api";
import type { RunInfo, StoryInfo } from "../types";

export default function Picker() {
  const [stories, setStories] = useState<StoryInfo[]>([]);
  const [runs, setRuns] = useState<RunInfo[]>([]);
  const [err, setErr] = useState("");
  const [busy, setBusy] = useState("");
  const [stepMode, setStepMode] = useState(false);
  useEffect(() => { api.stories().then(setStories).catch((e) => setErr(String(e))); api.runs().then(setRuns).catch(() => {}); }, []);

  async function runLive(file: string) {
    setBusy(file); setErr("");
    try { const r = await api.startRun(file, stepMode); location.hash = `#/run/live/${r.run_id}`; }
    catch (e) { setErr(String(e)); setBusy(""); }
  }
  return (
    <>
      <h1>Watch a server protect itself, one hop at a time.</h1>
      <p>Every line you see comes from a real probe on the emulated BMC. {STATIC ? "This is a replay-only copy: pick a story and replay a saved run. Nothing runs here." : "Pick a story to run it live, or replay a recorded run."}</p>
      {err && <p className="err" data-testid="error">{err}</p>}
      <label className="row"><input type="checkbox" disabled={STATIC} checked={stepMode} onChange={(e) => setStepMode(e.target.checked)} data-testid="step-mode" /> Step through (wait for “Next step” before each step)</label>
      <h2>Stories</h2>
      <div className="grid" data-testid="story-list">
        {stories.map((s) => (
          <div className="card" key={s.file}>
            <span className="badge">BUILT</span>
            <h3>{s.title}</h3>
            <p>{s.audience_note}</p>
            <p className="mono">{s.file} · {s.steps} steps</p>
            <div className="row">
              {STATIC ? (<>
                <button className="primary" disabled data-testid={`run-${s.story}`} title={STATIC_NOTE}>Run live (switched off)</button>
                {(() => { const r = runs.find((x) => x.story === s.story); return r ? <a href={`#/run/replay/${r.run_id}`} data-testid={`replay-${s.story}`}>Replay saved run</a> : null; })()}
                <span style={{ color: "var(--ink3)" }}>{STATIC_NOTE}</span></>) :
              <button className="primary" disabled={!!busy} onClick={() => runLive(s.file)} data-testid={`run-${s.story}`}>{busy === s.file ? "Starting…" : "Run live"}</button>}
            </div>
          </div>
        ))}
        {stories.length === 0 && !err && <p>No stories found.</p>}
      </div>
      <h2>Recorded runs (replay)</h2>
      <table data-testid="run-list"><tbody>
        {runs.map((r) => (
          <tr key={r.run_id}>
            <td className="mono">{r.run_id}</td><td>{r.story}</td>
            <td><span className={`badge ${r.ok ? "ok" : "fail"}`}>{r.ok ? "PASSED" : "FAILED"}</span></td>
            <td><a href={`#/run/replay/${r.run_id}`}>Replay</a> · <a href={`#/evidence/${r.run_id}`}>Evidence</a></td>
          </tr>
        ))}
      </tbody></table>
    </>
  );
}
