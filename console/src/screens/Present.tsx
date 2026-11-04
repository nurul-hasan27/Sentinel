/** Present.tsx — presenter mode: a keyboard-driven slide deck with real numbers, or a saved run stepped through one hop at a time.
 *  Plain English: `#/present` tells the whole story in 14 slides for a room; `#/present/<run>` walks one saved run step by step.
 *  Links: design canvas board "Presenter", src/content/overview.ts, docs/adr/0054-console-from-canvas.md */
import { useCallback, useEffect, useMemo, useRef, useState, type CSSProperties, type ReactNode } from "react";
import { api } from "../api";
import { load, useData } from "../ui/useData";
import { ErrorBox, PageSkeleton, Skeleton, tone, type Tone } from "../ui/kit";
import { DECK_FIGURES, PLANES, storyStatus } from "../content/overview";
import type { PowerDoc, ThermalDoc, TraceEvent } from "../types";

const css = `
.pr{min-height:calc(100vh - 120px);display:flex;flex-direction:column;outline:none}
.pr-bar{display:flex;align-items:center;gap:12px;padding:10px 20px;flex-wrap:wrap}
.pr-g{display:flex;align-items:center;gap:10px;color:var(--ink);border-radius:9999px;min-height:40px;padding:6px 14px;font-size:14px;border:1px solid var(--glassB)}
.pr-icon{width:40px;height:40px;min-height:40px;border-radius:9999px;display:flex;align-items:center;justify-content:center;padding:0;color:var(--ink)}
.pr-stage{flex:1;display:flex;align-items:center;justify-content:center;padding:8px 32px 24px}
.pr-in{width:100%;max-width:1240px;display:flex;flex-wrap:wrap;gap:48px;align-items:center}
.pr-h{font-size:clamp(36px,5.2vw,66px);line-height:1.04;letter-spacing:-2.4px;font-weight:700;margin:18px 0 20px;text-wrap:balance}
.pr-body{font-size:clamp(17px,1.9vw,24px);line-height:1.5;color:var(--ink2);margin:0;max-width:620px}
.pr-quote{font-family:var(--serif);font-style:italic;font-size:clamp(17px,1.9vw,24px);line-height:1.45;color:var(--ink);margin:22px 0 0;max-width:600px;padding-left:20px;box-shadow:inset 3px 0 0 var(--fac)}
.slidein{animation:rise .6s cubic-bezier(.2,.8,.2,1) both}.s2{animation-delay:.08s}.s3{animation-delay:.16s}.s4{animation-delay:.24s}.s5{animation-delay:.32s}
.bob2{animation:bob 5.5s ease-in-out -2s infinite}
@keyframes orbr{to{rotate:360deg}}
.orbit{animation:orbr 60s linear infinite}.counter{animation:orbr 60s linear infinite reverse}
@keyframes travel7{0%,10%{left:4%}14%,24%{left:19.33%}28%,38%{left:34.67%}42%,52%{left:50%}56%,66%{left:65.33%}70%,80%{left:80.67%}84%,100%{left:96%}}
.travel7{animation:travel7 9s cubic-bezier(.65,0,.35,1) infinite}
@keyframes prog{from{width:0}to{width:100%}}
.prog{animation:prog 10s linear both}
.pr-foot{padding:0 24px 22px}
.pr-ctl{max-width:1240px;margin:0 auto;border-radius:9999px;padding:10px 12px;display:flex;align-items:center;gap:14px}
.pr-dot{flex:1;height:8px;min-width:6px;border-radius:9999px;border:0;padding:0;min-height:8px;overflow:hidden;background:var(--line2);transition:background .3s ease;cursor:pointer}
.pr-dot.past{background:var(--blue)}
.pr-num{font-size:clamp(28px,3.4vw,46px);font-weight:700;letter-spacing:-1.5px;line-height:1.1}
@media (max-width:720px){.pr-stage{padding:8px 16px 16px}.pr-in{gap:24px}.pr-keys{display:none}.pr-visual{min-height:0!important}}
`;

const Shield = ({ s = 70 }: { s?: number }) => <svg viewBox="0 0 48 48" width={s} height={s} aria-hidden="true"><path d="M24 4l16 6v12c0 10-7 17-16 22C15 39 8 32 8 22V10z" fill="#02093a" /><path d="M24 4l16 6v12c0 10-7 17-16 22z" fill="#1b2560" /><circle cx="24" cy="22" r="7" fill="#ffb110" /><circle cx="24" cy="22" r="3" fill="#02093a" /><circle cx="26" cy="20" r="1.2" fill="#fff" /></svg>;
const Card = ({ children, style, cls = "" }: { children: ReactNode; style?: CSSProperties; cls?: string }) => <div className={`slidein ${cls}`} style={{ padding: 22, borderRadius: 24, background: "var(--card)", border: "1px solid var(--line)", ...style }}>{children}</div>;
const Label = ({ children, c }: { children: ReactNode; c: string }) => <div className="mono" style={{ fontSize: 12, fontWeight: 700, letterSpacing: ".06em", color: c }}>{children}</div>;

interface Slide { t: Tone | "navy"; kicker: string; title: string; plain: string; eng: string; quote?: string; visual: ReactNode }

/** First integer in a soak summary field such as "120 (90 good …)". */
const firstInt = (v: unknown) => { const m = /\d+/.exec(String(v ?? "")); return m ? Number(m[0]) : null; };

export default function Present({ runId }: { runId?: string }) {
  return runId ? <RunSteps runId={runId} /> : <Deck />;
}

