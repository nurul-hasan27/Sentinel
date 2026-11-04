/** LiveBench.tsx — the cloud bench status and the "run live" door (P10).
 *  Plain English: shows whether the cloud machine is awake, draws the path a request takes (your browser, the internet, the cloud bench, the runner,
 *  the emulated BMC) and lights each part according to what the last check saw. If awake and this is the live console you can pick a story and run it;
 *  if asleep, it says so and sends you to the saved replays instead of showing a browser error.
 *  Links: src/bench/status.ts, docs/DEMO-LIVE-SERVER.md, docs/adr/0058-status-page-without-cloud-credentials.md */
import { useCallback, useEffect, useRef, useState } from "react";
import { api, STATIC } from "../api";
import { BENCH_URL, COPY, probeBench, runErrorCopy, type Probe } from "../bench/status";
import { useData } from "../ui/useData";
import { Chip, Emulated, PageHead, Section, Spinner } from "../ui/kit";

const POLL_MS = 20000;
/** How long to wait for the bench before calling it asleep. 6 s by default; tests shorten it with localStorage "sentinel.bench_timeout_ms". */
const waitMs = () => { try { return Number(localStorage.getItem("sentinel.bench_timeout_ms")) || 6000; } catch { return 6000; } };

const PARTS: { id: string; label: string; plain: string; eng: string }[] = [
  { id: "browser", label: "Your browser", plain: "Where you are looking at this page.", eng: "Static site (Vercel) or the live console; asks /api/health, opens /ws/run/<id>." },
  { id: "net", label: "The internet", plain: "The road between you and the cloud machine.", eng: "HTTPS to the Azure DNS name; Caddy terminates TLS and forwards to 127.0.0.1:8765." },
  { id: "api", label: "Cloud bench console", plain: "The program on the cloud machine that takes your request.", eng: "sentinel serve (FastAPI) behind a login: viewer = read-only, operator = may run." },
  { id: "runner", label: "Story runner", plain: "Runs the story block by block and writes down every step.", eng: "orchestrator runner: probes (ssh, journal, qmp, wire) feed the normalizer; trace events stream back over WebSocket." },
  { id: "bmc", label: "Emulated BMC", plain: "The pretend BMC and devices. Not real hardware.", eng: "QEMU -M ast2600-evb running the p10 image; emulated accelerator, thermal and power models." },
];

/** Which parts are lit for a state: ok = green, bad = red, off = grey. */
function lit(p: Probe): Record<string, "ok" | "bad" | "off"> {
  const s = p.state;
  if (s === "online") return { browser: "ok", net: "ok", api: "ok", runner: "ok", bmc: p.health?.busy ? "ok" : "ok" };
  if (s === "booting") return { browser: "ok", net: "ok", api: "bad", runner: "off", bmc: "off" };
  if (s === "error") return { browser: "ok", net: "ok", api: "bad", runner: "off", bmc: "off" };
  if (s === "sleeping") return { browser: "ok", net: "bad", api: "off", runner: "off", bmc: "off" };
  return { browser: "ok", net: "off", api: "off", runner: "off", bmc: "off" };
}
const COLOR = { ok: "var(--okI)", bad: "var(--badI, #c0392b)", off: "var(--muteI)" } as const;

export function PathDiagram({ probe }: { probe: Probe }) {
  const L = lit(probe), W = 150, G = 36;
  return (
    <svg viewBox={`0 0 ${PARTS.length * (W + G)} 110`} role="img" aria-label="Path from your browser to the emulated BMC" data-testid="live-path" style={{ width: "100%", maxWidth: 980 }}>
      {PARTS.map((p, i) => {
        const x = i * (W + G), c = COLOR[L[p.id]];
        return (
          <g key={p.id} data-testid={`live-part-${p.id}`} data-lit={L[p.id]}>
            {i > 0 && <line x1={x - G} y1={50} x2={x} y2={50} stroke={COLOR[L[PARTS[i - 1].id] === "ok" && L[p.id] === "ok" ? "ok" : L[p.id] === "bad" ? "bad" : "off"]} strokeWidth={3} strokeDasharray={L[p.id] === "ok" ? "" : "6 5"} />}
            <rect x={x} y={20} width={W} height={60} rx={14} fill="var(--card)" stroke={c} strokeWidth={2.5} />
            <text x={x + W / 2} y={55} textAnchor="middle" fontSize={13} fontWeight={700} fill="var(--ink)">{p.label}</text>
            <circle cx={x + W - 12} cy={32} r={5} fill={c} />
          </g>
        );
      })}
      {probe.rtt_ms != null && <text x={(W + G) * 1.5} y={104} textAnchor="middle" fontSize={11} fill="var(--muteI)">round trip {probe.rtt_ms} ms</text>}
    </svg>
  );
}

