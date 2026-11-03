/** Journey.tsx — the Journey player: one run (live or a saved replay), hop by hop, with the path, the plain story, the engineering detail and the raw bytes.
 *  Plain English: watch every message of a run travel through the emulated BMC, step through it like a video, and open the original record behind any step.
 *  Links: canvas board "Stories · Journey player"; docs/adr/0054-console-from-canvas.md; docs/DEMO_SYSTEM.md (trace schema) */
import { useEffect, useMemo, useRef, useState, type CSSProperties } from "react";
import { Background, Controls, MarkerType, ReactFlow, type Edge, type Node } from "@xyflow/react";
import "@xyflow/react/dist/style.css";
import { api, openStream, type Waiting } from "../api";
import TransportStrip, { type Transport } from "../bench/TransportStrip";
import ThermalChart from "./ThermalChart";
import { Chip, Dot, ErrorBox, Skeleton, Spinner, planeTone, tone } from "../ui/kit";
import { useData } from "../ui/useData";
import type { Mode, NodeInfo, Plane, TraceEvent } from "../types";

const RAW: Record<string, string> = { emulator: "serial.jsonl", journal: "journal.jsonl", dbus: "dbus.jsonl", redfish: "redfish.jsonl", qmp: "qmp.jsonl" };
const colour = (p: Plane) => tone(planeTone(p)).c;
const WHERE_X: Record<string, number> = { host: 0, external: 0, bmc: 380 };
const PALETTE = ["#0a6fd6", "#6d4fe8", "#e89d01", "#22b573", "#e03a22", "#0b8aa6", "#946450"];
const PLANE_NAME: Record<string, string> = { signal: "Signal", trust: "Trust", shield: "Shield", lifecycle: "Lifecycle", facility: "Facility", scale: "Scale", core: "Core", observe: "Observe", system: "System" };
const fmtMs = (ms: number) => (ms < 1000 ? `${ms} ms` : ms < 60000 ? `${(ms / 1000).toFixed(ms < 10000 ? 2 : 1)} s` : `${Math.floor(ms / 60000)} min ${Math.round((ms % 60000) / 1000)} s`);

/** Small "a / b / c / d" section label of the detail panel. */
function Label({ k, children, right }: { k: string; children: string; right?: string }) {
  return (
    <div style={{ display: "flex", alignItems: "center", gap: 8, fontSize: 12, fontWeight: 600, color: "var(--blue)", letterSpacing: ".03em", marginBottom: 8 }}>
      <span style={{ width: 18, height: 18, borderRadius: 6, background: "var(--blueT)", display: "inline-flex", alignItems: "center", justifyContent: "center", fontSize: 10.5 }}>{k}</span>
      <span style={{ textTransform: "uppercase" }}>{children}</span>
      {right && <><span style={{ flex: 1 }} /><span className="mono" style={{ fontSize: 11, color: "var(--ink2)", fontWeight: 500 }}>{right}</span></>}
    </div>
  );
}

/** Raw bytes with each decoded field's byte range coloured, plus the field list. Hover/click a field (or a byte) to link them. */
function BytesView({ hex, fields }: { hex: string; fields: NonNullable<TraceEvent["fields"]> }) {
  const [sel, setSel] = useState<number | null>(null);
  const [hover, setHover] = useState<number | null>(null);
  const bytes = useMemo(() => hex.match(/.{2}/g) ?? [], [hex]);
  const owner = useMemo(() => {
    const o: (number | null)[] = bytes.map(() => null);
    fields.forEach((f, i) => { if (f.byte_range) for (let k = f.byte_range[0]; k <= f.byte_range[1] && k < bytes.length; k++) o[k] = i; });
    return o;
  }, [bytes, fields]);
  const focus = hover ?? sel;
  return (
    <div data-testid="bytes-view">
      <Label k="c" right={`${bytes.length} bytes · ${fields.length} fields`}>Byte inspector</Label>
      <div data-testid="hex-dump" className="mono" style={{ display: "flex", flexWrap: "wrap", gap: 3, padding: 10, borderRadius: 14, background: "var(--card2)", border: "1px solid var(--line)", maxHeight: 220, overflow: "auto", fontSize: 11.5 }}>
        {bytes.map((b, k) => {
          const o = owner[k];
          const on = o !== null && (focus === null || focus === o);
          return (
            <span key={k} onMouseEnter={() => o !== null && setHover(o)} onMouseLeave={() => setHover(null)} title={o !== null ? `byte ${k} · ${fields[o].name}` : `byte ${k}`}
              style={{ padding: "2px 4px", borderRadius: 5, background: o !== null ? PALETTE[o % PALETTE.length] + (on ? "44" : "14") : "transparent", outline: focus !== null && focus === o ? `1.5px solid ${PALETTE[o! % PALETTE.length]}` : "none", transition: "background .15s ease" }}>{b} </span>
          );
        })}
      </div>
      <div className="tiny faint" style={{ margin: "6px 2px 8px" }}>Hover a byte or a field to link them; click a field to keep it marked.</div>
      <div data-testid="field-table" style={{ display: "flex", flexDirection: "column", gap: 3, maxHeight: 260, overflow: "auto" }}>
        {fields.map((f, i) => (
          <button key={i} type="button" onClick={() => setSel(sel === i ? null : i)} onMouseEnter={() => setHover(i)} onMouseLeave={() => setHover(null)} aria-pressed={sel === i}
            style={{ display: "grid", gridTemplateColumns: "10px minmax(0,1.1fr) minmax(0,1fr) auto", gap: 10, alignItems: "center", textAlign: "left", minHeight: 34, padding: "6px 10px", borderRadius: 10, border: "1px solid " + (focus === i ? "var(--line2)" : "transparent"), background: focus === i ? "var(--card2)" : "transparent", fontWeight: sel === i ? 700 : 400 }}>
            <span className="dot" style={{ width: 9, height: 9, background: PALETTE[i % PALETTE.length] }} />
            <span className="mono" style={{ fontSize: 12, overflowWrap: "anywhere" }}>{f.name}</span>
            <span style={{ fontSize: 12.5, color: "var(--ink2)", overflowWrap: "anywhere" }}>{String(f.value)}</span>
            <span className="mono" style={{ fontSize: 10.5, color: "var(--ink3)", whiteSpace: "nowrap" }}>{f.byte_range ? (f.byte_range[0] === f.byte_range[1] ? `byte ${f.byte_range[0]}` : `bytes ${f.byte_range[0]}–${f.byte_range[1]}`) : "—"}</span>
          </button>
        ))}
      </div>
    </div>
  );
}