/* ------------------------------------------------------------------ the deck */
function Deck() {
  const blocks = useData("blocks", api.blocks);
  const stories = useData("stories", api.stories);
  const runs = useData("runs", api.runs);
  const soak = useData("soak", api.soak);
  const runOf = (story: string) => runs.data?.find((r) => r.story === story)?.run_id ?? null;
  const e37 = runOf("e37-bmc-restart-classic"), e38 = runOf("e38-bmc-restart-prepared"), e26 = runOf("e26-surge-capping");
  const t37 = useData<ThermalDoc>(e37 ? `thermal:${e37}` : null, () => api.thermal(e37!));
  const t38 = useData<ThermalDoc>(e38 ? `thermal:${e38}` : null, () => api.thermal(e38!));
  const p26 = useData<PowerDoc>(e26 ? `power:${e26}` : null, () => api.power(e26!));
  const flagship = runOf("e04-amd-cper-redfish") ?? runs.data?.[0]?.run_id ?? null;

  const [i, setI] = useState(0);
  const [eng, setEng] = useState(false);
  const [auto, setAuto] = useState(true);
  const root = useRef<HTMLDivElement>(null);

  const counts = useMemo(() => {
    if (!blocks.data || !stories.data) return null;
    const bm = new Map(blocks.data.map((b) => [b.id, b]));
    return { blocks: blocks.data.length, built: blocks.data.filter((b) => b.status === "built").length, proto: blocks.data.filter((b) => b.status !== "built").length,
      stories: stories.data.length, builtStories: stories.data.filter((s) => storyStatus(s, bm) === "built").length,
      replayable: new Set((runs.data ?? []).map((r) => r.story)).size };
  }, [blocks.data, stories.data, runs.data]);
  const sk = soak.data?.soak as Record<string, unknown> | null | undefined;
  const findings = (sk?.growth_findings ?? {}) as Record<string, unknown>;
  const coord = String(findings["sentinel-coordinator_start_size_kb_first_boot_to_last_boot"] ?? "");
  const coordM = /([\d,]+)\s*->\s*([\d,]+)/.exec(coord);

  const slides: Slide[] = [
    { t: "blue", kicker: "Sentinel Platform", title: "When a GPU fails at 2 a.m., who hears it?", plain: "One open-source server-management system with six jobs and one decision-maker, shown through saved test runs on an emulated BMC.",
      eng: `An OpenBMC image (evb-ast2600, in QEMU) with six capability planes, one Safety Coordinator and one evidence ledger.${counts ? ` ${counts.blocks} blocks, ${counts.stories} stories.` : ""}`,
      visual: <div style={{ position: "relative", width: 440, height: 440, maxWidth: "100%" }}>
        <div className="bob" style={{ position: "absolute", left: "4%", top: "6%", width: 130, height: 130, borderRadius: 9999, background: "var(--fac)" }} />
        <div className="bob2" style={{ position: "absolute", right: "2%", top: "14%", width: 100, height: 100, borderRadius: 30, background: "var(--sig)", rotate: "12deg" }} />
        <div className="bob2" style={{ position: "absolute", left: 0, bottom: "8%", width: 170, height: 70, borderRadius: 9999, background: "var(--tru)" }} />
        <div className="bob" style={{ position: "absolute", right: "8%", bottom: "4%", width: 80, height: 80, borderRadius: 9999, background: "var(--shi)" }} />
        <div className="bob" style={{ position: "absolute", left: "44%", top: 0, width: 44, height: 44, borderRadius: 14, background: "var(--lif)" }} />
        <div className="glass slidein s3" style={{ position: "absolute", left: "18%", top: "20%", width: "64%", height: "60%", borderRadius: 48, display: "flex", flexDirection: "column", alignItems: "center", justifyContent: "center", gap: 14 }}><span className="bob"><Shield s={150} /></span><span style={{ fontSize: 26, fontWeight: 700, letterSpacing: "-.6px" }}>Sentinel</span></div>
      </div> },
    { t: "sca", kicker: "The night guard", title: "Every server has a small guard inside it.", plain: "It watches temperature, power and errors, and it can still be reached when the main computer has crashed.",
      eng: "The BMC (baseboard management controller) runs out of band on its own chip. OpenBMC is the open-source firmware for it and the base of this project.", quote: "Like a building’s night guard, awake while everyone else sleeps.",
      visual: <div className="slidein s3 row" style={{ alignItems: "end", gap: 28, flexWrap: "nowrap" }}>
        <svg viewBox="0 0 48 48" width="230" height="230" aria-hidden="true"><ellipse cx="24" cy="44.5" rx="15" ry="2.5" fill="#000" opacity=".08" /><rect x="11" y="3" width="26" height="40" rx="6" fill="#6e4532" /><rect x="14.5" y="7.5" width="19" height="7" rx="2.5" fill="#c49279" /><rect x="14.5" y="17.5" width="19" height="7" rx="2.5" fill="#c49279" /><rect x="14.5" y="27.5" width="19" height="7" rx="2.5" fill="#c49279" /><circle cx="30" cy="11" r="1.5" fill="#2fcf86" /><circle cx="30" cy="21" r="1.5" fill="#2fcf86" /><circle cx="30" cy="31" r="1.5" fill="#ffb110" /></svg>
        <div className="bob stack" style={{ alignItems: "center", gap: 10, marginBottom: 30 }}><Shield s={110} /><span className="mono muted" style={{ fontSize: 13 }}>the BMC</span></div>
      </div> },
    { t: "shi", kicker: "Why now", title: "AI servers need the guard to learn new skills.", plain: "They are expensive, they fail often, and they now run on liquid cooling. Today those skills are scattered, half-built or missing.",
      eng: "Accelerator error reporting, device attestation, leak response and staged firmware updates exist only partly upstream in OpenBMC; this project brings them together and measures them.",
      visual: <div style={{ display: "grid", gridTemplateColumns: "repeat(2, minmax(0, 1fr))", gap: 16, width: "100%", maxWidth: 520 }}>
        {([["sig", "GPUs fail often", "and the OS may be dead when they do", "s2"], ["tru", "Parts can be fake", "or quietly tampered with", "s3"], ["lif", "Updates cause blackouts", "and a bad one can brick a GPU", "s4"], ["fac", "Liquid cooling leaks", "right next to the electronics", "s5"]] as const).map(([t, a, b, s]) => (
          <div key={a} className={`slidein ${s}`} style={{ padding: 24, borderRadius: 26, background: tone(t).t }}><div style={{ fontSize: 20, fontWeight: 700 }}>{a}</div><div className="muted" style={{ fontSize: 15, marginTop: 4 }}>{b}</div></div>))}
      </div> },
    { t: "tru", kicker: "The design", title: "Six jobs. One brain.", plain: "Each plane does one job. The Safety Coordinator decides what happens when several things go wrong at once.",
      eng: "Every plane reports into the BMC event log; every risky action first asks the Safety Coordinator (its Decide method on D-Bus), so conflicts are settled in one place.", quote: "Like an airport control tower with six teams of specialists.",
      visual: <div className="slidein s2" style={{ position: "relative", width: 440, height: 440, maxWidth: "100%" }}>
        <div className="orbit" style={{ position: "absolute", inset: 0 }}>
          {PLANES.map((p, k) => { const a = (k / 6) * 2 * Math.PI - Math.PI / 2; return (
            <span key={p.id} className="counter" style={{ position: "absolute", left: `${50 + 40 * Math.cos(a)}%`, top: `${50 + 40 * Math.sin(a)}%`, translate: "-50% -50%", padding: "12px 18px", borderRadius: 9999, background: tone(p.t).c, color: p.on, fontSize: 17, fontWeight: 700, whiteSpace: "nowrap" }}>{p.name}</span>); })}
        </div>
        <div className="glass" style={{ position: "absolute", left: "50%", top: "50%", translate: "-50% -50%", width: 190, height: 190, borderRadius: 9999, display: "flex", flexDirection: "column", alignItems: "center", justifyContent: "center", gap: 6, textAlign: "center" }}><Shield /><span style={{ fontSize: 16, fontWeight: 700, lineHeight: 1.2 }}>Safety<br />Coordinator</span></div>
      </div> },
    { t: "sig", kicker: "Story A · Signal", title: "Watch one error travel.", plain: "A failing accelerator’s report goes from the chip to the BMC, gets decoded into plain words, becomes a standard alert, and is sealed on the record.",
      eng: "A CPER record inside a PLDM PlatformEventMessage (event class 0x07), cut into MCTP packets → BMC → Redfish LogEntry and event → Safety Coordinator → evidence ledger.",
      visual: <div className="glass slidein s2" style={{ width: "100%", maxWidth: 580, borderRadius: 32, padding: "34px 28px" }}>
        <div style={{ position: "relative", height: 92 }}>
          <div style={{ position: "absolute", left: "4%", right: "4%", top: 42, height: 4, borderRadius: 4, background: "var(--line2)" }} />
          {["GPU", "MCTP", "PLDM", "Decode", "Redfish", "Decide", "Ledger"].map((n, k) => <span key={n} className="mono" style={{ position: "absolute", top: 14, left: `${4 + k * (92 / 6)}%`, translate: "-50% 0", width: 60, height: 60, borderRadius: 18, background: "var(--card)", border: "1px solid var(--line)", display: "flex", alignItems: "center", justifyContent: "center", fontSize: 10.5, fontWeight: 700, color: "var(--sigI)", boxShadow: "0 4px 12px rgba(0,0,0,.06)" }}>{n.slice(0, 6)}</span>)}
          <div className="travel7" style={{ position: "absolute", top: 33, width: 22, height: 22, marginLeft: -11, borderRadius: 9999, background: "var(--blue)", boxShadow: "0 0 0 6px rgba(0,117,222,.2), 0 4px 12px rgba(0,117,222,.45)" }} />
        </div>
        <a className="btn primary gbtn" href={flagship ? `#/run/replay/${flagship}` : "#/journey"} style={{ width: "100%", marginTop: 26, fontSize: 17 }}><svg viewBox="0 0 24 24" width="16" height="16" aria-hidden="true"><path d="M7 4.5v15l12-7.5z" fill="#fff" /></svg>Open the full journey</a>
      </div> },
    { t: "sig", kicker: "Break it · cut the cable", title: "Cut the cable. Nothing is lost.", plain: `Cut a cable between reports and the second cable takes over. In 10 cuts on the emulator, ${DECK_FIGURES.e03.lost} reports were lost and none doubled.`,
      eng: `Lane manager: ack timeout 1.0 s × 2 tries, then reroute. E03 on the final P02 image: switch median ${DECK_FIGURES.e03.median}, 0 missing, 0 duplicates. Emulated timing.`,
      visual: <div className="stack" style={{ gap: 18, width: "100%", maxWidth: 520 }}>
        <Card cls="s2 shake" style={{ background: "var(--badT)", border: "2px solid var(--bad)" }}><div style={{ fontSize: 22, fontWeight: 700, color: "var(--badI)" }}>Cable A: cut</div><div className="muted" style={{ fontSize: 15 }}>missed acknowledgements, marked down</div></Card>
        <Card cls="s3" style={{ background: "var(--okT)", border: "2px solid var(--ok)" }}><div style={{ fontSize: 22, fontWeight: 700, color: "var(--okI)" }}>Cable B: takes over</div><div className="muted" style={{ fontSize: 15 }}>same report, resent, stored once</div></Card>
        <div className="slidein s4" style={{ display: "grid", gridTemplateColumns: "repeat(2, minmax(0, 1fr))", gap: 14 }}>
          <Card><div className="pr-num">{DECK_FIGURES.e03.median}</div><div className="muted" style={{ fontSize: 15 }}>median cut to switch, 10 cuts</div></Card>
          <Card><div className="pr-num">{DECK_FIGURES.e03.lost}</div><div className="muted" style={{ fontSize: 15 }}>reports lost, 0 doubled</div></Card>
        </div>
        <span className="chip emu" style={{ alignSelf: "start" }}>E03 · SAVED RUN · EMULATED TIMING</span>
      </div> },
    { t: "tru", kicker: "Story B · Trust", title: "A forged part gets caught.", plain: "A copied ID card proves nothing. The part is asked to sign a fresh random number, and a fake cannot. Without the fixes, the BMC never even asks.",
      eng: "SPDM over MCTP: GET_VERSION … GET_CERTIFICATE, CHALLENGE / CHALLENGE_AUTH; BMC verdict REJECTED; Coordinator rule device.use → DENY (quarantined). Unfixed build: no trust anchors, device.use → ALLOW because nothing checks.",
      visual: <div className="stack" style={{ gap: 16, width: "100%", maxWidth: 520 }}>
        <Card cls="s2"><div style={{ fontSize: 21, fontWeight: 700 }}>Certificate: looks fine</div><div className="muted" style={{ fontSize: 15 }}>it was copied from a real part</div></Card>
        <Card cls="s3" style={{ background: "var(--badT)", border: "2px solid var(--bad)" }}><div style={{ fontSize: 21, fontWeight: 700, color: "var(--badI)" }}>“Sign this number”: fails</div><div className="muted" style={{ fontSize: 15 }}>no private key · BMC verdict: REJECTED</div></Card>
        <Card cls="s4" style={{ background: "#02093a", color: "#fff", border: 0 }}><div style={{ fontSize: 21, fontWeight: 700 }}>Quarantined · device.use DENY</div><div style={{ fontSize: 15, color: "rgba(255,255,255,.8)" }}>no update, no use, evidence kept</div></Card>
        <a className="btn gbtn slidein s5" href="#/compare" style={{ alignSelf: "start", background: "var(--truT)", color: "var(--truI)", borderColor: "transparent" }}>See the bug and the fix side by side</a>
      </div> },
    { t: "lif", kicker: "Lifecycle · the blind window", title: "The BMC restarts. Who watches the rack?", plain: "For a couple of minutes nobody watches the fans or the leak sensors. Prepared first, the model rack stayed cool and the host kept working.",
      eng: `E37 classic vs E38 prepared (safe fans, a watchdog on the host, catch-up afterwards). Peak of the model rack: ${t37.data ? t37.data.max_temp_c.toFixed(1) : "…"} °C vs ${t38.data ? t38.data.max_temp_c.toFixed(1) : "…"} °C. Bench-emulated restart of the same image; real fan behaviour unverified.`,
      visual: <BlindVisual a={t37.data} b={t38.data} loading={t37.loading || t38.loading || runs.loading} /> },
    { t: "sca", kicker: "Scale · rack day", title: "The BMC in charge dies. Its partner takes over.", plain: "Two BMCs work as a pair. The one in charge is killed while a leak hold is open; the partner takes over and keeps the hold. A power surge is capped back under budget.",
      eng: `E25: in charge after ${DECK_FIGURES.e25.takeover} (limit 20 s), inherited the leak hold, answered a new leak in ${DECK_FIGURES.e25.newLeak}. E26: model rack ${p26.data ? `${p26.data.peak_w} W against a ${p26.data.budget_w} W budget, cap ${p26.data.cap_w} W, under budget ${p26.data.under_after_s} s after going over` : "power model"}.`,
      visual: <div className="stack" style={{ gap: 14, width: "100%", maxWidth: 540 }}>
        <div className="slidein s2" style={{ padding: 22, borderRadius: 24, background: "var(--scaT)" }}>
          <Label c="var(--scaI)">E25 · PARTNER TAKEOVER</Label>
          <div style={{ display: "grid", gridTemplateColumns: "repeat(3, minmax(0, 1fr))", gap: 10, marginTop: 12 }}>
            <div><div className="pr-num" style={{ fontSize: 34 }}>{DECK_FIGURES.e25.takeover}</div><div className="small muted">to take charge (limit 20 s)</div></div>
            <div><div className="pr-num" style={{ fontSize: 34 }}>kept</div><div className="small muted">the open leak hold</div></div>
            <div><div className="pr-num" style={{ fontSize: 34 }}>{DECK_FIGURES.e25.newLeak}</div><div className="small muted">to answer a new leak</div></div>
          </div>
        </div>
        <div className="slidein s3" style={{ padding: 22, borderRadius: 24, background: "var(--facT)" }}>
          <Label c="var(--facI)">E26 · POWER SURGE CAPPED</Label>
          {p26.data ? <div style={{ display: "grid", gridTemplateColumns: "repeat(3, minmax(0, 1fr))", gap: 10, marginTop: 12 }}>
            <div><div className="pr-num" style={{ fontSize: 34 }}>{p26.data.peak_w} W</div><div className="small muted">peak, budget {p26.data.budget_w} W</div></div>
            <div><div className="pr-num" style={{ fontSize: 34 }}>{p26.data.cap_w ?? "—"} W</div><div className="small muted">cap set and read back</div></div>
            <div><div className="pr-num" style={{ fontSize: 34 }}>{p26.data.under_after_s != null ? `${p26.data.under_after_s.toFixed(1)} s` : "—"}</div><div className="small muted">back under budget</div></div>
          </div> : p26.loading || runs.loading ? <Skeleton h={70} style={{ marginTop: 12 }} /> : <div className="small muted" style={{ marginTop: 10 }}>No saved E26 run in this console.</div>}
        </div>
        <div className="slidein s4 mono faint" style={{ fontSize: 12 }}>prototype backup-BMC design · emulated BMCs · power is a model with fixed numbers</div>
      </div> },
    { t: "navy", kicker: "Evidence", title: "Every step is on the record.", plain: "Each record carries a fingerprint of the one before it. Change, delete or cut off any record and the checker names the exact entry.",
      eng: "Append-only JSON lines, a SHA-256 hash chain, a Merkle root (RFC 9162) and Ed25519-signed checkpoints. E27, E27b and E27c edit, delete and truncate the ledger; an independent checker names the entry each time.",
      visual: <div className="slidein s2 row" style={{ gap: 10, justifyContent: "center", maxWidth: 560 }}>
        {[1, 2, 3, 4, 5, 6].map((n) => { const bad = n === 4, after = n > 4; return (
          <span key={n} className="row" style={{ gap: 10, flexWrap: "nowrap" }}>
            <span className="stack mono" style={{ gap: 4, padding: "16px 18px", borderRadius: 18, minWidth: 84, ...(bad ? { background: "var(--badT)", border: "2px solid var(--bad)", color: "var(--badI)" } : after ? { background: "var(--warnT)", border: "2px solid var(--warn)", color: "var(--warnI)" } : { background: "var(--okT)", border: "2px solid var(--ok)", color: "var(--okI)" }) }}><b style={{ fontSize: 14 }}>#0{n}</b><span style={{ fontSize: 11 }}>{bad ? "edited" : after ? "not trusted" : "verified"}</span></span>
            {n < 6 && <svg viewBox="0 0 28 14" width="28" height="14" aria-hidden="true"><rect x="1" y="3" width="12" height="8" rx="4" fill="none" stroke="var(--ink3)" strokeWidth="2" /><rect x="15" y="3" width="12" height="8" rx="4" fill="none" stroke="var(--ink3)" strokeWidth="2" /></svg>}
          </span>); })}
        <div style={{ width: "100%", textAlign: "center", marginTop: 20, fontSize: 18, color: "var(--ink2)" }}>Change record #4 and the checker points straight at it.</div>
        <div className="mono faint" style={{ width: "100%", textAlign: "center", fontSize: 12 }}>illustration · real tamper runs: E27, E27b, E27c · <a href="#/evidence">open the ledger</a></div>
      </div> },
    { t: "fac", kicker: "Proof · soak", title: "Does it stay up? Mostly.", plain: `${sk ? `${firstInt(sk.cycles) ?? "?"} update and rollback cycles over ${sk.wall_clock_h} hours, and every one passed. ` : ""}But the memory check failed: several services grow across restarts. That is written down, not hidden.`,
      eng: sk ? `${sk.wall_clock_h} h, ${String(sk.cycles)}; ${sk.service_restarts} service restarts, ${sk.oom_lines} out-of-memory lines. Growth check FAILED${coordM ? `: Coordinator start size ${coordM[1]} → ${coordM[2]} kB across the boots (whole ledger in memory); spdmd and the logging service also grow, cause not found` : ""}. Limit 5 %, not moved.` : "Soak summary not available.",
      visual: soak.loading ? <Skeleton h={260} w={520} r={24} /> : !sk ? <div className="empty">No soak summary in this console.</div> : <div className="stack" style={{ gap: 14, width: "100%", maxWidth: 540 }}>
        <div className="slidein s2" style={{ display: "grid", gridTemplateColumns: "repeat(3, minmax(0, 1fr))", gap: 12 }}>
          <div style={{ padding: 20, borderRadius: 22, background: "var(--okT)" }}><div className="pr-num" style={{ color: "var(--okI)", fontSize: 38 }}>{(/all (\d+) passed/.exec(String(sk.cycles)) ?? [])[1] ?? "?"}/{firstInt(sk.cycles)}</div><div className="small muted">update and rollback cycles passed</div></div>
          <Card style={{ padding: 20 }}><div className="pr-num" style={{ fontSize: 38 }}>{String(sk.service_restarts)}</div><div className="small muted">service restarts</div></Card>
          <Card style={{ padding: 20 }}><div className="pr-num" style={{ fontSize: 38 }}>{String(sk.oom_lines)}</div><div className="small muted">out-of-memory lines</div></Card>
        </div>
        <div className="slidein s3 shake" style={{ padding: 22, borderRadius: 24, background: "var(--badT)", border: "2px solid var(--bad)" }}>
          <Label c="var(--badI)">MEMORY-GROWTH CHECK · FAILED</Label>
          {coordM && <div style={{ fontSize: 24, fontWeight: 700, marginTop: 8 }}>Coordinator start size {coordM[1]} → {coordM[2]} kB</div>}
          <div className="muted" style={{ fontSize: 15, marginTop: 4 }}>It keeps the whole evidence ledger in memory. The 5 % limit was not moved.</div>
        </div>
        <div className="slidein s4 mono faint" style={{ fontSize: 12 }}>{String(sk.wall_clock_h)} h on the emulator · accepted as a finding, fix not approved yet · <a href="#/soak">details</a></div>
      </div> },
    { t: "fac", kicker: "Honest status", title: "What is real today, and what is not.", plain: counts ? `Every run here is on an emulated BMC. ${counts.built} of ${counts.blocks} blocks are built and ${counts.proto} are prototypes; ${counts.replayable} stories can be replayed step by step in this console.` : "Every run here is on an emulated BMC.",
      eng: "Status read from each block manifest; a story counts as a prototype if any block in it is one. QEMU ast2600-evb with device emulators; no real-hardware result. CVE reachability untested; I²C stall cause not found.",
      visual: !counts ? <Skeleton h={260} w={260} r={999} /> : <div className="slidein s2 stack" style={{ alignItems: "center", gap: 22 }}>
        <BigDonut built={counts.built} proto={counts.proto} />
        <div className="row" style={{ gap: 10, justifyContent: "center" }}>
          <span style={big("ok")}>{counts.built} built</span><span style={big("warn")}>{counts.proto} prototype</span>
          <span style={big("blue")}>{counts.stories} stories · {counts.replayable} replayable here</span><span style={big("mute")}>0 real-hardware runs</span>
        </div>
      </div> },
    { t: "lif", kicker: "Business case", title: "What it could be worth: your numbers.", plain: "We found no published figure for how much time a better BMC saves per failure. So the console gives a calculator, not a promise: you type the assumptions, it does the arithmetic.",
      eng: "Hours avoided = racks × incidents per rack per year × hours per incident × share prevented. Every input is an assumption until a pilot measures it; the emulator measured none of them.",
      visual: <div className="stack" style={{ gap: 14, width: "100%", maxWidth: 520 }}>
        {[["Racks", "20 (example)"], ["Incidents per rack per year", "6 (example)"], ["Hours of downtime per incident", "4 h (example)"], ["Share a safety response prevents", "30 % (assumed, a pilot must measure it)"]].map(([a, b], k) => (
          <div key={a} className={`slidein s${Math.min(5, k + 2)} card tight row`} style={{ justifyContent: "space-between" }}><span style={{ fontWeight: 600, fontSize: 17 }}>{a}</span><span className="chip planned">{b}</span></div>))}
        <div className="slidein s5 small" style={{ fontWeight: 600 }}>With these example numbers: 20 × 6 × 4 h × 30 % = 144 downtime hours avoided per year. Change them to your own.</div>
        <a className="btn gbtn slidein s5" href="#/impact" style={{ alignSelf: "start", background: "var(--blueT)", color: "var(--blue)", borderColor: "transparent", fontSize: 16 }}>Open the impact calculator</a>
      </div> },
    { t: "blue", kicker: "Where it stands", title: "Built, checked, and what comes next.", plain: "Phases P00 to P10 are closed: P10 gave one final image pair, organised run records and the cloud live bench. Next: a run on a real board, a fix for the memory growth, and the security findings to OpenBMC.",
      eng: "P00–P10 closed (including P07a and P07h) (P07, P07a, P08, P09 as prototypes); P10 closed as a prototype (2026-11-04). Next: the hardware kit on a real AST2600 board, the ledger memory fix (needs approval), CVE reachability tests, the OpenBMC security process.",
      visual: <div className="stack" style={{ gap: 14, width: "100%", maxWidth: 520 }}>
        {([["DONE", "lif", "Phases P00 to P10 closed", "P07, P07a, P08, P09 and P10 closed as prototypes; P07h research closed"], ["NOW", "sig", "Demo and review", "the cloud live bench, the demo video and the manager review"], ["NEXT", "mute", "A real board, then upstream", "hardware kit on a real AST2600, the ledger memory fix, CVE reachability, OpenBMC security process"]] as const).map(([k, t, a, b], n) => (
          <div key={k} className={`slidein s${n + 2} row`} style={{ gap: 16, padding: 22, borderRadius: 24, flexWrap: "nowrap", ...(t === "mute" ? { background: "var(--card)", border: "1.5px dashed var(--line2)" } : { background: tone(t).t }) }}>
            <span className="mono" style={{ fontSize: 14, fontWeight: 700, padding: "10px 12px", borderRadius: 12, background: t === "mute" ? "var(--muteT)" : tone(t).c, color: t === "lif" ? "#05301d" : t === "mute" ? "var(--muteI)" : "#fff" }}>{k}</span>
            <span><span style={{ display: "block", fontSize: 20, fontWeight: 700 }}>{a}</span><span className="muted" style={{ display: "block", fontSize: 15 }}>{b}</span></span>
          </div>))}
        <a className="btn gbtn slidein s5" href="#/next" style={{ alignSelf: "start" }}>See the future work</a>
      </div> },
  ];
  const n = slides.length;
  const go = useCallback((k: number) => setI(Math.max(0, Math.min(n - 1, k))), [n]);

  useEffect(() => { const t = setTimeout(() => root.current?.focus({ preventScroll: true }), 200); return () => clearTimeout(t); }, []);
  useEffect(() => { if (!auto) return; const t = setInterval(() => setI((x) => (x + 1 >= n ? 0 : x + 1)), 10000); return () => clearInterval(t); }, [auto, n]);
  useEffect(() => {
    const k = (e: KeyboardEvent) => {
      const tag = (e.target as HTMLElement | null)?.tagName;
      if (tag === "INPUT" || tag === "TEXTAREA" || tag === "SELECT") return;
      if (e.key === "ArrowRight" || e.key === "PageDown" || (e.key === " " && tag !== "BUTTON" && tag !== "A")) { e.preventDefault(); setI((x) => Math.min(n - 1, x + 1)); }
      else if (e.key === "ArrowLeft" || e.key === "PageUp") { e.preventDefault(); setI((x) => Math.max(0, x - 1)); }
      else if (e.key === "Home") { e.preventDefault(); go(0); }
      else if (e.key === "End") { e.preventDefault(); go(n - 1); }
      else if (/^[0-9]$/.test(e.key)) { go(e.key === "0" ? 9 : Number(e.key) - 1); }
      else if (e.key === "e" || e.key === "E") setEng((x) => !x);
      else if (e.key === "Escape" && !document.fullscreenElement) location.hash = "#/";
    };
    addEventListener("keydown", k); return () => removeEventListener("keydown", k);
  }, [n, go]);

  const s = slides[i];
  const kc = s.t === "navy" ? { t: "var(--navyT)", i: "var(--navy)" } : tone(s.t);
  const fullscreen = () => { try { if (document.fullscreenElement) document.exitFullscreen(); else root.current?.requestFullscreen?.(); } catch { /* not allowed */ } };

  return (
    <div ref={root} className="pr" tabIndex={0} data-testid="present-deck" aria-label="Presenter. Use the arrow keys, space or number keys to move between slides." style={{ background: "var(--bg)" }}>
      <style>{css}</style>
      <div className="pr-bar">
        <a href="#/" className="glass gbtn pr-g" style={{ textDecoration: "none", paddingLeft: 9 }}><Shield s={26} /><span style={{ fontWeight: 600 }}>Exit to console</span></a>
        <span style={{ flex: 1 }} />
        <span className="emu-badge wm">SAVED RUNS · EMULATED, NOT REAL HARDWARE</span>
        <button type="button" className="glass gbtn pr-g" onClick={() => setEng((x) => !x)} aria-pressed={eng} aria-label="Toggle plain or engineering wording">
          <span style={{ fontWeight: eng ? 500 : 700, color: eng ? "var(--ink2)" : "var(--ink)" }}>Plain</span>
          <span style={{ position: "relative", width: 44, height: 26, borderRadius: 9999, background: eng ? "#0075de" : "rgba(127,127,127,.35)", transition: "background .3s ease", display: "inline-block" }}><span style={{ position: "absolute", top: 3, left: eng ? 21 : 3, width: 20, height: 20, borderRadius: 9999, background: "#fff", boxShadow: "0 2px 6px rgba(0,0,0,.25)", transition: "left .4s cubic-bezier(.34,1.5,.5,1)" }} /></span>
          <span style={{ fontWeight: eng ? 700 : 500, color: eng ? "var(--ink)" : "var(--ink2)" }}>Engineering</span>
        </button>
        <button type="button" className="glass gbtn pr-g" onClick={() => setAuto((x) => !x)} aria-pressed={auto}>{auto ? "Auto-advance: on" : "Auto-advance: off"}</button>
        <button type="button" className="glass gbtn pr-icon" onClick={fullscreen} aria-label="Full screen"><svg viewBox="0 0 24 24" width="18" height="18" aria-hidden="true"><path d="M4 9V4h5M20 9V4h-5M4 15v5h5M20 15v5h-5" stroke="currentColor" strokeWidth="2.2" fill="none" strokeLinecap="round" strokeLinejoin="round" /></svg></button>
      </div>

      <div className="pr-stage">
        <div className="pr-in" key={i}>
          <div style={{ flex: "1 1 480px", minWidth: 0 }} aria-live="polite">
            <div className="slidein" style={{ display: "inline-block", fontSize: 15, fontWeight: 600, padding: "8px 16px", borderRadius: 9999, background: kc.t, color: kc.i }}>{s.kicker}</div>
            <h1 className="pr-h slidein s2">{s.title}</h1>
            <p className="pr-body slidein s3">{eng ? s.eng : s.plain}</p>
            {s.quote && !eng && <p className="pr-quote slidein s4">{s.quote}</p>}
          </div>
          <div className="pr-visual" style={{ flex: "1 1 480px", minWidth: 0, position: "relative", minHeight: 440, display: "flex", alignItems: "center", justifyContent: "center" }}>{s.visual}</div>
        </div>
      </div>

      <div className="pr-foot">
        <div className="glass pr-ctl">
          <button type="button" className="gbtn pr-icon" onClick={() => go(i - 1)} aria-label="Previous slide" disabled={i === 0} style={{ width: 48, height: 48, border: "1px solid var(--line)", background: "var(--thumb)" }}><svg viewBox="0 0 24 24" width="20" height="20" aria-hidden="true"><path d="M15 5l-7 7 7 7" stroke="currentColor" strokeWidth="2.6" fill="none" strokeLinecap="round" strokeLinejoin="round" /></svg></button>
          <div style={{ flex: 1, display: "flex", gap: 6, alignItems: "center", minWidth: 0 }}>
            {slides.map((x, k) => (
              <button key={k} type="button" className={`pr-dot${k < i ? " past" : ""}`} onClick={() => go(k)} aria-label={`Slide ${k + 1}: ${x.title}`} aria-current={k === i ? "step" : undefined}>
                {k === i && <span className={auto ? "prog" : ""} style={{ display: "block", height: "100%", borderRadius: 9999, background: "var(--blue)", width: auto ? undefined : "100%" }} key={`${i}-${auto}`} />}
              </button>
            ))}
          </div>
          <span className="mono" style={{ fontSize: 14, fontWeight: 600, minWidth: 64, textAlign: "center" }}>{i + 1} / {n}</span>
          <span className="pr-keys small muted" style={{ whiteSpace: "nowrap" }}>← → space · 1–9 · E</span>
          <button type="button" className="gbtn pr-icon" onClick={() => go(i + 1)} aria-label="Next slide" disabled={i === n - 1} style={{ width: 48, height: 48, border: 0, background: "#0075de", color: "#fff", boxShadow: "0 8px 18px rgba(0,117,222,.35)" }}><svg viewBox="0 0 24 24" width="20" height="20" aria-hidden="true"><path d="M9 5l7 7-7 7" stroke="currentColor" strokeWidth="2.6" fill="none" strokeLinecap="round" strokeLinejoin="round" /></svg></button>
        </div>
        <p className="tiny faint" style={{ textAlign: "center", margin: "10px 0 0" }}>Numbers read from saved runs and evidence through the console; E03 and E25 figures from {DECK_FIGURES.e03.source.split(" ")[0]} and {DECK_FIGURES.e25.source.split(" ")[0]}. Emulated, not real hardware.</p>
      </div>
    </div>
  );
}