function RunDoor({ probe }: { probe: Probe }) {
  const stories = useData("live-stories", () => api.stories());
  const [file, setFile] = useState(""), [busy, setBusy] = useState(false), [err, setErr] = useState<string | null>(null);
  useEffect(() => { if (!file && stories.data?.length) setFile((stories.data.find((s) => s.story === "hello-bmc") ?? stories.data[0]).file); }, [stories.data, file]);
  const run = async () => {
    setBusy(true); setErr(null);
    try { const r = await api.startRun(file); location.hash = `#/run/live/${r.run_id}`; }
    catch (e) { setErr(String((e as Error).message ?? e)); }
    finally { setBusy(false); }
  };
  const ec = err ? runErrorCopy(err) : null;
  return (
    <div className="card" data-testid="live-run-door">
      <div className="row" style={{ gap: 10 }}>
        <select aria-label="Story" value={file} onChange={(e) => setFile(e.target.value)} style={{ flex: 1, minWidth: 220, padding: 10, borderRadius: 10 }}>
          {(stories.data ?? []).map((s) => <option key={s.file} value={s.file}>{s.title || s.story}</option>)}
        </select>
        <button className="btn" onClick={run} disabled={busy || !file || probe.health?.busy} data-testid="live-run-btn">{busy ? "Starting…" : probe.health?.busy ? "Bench is busy" : "Run live"}</button>
      </div>
      <p className="small muted" style={{ marginTop: 10 }}>The emulator runs one story at a time. The run opens in the player, block by block, with the same explanations as the replay.</p>
      {ec && <div className="errbox" role="alert" data-testid="live-run-error"><b>{ec.title}.</b> {ec.plain}</div>}
    </div>
  );
}

export default function LiveBench() {
  const [probe, setProbe] = useState<Probe>({ state: "checking", at: Date.now(), detail: "" });
  const [log, setLog] = useState<Probe[]>([]);
  const tick = useRef(0);
  const check = useCallback(async () => {
    const mine = ++tick.current;
    setProbe((p) => ({ ...p, state: "checking" }));
    const r = await probeBench(BENCH_URL, waitMs());
    if (mine === tick.current) { setProbe(r); setLog((l) => [r, ...l].slice(0, 8)); }
  }, []);
  useEffect(() => { check(); const id = setInterval(check, POLL_MS); return () => { clearInterval(id); tick.current++; }; }, [check]);
  const c = COPY[probe.state];
  const liveConsole = !STATIC && probe.state === "online";
  return (
    <div className="page">
      <PageHead eyebrow="Stories · live bench" title="Run it" highlight="live" hl="lif" after="on the cloud bench"
        lede="A real run of the emulated system on a cloud machine. When the machine is asleep this page says so and the saved replays take over." />
      <div className="row" style={{ margin: "14px 0" }}><Emulated /></div>
      <div className="card rise" data-testid="live-status" data-state={probe.state}>
        <div className="row" style={{ justifyContent: "space-between" }}>
          <div className="row" style={{ gap: 10 }}>
            {probe.state === "checking" ? <Spinner /> : <Chip kind={c.chip}>{probe.state}</Chip>}
            <h3 className="h3" style={{ margin: 0 }}>{c.title}</h3>
          </div>
          <button className="btn ghost" onClick={check} data-testid="live-recheck">Check again</button>
        </div>
        <p className="muted" style={{ margin: "10px 0 4px" }}>{c.plain}</p>
        <p className="small" style={{ margin: 0 }}><b>What now:</b> {c.next}</p>
        {STATIC && probe.state === "online" && BENCH_URL && <p style={{ margin: "14px 0 0" }}><a className="btn primary" href={BENCH_URL} data-testid="live-open-top">Open the live bench and run a story →</a> <span className="small muted">Log in with the viewer or operator login you were given. Only the operator can press Run live.</span></p>}
        <p className="tiny faint" style={{ marginTop: 10 }} data-testid="live-detail">{probe.detail}{probe.since ? ` · published: since ${probe.since}` : ""}{probe.health?.image ? ` · image ${probe.health.image}` : ""}</p>
      </div>
      <Section id="path" eyebrow="The path" title="Where your request goes" lede="Each box lights up from what the last check saw. Grey means we could not see it.">
        <PathDiagram probe={probe} />
        <div className="grid g260" style={{ marginTop: 18 }}>
          {PARTS.map((p) => (
            <div key={p.id} className="card tight"><b>{p.label}</b><div className="small muted" style={{ marginTop: 4 }}>{p.plain}</div><div className="tiny faint" style={{ marginTop: 6 }}>{p.eng}</div></div>
          ))}
        </div>
      </Section>
      <Section id="act" eyebrow="What you can do" title={liveConsole ? "Start a run" : "Choose"}>
        {liveConsole && <RunDoor probe={probe} />}
        <div className="row" style={{ gap: 12, marginTop: 12 }}>
          {STATIC && probe.state === "online" && BENCH_URL && <a className="btn" href={BENCH_URL} data-testid="live-open">Open the live bench</a>}
          <a className="btn ghost" href="#/stories" data-testid="live-replay-link">Watch the saved replays</a>
        </div>
      </Section>
      {log.length > 0 && (
        <Section id="log" eyebrow="Checks" title="Recent checks">
          <div className="card tight small" data-testid="live-log">
            {log.map((l) => <div key={l.at} className="row" style={{ gap: 10 }}><span className="mono faint">{new Date(l.at).toLocaleTimeString()}</span><Chip kind={COPY[l.state].chip}>{l.state}</Chip><span className="muted">{l.detail}</span></div>)}
          </div>
        </Section>
      )}
    </div>
  );
}