const GRADE_WORDS = ["0 · dry / normal", "1 · warning", "2 · critical"];
const GRADE_TONES = ["ok", "warn", "bad"] as const;

/** P07: the firmware update as a row of milestones, the two banks before and after, and the out-of-service time; all read from the trace. */
const LC_STEPS: { key: string; label: string; ok: RegExp; bad?: RegExp }[] = [
  { key: "gate", label: "Gate asks the Coordinator", ok: /^Before the update starts, the gate asks the Coordinator/, bad: /^The update was stopped before it began/ },
  { key: "sent", label: "Image sent", ok: /^The firmware image was sent/ },
  { key: "checked", label: "Device checks it", ok: /^The device checked the image and it is good/, bad: /^The accelerator refuses an update/ },
  { key: "stored", label: "Stored in spare bank", ok: /^New firmware is stored in the spare bank/ },
  { key: "reset", label: "Device restarts", ok: /^The accelerator restarts/ },
  { key: "proved", label: "Proves itself again", ok: /^The new firmware proved itself/, bad: /^The new firmware did not pass the check/ },
  { key: "window", label: "Health window", ok: /^The update is confirmed/, bad: /^(Health check failed|The BMC puts the previous firmware back)/ },
  { key: "back", label: "Rolled back", ok: /^The previous firmware is running again/ },
];

function LifecyclePanel({ events }: { events: TraceEvent[] }) {
  const lc = events.filter((e) => e.plane === "lifecycle");
  if (!lc.length) return null;
  const state = (st: (typeof LC_STEPS)[number]) => {
    const bad = st.bad ? lc.filter((e) => st.bad!.test(e.title_plain)).length : 0;
    const ok = lc.filter((e) => st.ok.test(e.title_plain) && e.status !== "fail").length;
    return bad && !ok ? "failed" : ok ? (bad ? "recovered" : "done") : bad ? "failed" : "none";
  };
  const banks = lc.filter((e) => /^Device runs /.test(e.title_plain)).map((e) => {
    const m = /A=([^\s;]+) B=([^\s;]+)/.exec(e.result ?? ""); const a = /from bank ([AB])/.exec(e.title_plain);
    return { a: m?.[1] ?? "?", b: m?.[2] ?? "?", active: a?.[1] ?? "?", title: e.title_plain, seq: e.seq };
  });
  const dark = lc.find((e) => /^Out-of-service time/.test(e.title_plain));
  const CHIP: Record<string, CSSProperties> = {
    done: { background: "var(--okT)", color: "var(--okI)" }, recovered: { background: "var(--warnT)", color: "var(--warnI)" },
    failed: { background: "var(--badT)", color: "var(--badI)" }, none: { background: "transparent", color: "var(--ink3)", border: "1px dashed var(--line2)" },
  };
  return (
    <div data-testid="lifecycle-panel" className="card rise" style={{ boxShadow: "inset 0 3px 0 var(--lif)" }}>
      <div className="row" style={{ gap: 8 }}><Dot t="lif" /><b>Firmware update</b><span className="small faint">· emulated device, test packages</span></div>
      <div style={{ display: "flex", flexWrap: "wrap", gap: 6, margin: "12px 0" }}>
        {LC_STEPS.map((st, i) => { const s = state(st); return (
          <span key={st.key} data-testid="lifecycle-chip" data-step={st.key} data-state={s} className="pop"
            style={{ ...CHIP[s], animationDelay: `${i * 0.04}s`, fontSize: 12.5, fontWeight: 600, borderRadius: 9999, padding: "4px 11px", opacity: s === "none" ? 0.7 : 1 }}>{st.label}</span>); })}
      </div>
      {banks.length > 0 && (
        <div data-testid="bank-states" style={{ display: "grid", gap: 8 }}>
          {banks.map((b, i) => (
            <div key={b.seq} data-testid="bank-state" style={{ display: "flex", gap: 8, alignItems: "center", flexWrap: "wrap" }}>
              <span className="small faint" style={{ width: 56 }}>{i === 0 ? "Before" : i === banks.length - 1 ? "After" : "Then"}</span>
              {(["A", "B"] as const).map((n) => (
                <span key={n} style={{ border: `1.5px solid ${b.active === n ? "var(--ok)" : "var(--line2)"}`, background: b.active === n ? "var(--okT)" : "var(--card2)", borderRadius: 10, padding: "4px 12px", fontSize: 13, minWidth: 150 }}>
                  Bank {n}: <b>{n === "A" ? b.a : b.b}</b>{b.active === n ? " · running" : ""}
                </span>
              ))}
            </div>
          ))}
        </div>
      )}
      {dark && <div data-testid="dark-time" className="small" style={{ marginTop: 10 }}>{dark.title_plain}: <b>{dark.result}</b> <span className="faint">(emulated timing)</span></div>}
    </div>
  );
}