const big = (t: Tone): CSSProperties => ({ fontSize: 15, fontWeight: 600, padding: "9px 14px", borderRadius: 9999, background: tone(t).t, color: tone(t).i });

function BigDonut({ built, proto }: { built: number; proto: number }) {
  const C = 2 * Math.PI * 54, tot = built + proto || 1, a = (built / tot) * C, b = (proto / tot) * C;
  return (
    <div style={{ position: "relative", width: 260, height: 260 }}>
      <svg viewBox="0 0 140 140" width="260" height="260" role="img" aria-label={`${tot} blocks: ${built} built, ${proto} prototype`}>
        <circle cx="70" cy="70" r="54" fill="none" stroke="var(--muteT)" strokeWidth="18" />
        <circle cx="70" cy="70" r="54" fill="none" stroke="var(--ok)" strokeWidth="18" strokeDasharray={`${a} ${C}`} transform="rotate(-90 70 70)" />
        <circle cx="70" cy="70" r="54" fill="none" stroke="var(--warn)" strokeWidth="18" strokeDasharray={`${b} ${C}`} strokeDashoffset={-a} transform="rotate(-90 70 70)" />
      </svg>
      <div style={{ position: "absolute", inset: 0, display: "flex", flexDirection: "column", alignItems: "center", justifyContent: "center" }}><span style={{ fontSize: 54, fontWeight: 700, letterSpacing: "-2px" }}>{tot}</span><span className="muted" style={{ fontSize: 15 }}>blocks</span></div>
    </div>
  );
}

function BlindVisual({ a, b, loading }: { a?: ThermalDoc; b?: ThermalDoc; loading: boolean }) {
  if (loading && (!a || !b)) return <Skeleton h={300} w={540} r={28} />;
  if (!a || !b) return <div className="empty">The E37 and E38 saved runs are not in this console. <a href="#/blind">Open the blind window page</a>.</div>;
  const max = Math.max(a.max_temp_c, b.max_temp_c, a.limit_c);
  const alarm = b.alarms?.[0];
  return (
    <div className="slidein s2" style={{ width: "100%", maxWidth: 560, padding: 28, borderRadius: 28, background: "var(--card)", border: "1px solid var(--line)" }}>
      <div className="small muted" style={{ fontWeight: 600, fontSize: 14 }}>Hottest point of the model rack while the BMC was away</div>
      <div className="stack" style={{ position: "relative", marginTop: 18, gap: 16 }}>
        <div style={{ position: "absolute", top: -6, bottom: -6, left: `${(a.limit_c / max) * 100}%`, width: 2, background: "var(--bad)", opacity: .6 }} />
        {([["Classic restart (E37)", a, "bad"], ["Prepared restart (E38)", b, "ok"]] as const).map(([l, d, t], k) => (
          <div key={l}><div className="row" style={{ justifyContent: "space-between", fontSize: 15, marginBottom: 6 }}><b>{l}</b><span className="mono" style={{ color: tone(t).i, fontWeight: 700 }}>{d.max_temp_c.toFixed(1)} °C</span></div>
            <div style={{ height: 30, borderRadius: 10, background: "var(--muteT)", overflow: "hidden" }}><span className="grow" style={{ display: "block", height: "100%", width: `${(d.max_temp_c / max) * 100}%`, background: tone(t).c, animationDelay: `${k * .1}s` }} /></div></div>
        ))}
      </div>
      <div className="mono" style={{ fontSize: 12, color: "var(--badI)", marginTop: 10 }}>red line: {a.limit_c} °C, the host stops its work</div>
      <div style={{ display: "grid", gridTemplateColumns: "repeat(2, minmax(0, 1fr))", gap: 12, marginTop: 20 }}>
        <div style={{ padding: 16, borderRadius: 18, background: a.host_tripped ? "var(--badT)" : "var(--okT)" }}><div style={{ fontSize: 18, fontWeight: 700, color: a.host_tripped ? "var(--badI)" : "var(--okI)" }}>Host work {a.host_tripped ? "lost" : "kept"}</div><div className="small muted">classic restart</div></div>
        <div style={{ padding: 16, borderRadius: 18, background: b.host_tripped ? "var(--badT)" : "var(--okT)" }}><div style={{ fontSize: 18, fontWeight: 700, color: b.host_tripped ? "var(--badI)" : "var(--okI)" }}>Host work {b.host_tripped ? "lost" : "kept"}</div><div className="small muted">prepared{alarm ? ` · watchdog alarm after ${Math.round(alarm.after_s)} s` : ""}</div></div>
      </div>
      <div className="mono faint" style={{ fontSize: 12, marginTop: 14 }}>same-image reboot and a model rack · real fan behaviour unverified</div>
    </div>
  );
}