/** P07a (H1): the blind window of a BMC restart, read from the trace: what the model rack and the host watchdog did while nobody watched. A MODEL, not hardware. */
function BlindWindowPanel({ events, runId, settled }: { events: TraceEvent[]; runId: string; settled: boolean }) {
  const rows = events.filter((e) => ["facility/thermal-plant", "lifecycle/bmc-self-update", "lifecycle/bmc-recover"].includes(e.block_id ?? "")
    && !/^step \d+ started$|^passed$|^failed$/.test(e.result ?? "") && !/^(Start or read|Restart the BMC the way)/.test(e.title_plain));
  const show = rows.some((e) => e.block_id === "lifecycle/bmc-self-update" || e.block_id === "lifecycle/bmc-recover");
  const { data: doc } = useData(show ? `thermal:${runId}:${settled}` : null, () => api.thermal(runId));
  if (!show) return null;
  return (
    <div data-testid="blind-window-panel" className="card rise" style={{ boxShadow: "inset 0 3px 0 var(--fac)" }}>
      <div className="row" style={{ gap: 8 }}><Dot t="fac" /><b>BMC restart: the blind window</b><span className="small faint">· model rack, not real hardware</span></div>
      {doc && <ThermalChart doc={doc} title="Model rack temperature" />}
      <ol style={{ margin: "10px 0 0", paddingLeft: 20, display: "grid", gap: 4, fontSize: 13.5 }}>
        {rows.map((e) => <li key={e.seq} data-testid="blind-step" className={e.status === "fail" ? "err" : ""}>{e.title_plain} <span className="faint">· {e.result}</span></li>)}
      </ol>
      <div className="tiny faint" style={{ marginTop: 8 }}>Bench-emulated restart of the same image and a model rack: not a real update-manager test; fan behaviour during a real BMC reset is unverified · emulated timings</div>
    </div>
  );
}

/** The Coordinator's graded responses, assembled from the trace: every grade in order, each with the steps that followed it. */
function GradePanel({ events }: { events: TraceEvent[] }) {
  const idx = events.map((e, i) => (/^Coordinator graded it (\d)/.test(e.title_plain) ? i : -1)).filter((i) => i >= 0);
  if (!idx.length) return null;
  return (
    <div data-testid="grade-panel" style={{ display: "grid", gap: 10 }}>
      {idx.map((start, k) => {
        const end = k + 1 < idx.length ? idx[k + 1] : events.length;
        const g = Number(/graded it (\d)/.exec(events[start].title_plain)![1]);
        const t = GRADE_TONES[g] ?? "mute";
        const steps = events.filter((e, i) => i > start && i < end && e.plane === "facility" && /^(Step |Hold |A safety step)/.test(e.title_plain));
        return (
          <div key={start} className="card rise" data-testid="grade-card" style={{ boxShadow: `inset 0 3px 0 ${tone(t).c}` }}>
            <div className="row" style={{ gap: 8 }}>
              <span className="chip" style={{ background: tone(t).t, color: tone(t).i }}>Response grade {GRADE_WORDS[g] ?? g}</span>
              <span className="small muted">{events[start].title_plain.replace(/^Coordinator graded it \d: /, "")}</span>
            </div>
            <ol style={{ margin: "10px 0 0", paddingLeft: 20, display: "grid", gap: 4, fontSize: 13.5 }}>
              {steps.map((e) => <li key={e.seq} data-testid="grade-step" className={e.status === "fail" ? "err" : ""}>{e.title_plain}</li>)}
            </ol>
          </div>
        );
      })}
      <div className="tiny faint">Cooling unit = simulator · power-off is a request, its effect on the emulated host is not claimed · emulated, not real hardware</div>
    </div>
  );
}

const SPEEDS = [0.5, 1, 2, 4];
const roundBtn: CSSProperties = { width: 40, height: 40, minHeight: 40, padding: 0, borderRadius: 9999, border: "1px solid var(--line)", background: "var(--thumb)", display: "inline-flex", alignItems: "center", justifyContent: "center", color: "var(--ink)" };