/* ---------------------------------------------------- one saved run, step by step */
function RunSteps({ runId }: { runId: string }) {
  const [ev, setEv] = useState<TraceEvent[] | null>(null);
  const [err, setErr] = useState<unknown>(null);
  const [i, setI] = useState(0);
  useEffect(() => {
    let live = true;
    load(`trace:${runId}`, () => api.trace(runId)).then((t) => live && setEv(t.events.filter((e) => e.kind !== "process" || e.plain)), (e) => { if (live) { setErr(e); setEv([]); } });
    return () => { live = false; };
  }, [runId]);
  useEffect(() => {
    const k = (e: KeyboardEvent) => {
      if (e.key === "ArrowRight" || e.key === " ") { e.preventDefault(); setI((x) => Math.min(x + 1, Math.max((ev?.length ?? 1) - 1, 0))); }
      else if (e.key === "ArrowLeft") setI((x) => Math.max(x - 1, 0));
      else if (e.key === "Escape") location.hash = "#/present";
    };
    addEventListener("keydown", k); return () => removeEventListener("keydown", k);
  }, [ev]);
  if (ev === null) return <PageSkeleton cards={2} />;
  if (!ev.length) return <div className="page"><div className="empty" data-testid="present-empty">No saved run to present{err ? "" : " yet"}.</div>{err ? <div style={{ marginTop: 12 }}><ErrorBox error={err} /></div> : null}</div>;
  const e = ev[Math.min(i, ev.length - 1)];
  const pct = ((i + 1) / ev.length) * 100;
  const fail = e.status === "fail";
  return (
    <div className="pr" data-testid="present" style={{ padding: "0 0 24px" }}>
      <style>{css}</style>
      <div className="pr-bar">
        <a href="#/present" className="glass gbtn pr-g" style={{ textDecoration: "none", paddingLeft: 9 }}><Shield s={26} /><span style={{ fontWeight: 600 }}>Back to the slides</span></a>
        <span style={{ flex: 1 }} />
        <span className="mono emu-badge wm" style={{ overflowWrap: "anywhere" }}>REPLAY OF A SAVED RUN · {runId} · step {i + 1} of {ev.length}</span>
      </div>
      <div className="pr-stage">
        <div style={{ width: "100%", maxWidth: 1000, textAlign: "center" }} key={i}>
          <div className="slidein" style={{ display: "inline-flex", gap: 8, alignItems: "center", fontSize: 15, fontWeight: 600, padding: "8px 16px", borderRadius: 9999, background: fail ? "var(--badT)" : "var(--okT)", color: fail ? "var(--badI)" : "var(--okI)" }}>{fail ? "FAILED" : "OK"} · {e.plane}</div>
          <h1 className="pr-h slidein s2" data-testid="present-title" style={{ margin: "22px auto 18px" }}>{e.title_plain}</h1>
          <p className="pr-body slidein s3" style={{ margin: "0 auto" }}>{e.plain ?? e.result}</p>
          {e.analogy && <p className="pr-quote slidein s4" style={{ margin: "22px auto 0", textAlign: "left" }}>{e.analogy}</p>}
          <p className="slidein s4 mono" style={{ marginTop: 22, fontSize: 13, color: fail ? "var(--badI)" : "var(--ink2)", overflowWrap: "anywhere" }}>{e.result}</p>
        </div>
      </div>
      <div className="pr-foot">
        <div className="glass pr-ctl">
          <button type="button" className="gbtn pr-icon" onClick={() => setI((x) => Math.max(x - 1, 0))} aria-label="Back" disabled={i === 0} style={{ width: 48, height: 48, border: "1px solid var(--line)", background: "var(--thumb)" }}><svg viewBox="0 0 24 24" width="20" height="20" aria-hidden="true"><path d="M15 5l-7 7 7 7" stroke="currentColor" strokeWidth="2.6" fill="none" strokeLinecap="round" strokeLinejoin="round" /></svg></button>
          <div style={{ flex: 1, height: 8, borderRadius: 9999, background: "var(--line2)", overflow: "hidden" }}><div style={{ height: "100%", width: `${pct}%`, background: "var(--blue)", borderRadius: 9999, transition: "width .3s ease" }} /></div>
          <span className="mono" style={{ fontSize: 14, fontWeight: 600, minWidth: 72, textAlign: "center" }}>{i + 1} / {ev.length}</span>
          <button type="button" className="gbtn pr-icon" onClick={() => setI((x) => Math.min(x + 1, ev.length - 1))} data-testid="present-next" aria-label="Next" style={{ width: 48, height: 48, border: 0, background: "#0075de", color: "#fff" }}><svg viewBox="0 0 24 24" width="20" height="20" aria-hidden="true"><path d="M9 5l7 7-7 7" stroke="currentColor" strokeWidth="2.6" fill="none" strokeLinecap="round" strokeLinejoin="round" /></svg></button>
        </div>
        <p className="tiny faint" style={{ textAlign: "center", margin: "10px 0 0" }}>Emulated, not real hardware. Keys: → or Space next, ← back, Esc back to the slides.</p>
      </div>
    </div>
  );
}