export default function Journey({ mode, runId }: { mode: Mode; runId: string }) {
  const [events, setEvents] = useState<TraceEvent[]>([]);
  const [done, setDone] = useState<string | null | undefined>(undefined);
  const [sel, setSel] = useState<number | null>(null);
  const [eng, setEng] = useState(false);
  const [inspect, setInspect] = useState(true);
  const [raw, setRaw] = useState<unknown>(null);
  const [rawBusy, setRawBusy] = useState(false);
  const [waiting, setWaiting] = useState<Waiting | null>(null);
  const [nextBusy, setNextBusy] = useState(false);
  const [playing, setPlaying] = useState(false);
  const [speed, setSpeed] = useState(1);
  const [transport, setTransport] = useState<Transport>(() => ({ t0: Date.now() }));
  const logRef = useRef<HTMLDivElement>(null);
  const nodes = useData<Record<string, NodeInfo>>("nodes", api.nodes).data ?? {};
  const runs = useData("runs", api.runs).data;
  const stories = useData("stories", api.stories).data;

  useEffect(() => {
    const buf: TraceEvent[] = [];
    let raf = 0;
    setTransport({ t0: Date.now() });
    // batch bursts of events into one render per frame (replays deliver many events quickly)
    const flush = () => { raf = 0; setEvents([...buf]); const now = Date.now(); setTransport((t) => ({ ...t, first: t.first ?? now, last: now })); };
    const close = openStream(mode, runId, (e) => { buf.push(e); if (!raf) raf = requestAnimationFrame(flush); }, (err) => { if (raf) cancelAnimationFrame(raf); setEvents([...buf]); setDone(err); const now = Date.now(); setTransport((t) => ({ ...t, ended: now })); }, setWaiting);
    return () => { if (raf) cancelAnimationFrame(raf); close(); };
  }, [mode, runId]);
  useEffect(() => { if (waiting) setNextBusy(false); }, [waiting]);

  const n = events.length;
  const idx = sel !== null && sel < n ? sel : n - 1;
  const cur = idx >= 0 ? events[idx] : undefined;

  // follow the newest event inside the log (not the page) unless the viewer picked one
  useEffect(() => { if (sel === null && logRef.current) logRef.current.scrollTop = logRef.current.scrollHeight; }, [n, sel]);

  // playback through the hops
  useEffect(() => {
    if (!playing) return;
    const t = setInterval(() => setSel((s) => {
      const i = s === null ? 0 : s + 1;
      if (i >= n - 1) { setPlaying(false); return n - 1; }
      return i;
    }), 900 / speed);
    return () => clearInterval(t);
  }, [playing, speed, n]);

  const go = (i: number) => { setPlaying(false); setRaw(null); setSel(Math.max(0, Math.min(n - 1, i))); };
  useEffect(() => {
    const onKey = (e: KeyboardEvent) => {
      const t = e.target as HTMLElement;
      if (e.metaKey || e.ctrlKey || e.altKey || (t && t.closest("input, textarea, select, [contenteditable], .react-flow"))) return;
      if (e.key === "ArrowRight") { e.preventDefault(); go(idx + 1); }
      else if (e.key === "ArrowLeft") { e.preventDefault(); go(idx - 1); }
      else if (e.key === " " && !(t && t.closest("button, a"))) { e.preventDefault(); if (!playing && idx >= n - 1) setSel(0); setPlaying((p) => !p); }
    };
    addEventListener("keydown", onKey);
    return () => removeEventListener("keydown", onKey);
  });

  const story = runs?.find((r) => r.run_id === runId)?.story;
  const title = stories?.find((s) => s.story === story)?.title ?? (story ?? runId);
  const mainPlane = useMemo(() => {
    const c = new Map<string, number>();
    for (const e of events) if (e.plane !== "system" && e.plane !== "core") c.set(e.plane, (c.get(e.plane) ?? 0) + 1);
    return [...c.entries()].sort((a, b) => b[1] - a[1])[0]?.[0] as Plane | undefined;
  }, [events]);
  const t0 = events[0]?.t_ms ?? 0;
  const end = n ? events[n - 1].t_ms - t0 : 0;

  const { rfNodes, rfEdges } = useMemo(() => {
    const seen: string[] = [];
    const edgeSet = new Map<string, number>();
    events.forEach((e, i) => {
      for (const id of [e.from, e.to]) if (!seen.includes(id)) seen.push(id);
      if (e.from !== e.to) edgeSet.set(`${e.from}>${e.to}`, i);
    });
    const colY: Record<number, number> = { 0: 0, 380: 0 };
    const rfNodes: Node[] = seen.map((id) => {
      const info = nodes[id];
      const x = WHERE_X[info?.where ?? "bmc"] ?? 380;
      const y = colY[x]; colY[x] += 90;
      const active = cur && (cur.from === id || cur.to === id);
      const c = info ? colour(info.plane) : "var(--line2)";
      return { id, position: { x, y }, data: { label: info?.label ?? id },
        style: { border: `2px solid ${c}`, borderRadius: 14, background: active ? "var(--card2)" : "var(--card)", color: "var(--ink)", fontSize: 12, fontWeight: 600, width: 190, padding: "8px 10px",
                 boxShadow: active ? "0 0 0 4px var(--facT), 0 8px 18px rgba(20,24,40,.12)" : "0 1px 3px rgba(20,24,40,.06)", transition: "box-shadow .25s ease, background .25s ease" } };
    });
    const rfEdges: Edge[] = [...edgeSet.entries()].map(([k, i]) => {
      const [s, t] = k.split(">");
      const on = events[i] === cur;
      return { id: k, source: s, target: t, animated: on, markerEnd: { type: MarkerType.ArrowClosed },
               style: { stroke: events[i].status === "fail" ? "var(--bad)" : on ? "var(--blue)" : "var(--ink3)", strokeWidth: on ? 2.2 : 1.3 } };
    });
    return { rfNodes, rfEdges };
  }, [events, nodes, cur]);

  const durs = useMemo(() => {
    const out: { i: number; d: number; plane: Plane }[] = [];
    for (let i = 0; i + 1 < n; i++) out.push({ i, d: Math.max(0, events[i + 1].t_ms - events[i].t_ms), plane: events[i].plane });
    return out;
  }, [events, n]);
  const top = useMemo(() => [...durs].sort((a, b) => b.d - a.d).slice(0, 3), [durs]);

  async function openDrawer(e: TraceEvent) {
    const file = RAW[e.source.probe];
    if (!file) { setRaw({ note: "Orchestrator step marker: describes what the runner did, not data from the BMC." }); return; }
    setRawBusy(true);
    try { setRaw(await api.raw(runId, file, e.source.ref)); } catch (x) { setRaw({ error: String(x) }); } finally { setRawBusy(false); }
  }

  const live = mode === "live";
  const statusChip = done === undefined ? <Chip kind="blue"><span className="spinner" style={{ width: 10, height: 10 }} />{live ? "RUNNING" : "PLAYING"}</Chip>
    : done ? <Chip kind="bad">STOPPED</Chip> : <Chip kind="ok">FINISHED · {n} EVENTS</Chip>;
  const pt = planeTone(cur?.plane ?? mainPlane ?? "system");
  const curStatusTone = cur?.status === "fail" ? "bad" : cur?.status === "skipped" ? "mute" : "ok";

  return (
    <div className="page" style={{ maxWidth: 1380, paddingBottom: 40 }}>
      {/* ---------- header ---------- */}
      <section className="rise" style={{ display: "flex", flexWrap: "wrap", gap: "16px 24px", alignItems: "end", justifyContent: "space-between" }}>
        <div style={{ minWidth: 0, flex: "1 1 520px" }}>
          <div style={{ display: "flex", flexWrap: "wrap", gap: 6, alignItems: "center" }}>
            <span className={`badge ${mode}`} data-testid="mode-badge">{live ? "LIVE" : "REPLAY"}</span>
            {events[0]?.scenario_id && <Chip>{events[0].scenario_id}</Chip>}
            {mainPlane && <Chip style={{ background: tone(planeTone(mainPlane)).t, color: tone(planeTone(mainPlane)).i }}><Dot t={planeTone(mainPlane)} size={7} />{PLANE_NAME[mainPlane] ?? mainPlane}</Chip>}
            <Chip kind="emu">EMULATED · NOT REAL HARDWARE</Chip>
            {statusChip}
          </div>
          <h1 className="h1" style={{ fontSize: "clamp(26px, 3.4vw, 40px)", margin: "14px 0 6px" }}>{title}</h1>
          <p className="muted" style={{ margin: 0, fontSize: 15, overflowWrap: "anywhere" }}>
            {live ? "Live run on the emulated BMC" : "Saved run, replayed"} · <span className="mono" data-testid="run-id">{runId}</span> · <a href={`#/evidence/${runId}`}>Evidence</a>
            {" · "}{done === undefined ? <Spinner label={live ? "receiving events…" : "loading the saved run…"} /> : done ? <span className="err" data-testid="stream-error">{done}</span> : <span className="okc" data-testid="stream-state">finished</span>}
          </p>
        </div>
        <div style={{ display: "flex", flexWrap: "wrap", gap: 10, alignItems: "center" }}>
          <div className="seg glass" role="group" aria-label="View mode">
            <button type="button" aria-pressed={!inspect} onClick={() => setInspect(false)}>Story</button>
            <button type="button" aria-pressed={inspect} onClick={() => setInspect(true)}>Inspect</button>
          </div>
          <button className="glass gbtn" type="button" onClick={() => setEng(!eng)} aria-pressed={eng} aria-label="Toggle plain or engineering wording" data-testid="toggle-eng"
            style={{ display: "flex", alignItems: "center", gap: 10, padding: "6px 8px 6px 14px", borderRadius: 9999, fontSize: 13.5, fontWeight: 500 }}>
            <span style={{ fontWeight: eng ? 400 : 700, color: eng ? "var(--ink2)" : "var(--ink)" }}>Plain</span>
            <span style={{ position: "relative", width: 44, height: 26, borderRadius: 9999, background: eng ? "var(--blue)" : "rgba(127,127,127,.3)", transition: "background .3s ease", display: "inline-block" }}>
              <span style={{ position: "absolute", top: 3, left: eng ? 21 : 3, width: 20, height: 20, borderRadius: 9999, background: "#fff", boxShadow: "0 2px 6px rgba(0,0,0,.25)", transition: "left .4s cubic-bezier(.34,1.5,.5,1)" }} />
            </span>
            <span style={{ fontWeight: eng ? 700 : 400, color: eng ? "var(--ink)" : "var(--ink2)" }}>Engineering</span>
          </button>
        </div>
      </section>
      {live && <TransportStrip t={transport} events={n} done={done} />}

      {/* ---------- what the system did (panels assembled from the trace) ---------- */}
      {(events.length > 0) && (
        <section style={{ marginTop: 18, display: "grid", gap: 12 }}>
          <GradePanel events={events} />
          <LifecyclePanel events={events} />
          <BlindWindowPanel events={events} runId={runId} settled={live ? done !== undefined : true} />
        </section>
      )}

      {/* ---------- stage + detail ---------- */}
      <section className="journey" style={{ marginTop: 18 }}>
        <div className="rise d2" style={{ minWidth: 0, background: "var(--card)", border: "1px solid var(--line)", borderRadius: 20, overflow: "hidden", display: "flex", flexDirection: "column" }}>
          <div className="wm mono" style={{ display: "flex", alignItems: "center", gap: 10, padding: "9px 16px", borderBottom: "1px solid rgba(255,177,16,.4)", fontSize: 11, fontWeight: 600, color: "var(--facI)", letterSpacing: ".04em", flexWrap: "wrap" }}>
            <span>{live ? "LIVE RUN ON THE EMULATED BMC · NOT REAL HARDWARE" : "REPLAY OF A SAVED RUN · EMULATED, NOT REAL HARDWARE"}</span>
            <span style={{ flex: 1 }} />
            <span style={{ overflowWrap: "anywhere" }}>{runId}</span>
          </div>
          <div style={{ display: "flex", alignItems: "center", gap: 14, padding: "14px 18px 0", flexWrap: "wrap" }}>
            <span style={{ fontSize: 15, fontWeight: 600 }}>Where the messages went</span>
            <span style={{ flex: 1 }} />
            <span className="tiny muted" style={{ display: "flex", gap: 12, flexWrap: "wrap" }}>
              <span className="row" style={{ gap: 5 }}><span style={{ width: 10, height: 10, borderRadius: 3, boxShadow: "0 0 0 3px var(--facT)", background: "var(--card)" }} />active</span>
              <span className="row" style={{ gap: 5 }}><span style={{ width: 10, height: 10, borderRadius: 3, background: "var(--blue)" }} />current message</span>
              <span className="row" style={{ gap: 5 }}><span style={{ width: 10, height: 10, borderRadius: 3, background: "var(--bad)" }} />failed</span>
            </span>
          </div>
          {inspect ? (
            <div className="flow" data-testid="flow" style={{ border: 0, borderRadius: 0, background: "transparent" }}>
              {n === 0 ? <div style={{ padding: 20 }}><Skeleton h={420} r={16} /></div>
                : <ReactFlow key={rfNodes.length} nodes={rfNodes} edges={rfEdges} fitView nodesDraggable={false} proOptions={{ hideAttribution: true }}><Background gap={22} size={1} color="var(--line2)" /><Controls showInteractive={false} /></ReactFlow>}
            </div>
          ) : (
            <div data-testid="flow" style={{ padding: "18px 22px", minHeight: 200, display: "flex", alignItems: "center", gap: 14, flexWrap: "wrap", justifyContent: "center" }}>
              {cur ? <>
                <span className="pop" key={"f" + cur.seq} style={{ padding: "10px 14px", borderRadius: 14, border: `2px solid ${colour(nodes[cur.from]?.plane ?? cur.plane)}`, background: "var(--card2)", fontWeight: 600 }}>{nodes[cur.from]?.label ?? cur.from}</span>
                <svg viewBox="0 0 60 16" width="60" height="16" aria-hidden="true"><path d="M2 8h50M46 3l6 5-6 5" stroke={cur.status === "fail" ? "var(--bad)" : "var(--blue)"} strokeWidth="2.4" fill="none" strokeLinecap="round" strokeLinejoin="round" /></svg>
                <span className="pop d1" key={"t" + cur.seq} style={{ padding: "10px 14px", borderRadius: 14, border: `2px solid ${colour(nodes[cur.to]?.plane ?? cur.plane)}`, background: "var(--card2)", fontWeight: 600 }}>{nodes[cur.to]?.label ?? cur.to}</span>
              </> : <Skeleton h={60} w={320} />}
            </div>
          )}
          <div style={{ padding: "6px 22px 20px", marginTop: "auto", borderTop: "1px solid var(--line)" }}>
            {cur ? (
              <div className="fade" key={cur.seq} style={{ display: "flex", gap: 14, alignItems: "start", paddingTop: 14 }}>
                <span style={{ flex: "none", width: 38, height: 38, borderRadius: 12, display: "inline-flex", alignItems: "center", justifyContent: "center", fontWeight: 700, fontFamily: "var(--mono)", fontSize: 13, background: tone(pt).t, color: tone(pt).i }}>{idx + 1}</span>
                <div style={{ minWidth: 0, flex: 1 }}>
                  <div style={{ fontSize: inspect ? 16 : 22, fontWeight: 700, letterSpacing: "-.3px", lineHeight: 1.3 }}>{cur.title_plain}</div>
                  <div className="muted" style={{ fontSize: inspect ? 14 : 16.5, lineHeight: 1.55, marginTop: 4 }}>{cur.plain ?? cur.result}</div>
                  {cur.analogy && !inspect && <div className="analogy" style={{ fontSize: 17, marginTop: 8, lineHeight: 1.45 }}>“{cur.analogy}”</div>}
                </div>
              </div>
            ) : <div style={{ paddingTop: 14 }}><Skeleton h={18} w="60%" /><Skeleton h={14} w="85%" style={{ marginTop: 8 }} /></div>}
          </div>
        </div>

        <aside className="card detail rise d3" data-testid="detail" style={{ display: "flex", flexDirection: "column", gap: 18, minWidth: 0 }}>
          {!cur ? (
            <div style={{ display: "grid", gap: 10 }}><p className="muted" style={{ margin: 0 }}>Waiting for the first event…</p><Skeleton h={22} w="70%" /><Skeleton h={14} /><Skeleton h={14} w="80%" /><Skeleton h={80} r={14} /></div>
          ) : (<>
            <div style={{ display: "flex", alignItems: "center", gap: 8, flexWrap: "wrap" }}>
              <span className="mono" style={{ fontSize: 12, fontWeight: 600, color: "var(--ink2)" }}>HOP {idx + 1} OF {n}</span>
              <Chip>{cur.kind}</Chip>
              <span className="chip" style={{ background: tone(curStatusTone).t, color: tone(curStatusTone).i }}>{cur.status}</span>
              <span style={{ flex: 1 }} />
              <span style={{ textAlign: "right" }}>
                <span className="mono" style={{ display: "block", fontSize: 20, fontWeight: 600, letterSpacing: "-.5px" }}>{fmtMs(cur.t_ms - t0)}</span>
                <span className="tiny muted">{idx > 0 ? `+${fmtMs(Math.max(0, cur.t_ms - events[idx - 1].t_ms))} after the previous hop` : "first hop"}</span>
              </span>
            </div>

            <div>
              <Label k="a">What’s happening</Label>
              <div className="fade" key={"a" + cur.seq} style={{ fontSize: 19, fontWeight: 700, letterSpacing: "-.4px", lineHeight: 1.25 }}>{cur.title_plain}</div>
              <p className="muted" style={{ fontSize: 14.5, lineHeight: 1.55, margin: "6px 0 0" }}>{cur.plain ?? cur.result}</p>
              {cur.analogy && (
                <div style={{ display: "flex", gap: 10, alignItems: "start", marginTop: 10, padding: "12px 14px", borderRadius: 14, background: "var(--facT)" }}>
                  <svg viewBox="0 0 24 24" width="20" height="20" aria-hidden="true" style={{ flex: "none", marginTop: 1 }}><path d="M12 2.5a7 7 0 0 0-4 12.7V18h8v-2.8a7 7 0 0 0-4-12.7z" fill="#ffb110" /><rect x="8.5" y="18.5" width="7" height="3" rx="1.5" fill="#b87a00" /></svg>
                  <span className="analogy" style={{ fontSize: 15, lineHeight: 1.45, color: "var(--facI)" }}>“{cur.analogy}”</span>
                </div>
              )}
              <div className="mono" style={{ marginTop: 10, fontSize: 11.5, color: "var(--ink2)", overflowWrap: "anywhere" }}>{cur.from} → {cur.to} · {cur.kind} · {cur.status}</div>
            </div>

            {eng && (
              <div className="fade">
                <Label k="b">Engineering detail</Label>
                <div style={{ display: "grid", gridTemplateColumns: "96px minmax(0, 1fr)", gap: "6px 12px", fontSize: 13.5, lineHeight: 1.4 }}>
                  <span className="muted">Component</span><span style={{ fontWeight: 500, overflowWrap: "anywhere" }}>{cur.component ?? nodes[cur.to]?.label ?? cur.to}</span>
                  <span className="muted">Block</span><span className="mono" style={{ fontSize: 12, overflowWrap: "anywhere" }}>{cur.block_id}</span>
                  <span className="muted">Detail</span><span className="mono" style={{ fontSize: 12, background: "var(--muteT)", padding: "3px 7px", borderRadius: 6, justifySelf: "start", overflowWrap: "anywhere" }}>{cur.detail_eng ?? "—"}</span>
                  <span className="muted">Result</span><span className="mono" style={{ fontSize: 12, overflowWrap: "anywhere" }}>{cur.result}</span>
                </div>
              </div>
            )}

            {inspect && (cur.bytes_hex && cur.fields ? <BytesView hex={cur.bytes_hex} fields={cur.fields} /> : (
              <div>
                <Label k="c">Byte inspector</Label>
                <div className="small muted" style={{ padding: "12px 14px", borderRadius: 14, border: "1px dashed var(--line2)" }}>No wire bytes at this hop. It happens inside the BMC, so the decoded record is shown instead.</div>
              </div>
            ))}

            <div>
              <Label k="d">Intermediate result</Label>
              <div className="fade" key={"d" + cur.seq} style={{ display: "flex", gap: 10, alignItems: "start", padding: "12px 14px", borderRadius: 14, background: tone(curStatusTone).t, color: tone(curStatusTone).i, fontSize: 14, fontWeight: 600, overflowWrap: "anywhere" }}>
                <span className="dot" style={{ marginTop: 5, background: tone(curStatusTone).c }} />{cur.result}
              </div>
              {cur.sample && <div className="err small" style={{ marginTop: 6, fontWeight: 700 }}>SAMPLE DATA</div>}
              <div className="mono" style={{ display: "flex", gap: 6, marginTop: 8, fontSize: 11, color: "var(--ink2)", flexWrap: "wrap" }}>
                <span style={{ padding: "3px 8px", borderRadius: 6, background: "var(--muteT)", overflowWrap: "anywhere" }}>source {cur.source.probe} @ {cur.source.ref}</span>
              </div>
              <button className="btn sm" style={{ marginTop: 10 }} onClick={() => openDrawer(cur)} data-testid="open-source" disabled={rawBusy}>
                {rawBusy ? <span className="spinner" style={{ width: 14, height: 14 }} /> : null}Show raw record
              </button>
              {raw !== null && <pre data-testid="source-drawer" className="fade" style={{ marginTop: 10 }}>{JSON.stringify(raw, null, 2)}</pre>}
            </div>
          </>)}
        </aside>
      </section>

      {/* ---------- player bar ---------- */}
      <section className="glass" style={{ position: "sticky", bottom: 12, zIndex: 40, marginTop: 16, borderRadius: 24, padding: "12px 16px", display: "flex", flexWrap: "wrap", gap: "12px 18px", alignItems: "center" }}>
        <div style={{ display: "flex", alignItems: "center", gap: 6 }}>
          <button className="gbtn" type="button" style={roundBtn} onClick={() => go(0)} aria-label="Back to hop 1" disabled={!n}><svg viewBox="0 0 24 24" width="16" height="16" aria-hidden="true"><path d="M6 5v14M19 5l-10 7 10 7z" fill="currentColor" stroke="currentColor" strokeWidth="1.5" strokeLinejoin="round" /></svg></button>
          <button className="gbtn" type="button" style={roundBtn} onClick={() => go(idx - 1)} aria-label="Previous hop" disabled={idx <= 0}><svg viewBox="0 0 24 24" width="16" height="16" aria-hidden="true"><path d="M15 5l-7 7 7 7" stroke="currentColor" strokeWidth="2.4" fill="none" strokeLinecap="round" strokeLinejoin="round" /></svg></button>
          <button className="gbtn" type="button" onClick={() => { if (!playing && idx >= n - 1) setSel(0); setPlaying(!playing); }} aria-label={playing ? "Pause" : "Play the hops"} disabled={n < 2}
            style={{ ...roundBtn, width: 52, height: 52, minHeight: 52, border: 0, background: "#0075de", color: "#fff", boxShadow: "0 8px 20px rgba(0,117,222,.35)" }}>
            {playing ? <svg viewBox="0 0 24 24" width="20" height="20" aria-hidden="true"><rect x="6" y="5" width="4" height="14" rx="1.5" fill="#fff" /><rect x="14" y="5" width="4" height="14" rx="1.5" fill="#fff" /></svg>
              : <svg viewBox="0 0 24 24" width="22" height="22" aria-hidden="true"><path d="M8 5v14l11-7z" fill="#fff" /></svg>}
          </button>
          <button className="gbtn" type="button" style={roundBtn} onClick={() => go(idx + 1)} aria-label="Next hop" disabled={idx >= n - 1}><svg viewBox="0 0 24 24" width="16" height="16" aria-hidden="true"><path d="M9 5l7 7-7 7" stroke="currentColor" strokeWidth="2.4" fill="none" strokeLinecap="round" strokeLinejoin="round" /></svg></button>
        </div>
        <div className="seg" role="group" aria-label="Playback speed">
          {SPEEDS.map((s) => <button key={s} type="button" aria-pressed={speed === s} onClick={() => setSpeed(s)}>{s}×</button>)}
        </div>
        <div style={{ flex: "1 1 320px", minWidth: 0, position: "relative", height: 44 }}>
          <div style={{ position: "absolute", left: 10, right: 10, top: 14, height: 6, borderRadius: 6, background: "var(--line2)" }} />
          <div style={{ position: "absolute", left: 10, top: 14, height: 6, borderRadius: 6, background: tone(pt).c, width: `calc((100% - 20px) * ${n > 1 ? idx / (n - 1) : 0})`, transition: "width .5s cubic-bezier(.65,0,.35,1)" }} />
          {n > 1 && n <= 160 && events.map((e, i) => (
            <button key={e.seq} type="button" onClick={() => go(i)} aria-label={`Hop ${i + 1}: ${e.title_plain}`} title={`Hop ${i + 1}: ${e.title_plain}`}
              style={{ position: "absolute", top: 11, left: `calc(10px + (100% - 20px) * ${end ? (e.t_ms - t0) / end : i / (n - 1)} - 6px)`, width: 12, height: 12, minHeight: 12, padding: 0, borderRadius: 9999, border: "2px solid var(--card)",
                       background: e.status === "fail" ? "var(--bad)" : i <= idx ? tone(planeTone(e.plane)).c : "var(--line2)", boxShadow: i === idx ? "0 0 0 3px var(--blueT)" : "none" }} />
          ))}
          <div className="mono" style={{ position: "absolute", left: 0, right: 0, bottom: 0, display: "flex", justifyContent: "space-between", fontSize: 10.5, color: "var(--ink2)", padding: "0 2px" }}>
            <span>+0 ms</span><span>{fmtMs(end)}</span>
          </div>
        </div>
        {waiting && (
          <button className="btn primary" onClick={() => { setNextBusy(true); api.next(runId).catch(() => setNextBusy(false)); }} data-testid="next-step" disabled={nextBusy}>
            {nextBusy && <span className="spinner" style={{ width: 14, height: 14, borderTopColor: "#fff" }} />}Next step ({waiting.step}: {waiting.label})
          </button>
        )}
        <span className="tiny muted" style={{ whiteSpace: "nowrap" }}>Space · ← →</span>
      </section>

      {/* ---------- time + log ---------- */}
      <section style={{ marginTop: 16, display: "flex", flexWrap: "wrap", gap: 16, alignItems: "start" }}>
        <div className="card rise" style={{ flex: "1 1 520px", minWidth: 0 }}>
          <div className="row" style={{ marginBottom: 4 }}><span style={{ fontSize: 15, fontWeight: 600 }}>Where the time went</span><span style={{ flex: 1 }} /><span className="mono muted">total {fmtMs(end)}</span></div>
          <div className="small muted" style={{ marginBottom: 14 }}>Each block is the time between two hops. Wider means slower.</div>
          {n < 2 ? <Skeleton h={44} r={10} /> : (
            <div style={{ display: "flex", height: 44, gap: 1, borderRadius: 10, overflow: "hidden" }}>
              {durs.map((d) => (
                <span key={d.i} className="growy" title={`${fmtMs(d.d)} · ${events[d.i].title_plain} → ${events[d.i + 1].title_plain}`} onClick={() => go(d.i + 1)}
                  style={{ flex: `${Math.max(d.d, end / 400)} 1 0`, minWidth: 1, background: tone(planeTone(d.plane)).c, opacity: d.i + 1 === idx ? 1 : 0.55, cursor: "pointer", transition: "opacity .2s ease" }} />
              ))}
            </div>
          )}
          <div style={{ display: "grid", gridTemplateColumns: "repeat(auto-fill, minmax(min(220px, 100%), 1fr))", gap: 8, marginTop: 14 }}>
            {top.map((d) => (
              <button key={d.i} type="button" onClick={() => go(d.i + 1)} style={{ display: "flex", gap: 10, alignItems: "center", textAlign: "left", padding: "10px 12px", borderRadius: 12, background: "var(--card2)", border: "1px solid var(--line)" }}>
                <span className="mono" style={{ fontSize: 14, fontWeight: 600, minWidth: 64 }}>{fmtMs(d.d)}</span>
                <span className="small muted" style={{ lineHeight: 1.3 }}>before: {events[d.i + 1].title_plain}</span>
              </button>
            ))}
          </div>
        </div>

        <div className="card rise d1" style={{ flex: "1 1 420px", minWidth: 0, display: inspect ? undefined : "none" }}>
          <div className="row" style={{ marginBottom: 12, gap: 10 }}>
            <span style={{ fontSize: 15, fontWeight: 600 }}>Event log</span>
            <span className="chip" style={{ overflowWrap: "anywhere", whiteSpace: "normal" }}>{runId}</span>
            <span style={{ flex: 1 }} />
            <span className="tiny muted">{n} events · oldest first</span>
          </div>
          <div className="hops" data-testid="hops" ref={logRef}>
            {n === 0 && done === undefined && <div style={{ display: "grid", gap: 8 }}>{[0, 1, 2, 3, 4].map((i) => <Skeleton key={i} h={26} w={`${90 - i * 8}%`} />)}</div>}
            {events.map((e, i) => (
              <div key={e.seq} className={`hop ${i === idx ? "sel" : ""}`} onClick={() => go(i)} data-testid="hop" style={{ contentVisibility: "auto", containIntrinsicSize: "auto 36px" } as CSSProperties}>
                <span className="t" title={e.source_time_us ? `BMC clock ${new Date(e.source_time_us / 1000).toISOString().slice(11, 23)} (probes batch differently, so this can differ from arrival order)` : "orchestrator clock"}>{e.t_ms} ms{e.source_time_us ? <span data-testid="bmc-time" style={{ color: "var(--ink3)" }}> · BMC {new Date(e.source_time_us / 1000).toISOString().slice(14, 23)}</span> : null}</span>
                <span className="dot" style={{ width: 9, height: 9, background: e.status === "fail" ? "var(--bad)" : colour(e.plane) }} />
                <span style={{ fontSize: 13, overflowWrap: "anywhere" }}>{e.title_plain} <span style={{ color: "var(--ink3)" }}>· {e.source.probe}</span></span>
              </div>
            ))}
          </div>
        </div>
      </section>

      {done && n === 0 && <div style={{ marginTop: 16 }}><ErrorBox error={done} /></div>}
      {events.some((e) => e.sample) && <div className="sample-mark" data-testid="sample-watermark">SAMPLE</div>}
    </div>
  );
}
