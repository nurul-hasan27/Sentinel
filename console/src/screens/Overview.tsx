/** Overview.tsx — the home page: what Sentinel is, where it started, the six planes, where things stand, open limits, the way in.
 *  Plain English: one page that tells the whole story in a minute; every count is read from the repository through the API.
 *  Links: design canvas board "Main", src/content/overview.ts, docs/adr/0054-console-from-canvas.md */
import { useMemo, type CSSProperties, type ReactElement, type ReactNode } from "react";
import { api } from "../api";
import { useData } from "../ui/useData";
import { Chip, CountUp, Skeleton, Source, tone, type Tone } from "../ui/kit";
import { LIMITS, ORIGIN, PHASES, PHASES_SOURCE, P10, PLANES, STAGE_B, WAY_IN, storyGroup, type PlaneId } from "../content/overview";

const css = `
.ov-hero h1{font-size:clamp(40px,6vw,64px);line-height:1.04;letter-spacing:-2.2px;font-weight:700;margin:22px 0 18px;text-wrap:balance}
.ov-pill{display:inline-block;background:var(--fac);color:#2b1b00;padding:0 18px 4px;border-radius:9999px;transform:rotate(-1.5deg)}
.bob2{animation:bob 5.5s ease-in-out -2s infinite}
.ov-tile{display:block;text-decoration:none;border-radius:20px;padding:22px;min-height:240px;outline-offset:4px}
.ov-tile:hover{color:inherit}
${PLANES.map((p) => `.ov-tile[data-p="${p.id}"]{background:var(--${p.t});color:${p.on}} :root[data-theme="dark"] .ov-tile[data-p="${p.id}"]{color:${p.onDark}}`).join("\n")}
.ov-ico{display:flex;width:60px;height:60px;border-radius:18px;background:rgba(255,255,255,.92);align-items:center;justify-content:center;box-shadow:0 6px 14px rgba(0,0,0,.12);transition:transform .35s cubic-bezier(.34,1.6,.5,1)}
.ov-tile:hover .ov-ico{transform:rotate(-8deg) scale(1.1)}
.ov-visual{position:relative;height:400px}
.ov-stops{position:relative;height:72px}
.ov-stop{position:absolute;top:8px;transform:translateX(-50%);width:52px;height:52px;border-radius:16px;background:var(--card);border:1px solid var(--line);display:flex;align-items:center;justify-content:center}
.ov-origin{display:grid;grid-template-columns:repeat(5,minmax(0,1fr));gap:8px;text-align:center}
@media (max-width:640px){.ov-visual{height:340px}.ov-stop{width:40px;height:40px;border-radius:12px}.ov-stop svg{width:28px;height:28px}.ov-origin{grid-template-columns:repeat(5,minmax(0,1fr));gap:4px}.ov-origin .s{display:none}}
`;

export const PlaneIcon = ({ id, size = 44 }: { id: PlaneId; size?: number }) => {
  const p = { viewBox: "0 0 48 48", width: size, height: size, "aria-hidden": true } as const;
  switch (id) {
    case "signal": return <svg {...p}><ellipse cx="24" cy="43" rx="12" ry="3" fill="#000" opacity=".08" /><circle cx="24" cy="31" r="5" fill="#0a6fd6" /><path d="M15 23a12 12 0 0 1 18 0" stroke="#3d8ff0" strokeWidth="4.5" strokeLinecap="round" fill="none" /><path d="M9 16a20 20 0 0 1 30 0" stroke="#8cc0ff" strokeWidth="4.5" strokeLinecap="round" fill="none" /><circle cx="22.5" cy="29.5" r="1.5" fill="#fff" /></svg>;
    case "trust": return <svg {...p}><ellipse cx="24" cy="44" rx="11" ry="2.5" fill="#000" opacity=".08" /><path d="M17 31l-4 11 6-3 4 5 2-10z" fill="#8f76ff" /><path d="M31 31l4 11-6-3-4 5-2-10z" fill="#4f32c4" /><circle cx="24" cy="21" r="14" fill="#6d4fe8" /><circle cx="24" cy="21" r="10" fill="#8f76ff" /><path d="M18.5 21l4 4 7.5-8" stroke="#fff" strokeWidth="3.4" strokeLinecap="round" strokeLinejoin="round" fill="none" /></svg>;
    case "shield": return <svg {...p}><ellipse cx="24" cy="43" rx="13" ry="3" fill="#000" opacity=".08" /><path d="M16 21v-5a8 8 0 0 1 16 0v5" stroke="#9aa3b5" strokeWidth="4.5" fill="none" /><rect x="11" y="19" width="26" height="21" rx="7" fill="#a8260f" /><rect x="11" y="19" width="26" height="18" rx="7" fill="#ff5a41" /><circle cx="24" cy="27" r="3.2" fill="#fff" /><rect x="22.6" y="28" width="2.8" height="5" rx="1.4" fill="#fff" /></svg>;
    case "lifecycle": return <svg {...p}><ellipse cx="24" cy="44" rx="12" ry="2.5" fill="#000" opacity=".08" /><path d="M36 19a13 13 0 0 0-23.5-3" stroke="#22b573" strokeWidth="5" strokeLinecap="round" fill="none" /><path d="M12 27a13 13 0 0 0 23.5 3" stroke="#0b6e43" strokeWidth="5" strokeLinecap="round" fill="none" /><path d="M10 9v8h8" stroke="#22b573" strokeWidth="5" strokeLinecap="round" strokeLinejoin="round" fill="none" /><path d="M38 37v-8h-8" stroke="#0b6e43" strokeWidth="5" strokeLinecap="round" strokeLinejoin="round" fill="none" /></svg>;
    case "facility": return <svg {...p}><ellipse cx="24" cy="44" rx="11" ry="2.5" fill="#000" opacity=".08" /><path d="M24 5c6 9 12 15 12 23a12 12 0 0 1-24 0c0-8 6-14 12-23z" fill="#3d8ff0" /><path d="M24 5c6 9 12 15 12 23a12 12 0 0 1-12 12z" fill="#0a6fd6" /><path d="M17.5 27a6.5 6.5 0 0 0 4.5 6.5" stroke="#fff" strokeWidth="2.8" strokeLinecap="round" fill="none" opacity=".9" /></svg>;
    default: return <svg {...p}><ellipse cx="24" cy="44" rx="13" ry="2.5" fill="#000" opacity=".08" /><rect x="12" y="4" width="24" height="37" rx="6" fill="#6e4532" /><rect x="15.5" y="8.5" width="17" height="7" rx="2.5" fill="#c49279" /><rect x="15.5" y="18.5" width="17" height="7" rx="2.5" fill="#c49279" /><rect x="15.5" y="28.5" width="17" height="7" rx="2.5" fill="#c49279" /><circle cx="29" cy="12" r="1.5" fill="#2fcf86" /><circle cx="29" cy="22" r="1.5" fill="#2fcf86" /><circle cx="29" cy="32" r="1.5" fill="#ffb110" /></svg>;
  }
};

const Arrow = ({ s = 14 }: { s?: number }) => <svg viewBox="0 0 24 24" width={s} height={s} aria-hidden="true"><path d="M5 12h14M13 6l6 6-6 6" stroke="currentColor" strokeWidth="2" fill="none" strokeLinecap="round" strokeLinejoin="round" /></svg>;

const HERO_STOPS: [string, ReactElement][] = [
  ["Error report", <svg key="a" viewBox="0 0 48 48" width="38" height="38" aria-hidden="true"><g fill="#9aa3b5"><rect x="8" y="13" width="5" height="3" rx="1.5" /><rect x="8" y="20" width="5" height="3" rx="1.5" /><rect x="8" y="27" width="5" height="3" rx="1.5" /><rect x="35" y="13" width="5" height="3" rx="1.5" /><rect x="35" y="20" width="5" height="3" rx="1.5" /><rect x="35" y="27" width="5" height="3" rx="1.5" /></g><rect x="12" y="8" width="24" height="29" rx="6" fill="#2f3a55" /><rect x="12" y="8" width="24" height="26" rx="6" fill="#56648a" /><rect x="17" y="13" width="14" height="14" rx="3" fill="#7ee0b0" /></svg>],
  ["Cable cut", <svg key="b" viewBox="0 0 48 48" width="38" height="38" aria-hidden="true"><rect x="18" y="4" width="12" height="11" rx="2" fill="#c9ced8" /><rect x="13" y="14" width="22" height="24" rx="7" fill="#0756a6" /><rect x="13" y="14" width="22" height="21" rx="7" fill="#3d8ff0" /><path d="M24 19v11M24 19l-3 3M24 19l3 3M20 27h8" stroke="#fff" strokeWidth="2.2" strokeLinecap="round" fill="none" /></svg>],
  ["Forged part", <svg key="c" viewBox="0 0 48 48" width="38" height="38" aria-hidden="true"><circle cx="24" cy="21" r="14" fill="#6d4fe8" /><circle cx="24" cy="21" r="10" fill="#8f76ff" /><path d="M19 16l10 10M29 16L19 26" stroke="#fff" strokeWidth="3.4" strokeLinecap="round" /></svg>],
  ["Leak", <svg key="d" viewBox="0 0 48 48" width="38" height="38" aria-hidden="true"><path d="M24 5c6 9 12 15 12 23a12 12 0 0 1-24 0c0-8 6-14 12-23z" fill="#3d8ff0" /><path d="M24 5c6 9 12 15 12 23a12 12 0 0 1-12 12z" fill="#0a6fd6" /></svg>],
  ["Ledger", <svg key="e" viewBox="0 0 48 48" width="38" height="38" aria-hidden="true"><rect x="5" y="25" width="15" height="13" rx="4" fill="#22b573" /><rect x="28" y="25" width="15" height="13" rx="4" fill="#0a6fd6" /><rect x="16.5" y="8" width="15" height="13" rx="4" fill="#6d4fe8" /><path d="M20 31.5h8M21 21l-3 4M27 21l3 4" stroke="#8b867f" strokeWidth="2.2" strokeLinecap="round" /></svg>],
];

/** Pulls the first whole number out of a soak summary field such as "120 (90 good …)". */
const firstInt = (v: unknown) => { const m = /\d+/.exec(String(v ?? "")); return m ? Number(m[0]) : null; };

export default function Overview() {
  const blocks = useData("blocks", api.blocks);
  const stories = useData("stories", api.stories);
  const runs = useData("runs", api.runs);
  const soak = useData("soak", api.soak);

  const flagshipRun = runs.data?.find((r) => r.story === "bad-night-in-the-rack");
  const flagshipHref = flagshipRun ? `#/run/replay/${flagshipRun.run_id}` : "#/journey";
  const flagshipSteps = stories.data?.find((s) => s.story === "bad-night-in-the-rack")?.steps;

  const stats = useMemo(() => {
    if (!blocks.data) return null;
    const per: Record<string, { built: number; proto: number }> = {};
    let built = 0, proto = 0;
    for (const b of blocks.data) {
      const folder = b.id.split("/")[0];
      const k = PLANES.some((p) => p.id === folder) ? folder : "shared";
      per[k] ??= { built: 0, proto: 0 };
      if (b.status === "built") { per[k].built++; built++; } else { per[k].proto++; proto++; }
    }
    return { per, built, proto, total: blocks.data.length };
  }, [blocks.data]);
  const storyCount = useMemo(() => {
    const c: Record<string, number> = {};
    for (const s of stories.data ?? []) { const g = storyGroup(s.story); c[g] = (c[g] ?? 0) + 1; }
    return c;
  }, [stories.data]);
  const savedStories = useMemo(() => new Set((runs.data ?? []).map((r) => r.story)).size, [runs.data]);

  const sk = soak.data?.soak as Record<string, unknown> | null | undefined;
  const vex = soak.data?.vex as Record<string, unknown> | null | undefined;
  const byStatus = (vex?.by_status ?? {}) as Record<string, number>;
  const growthFailed = /FAILED/i.test(String(sk?.result ?? ""));

  return (
    <div className="page" style={{ paddingTop: 48 }}>
      <style>{css}</style>

      {/* hero */}
      <section className="ov-hero" style={{ display: "flex", flexWrap: "wrap", gap: 48, alignItems: "center" }}>
        <div className="rise" style={{ flex: "1 1 520px", minWidth: 0 }}>
          <div style={{ display: "inline-flex", alignItems: "center", gap: 8, padding: "6px 12px 6px 8px", borderRadius: 9999, background: "var(--card)", border: "1px solid var(--line)", fontSize: 13, color: "var(--ink2)" }}>
            <span style={{ position: "relative", width: 10, height: 10, display: "inline-block" }}><span className="ping" style={{ position: "absolute", inset: 0, borderRadius: 9999, background: "var(--fac)" }} /><span style={{ position: "absolute", inset: 0, borderRadius: 9999, background: "var(--fac)" }} /></span>
            Saved test runs · emulated hardware · <b style={{ color: "var(--ink)", fontWeight: 600 }}>not live</b>
          </div>
          <h1>Watch a server <span className="ov-pill">protect itself</span>, one hop at a time.</h1>
          <p style={{ fontSize: 19, lineHeight: 1.55, color: "var(--ink2)", margin: "0 0 28px", maxWidth: 600 }}>Sentinel Platform is one OpenBMC system with six jobs and one decision-maker, the Safety Coordinator. This console replays its saved test runs step by step, so you can follow every message, decision and proof, in plain words or down to the bytes. Every line comes from a real probe on an emulated BMC.</p>
          <div className="row" style={{ gap: 10 }}>
            <a className="btn primary gbtn" href={flagshipHref} style={{ boxShadow: "0 8px 20px rgba(0,117,222,.28)", fontSize: 15 }}><svg viewBox="0 0 24 24" width="16" height="16" aria-hidden="true"><path d="M7 4.5v15l12-7.5z" fill="#fff" /></svg>Play the flagship story</a>
            <a className="btn gbtn" href="#/compare" style={{ background: "var(--blueT)", color: "var(--blue)", borderColor: "transparent", fontSize: 15 }}>See the forged part refused</a>
            <a className="btn ghost gbtn" href="#/present" style={{ borderColor: "transparent", fontWeight: 500, fontSize: 15 }}>Presenter mode <Arrow s={16} /></a>
          </div>
        </div>

        <div className="rise d2 ov-visual" style={{ flex: "1 1 460px", minWidth: 0 }} aria-hidden="true">
          <div className="bob" style={{ position: "absolute", left: "8%", top: "4%", width: 120, height: 120, borderRadius: 9999, background: "var(--fac)" }} />
          <div className="bob2" style={{ position: "absolute", right: "6%", top: 0, width: 96, height: 96, borderRadius: 28, background: "var(--sig)", rotate: "12deg" }} />
          <div className="bob2" style={{ position: "absolute", left: "2%", bottom: "6%", width: 150, height: 64, borderRadius: 9999, background: "var(--tru)" }} />
          <div className="bob" style={{ position: "absolute", right: "12%", bottom: "2%", width: 72, height: 72, borderRadius: 9999, background: "var(--shi)" }} />
          <div className="bob" style={{ position: "absolute", right: "30%", top: "30%", width: 40, height: 40, borderRadius: 12, background: "var(--lif)" }} />
          <div className="glass" style={{ position: "absolute", left: "6%", right: "6%", top: "15%", borderRadius: 28, padding: "22px 22px 20px" }}>
            <div className="row" style={{ gap: 10, marginBottom: 18, flexWrap: "nowrap" }}>
              <span className="mono" style={{ fontSize: 12, fontWeight: 600, padding: "4px 9px", borderRadius: 8, background: "#02093a", color: "#fff" }}>FLAGSHIP</span>
              <span style={{ fontSize: 14, fontWeight: 600, minWidth: 0, overflow: "hidden", textOverflow: "ellipsis", whiteSpace: "nowrap" }}>A bad night in the rack</span>
              <span style={{ flex: 1 }} />
              <span className="mono" style={{ fontSize: 11, color: "var(--ink2)" }}>{flagshipRun ? "saved run" : "story"}</span>
            </div>
            <div className="ov-stops">
              <div style={{ position: "absolute", left: "6%", right: "6%", top: 34, height: 3, borderRadius: 3, background: "var(--line2)" }} />
              {HERO_STOPS.map(([, icon], i) => <div key={i} className="ov-stop" style={{ left: `${6 + i * 22}%` }}>{icon}</div>)}
              <div className="travel" style={{ position: "absolute", top: 28, width: 16, height: 16, marginLeft: -8, borderRadius: 9999, background: "var(--blue)", boxShadow: "0 0 0 5px rgba(0,117,222,.18), 0 4px 10px rgba(0,117,222,.4)" }} />
            </div>
            <div style={{ display: "flex", justifyContent: "space-between", fontSize: 11.5, color: "var(--ink2)", marginTop: 6, padding: "0 1%" }}>{HERO_STOPS.map(([l]) => <span key={l}>{l}</span>)}</div>
            <div className="row" style={{ gap: 8, marginTop: 18 }}>
              {flagshipSteps != null ? <span style={pill("sig")}>{flagshipSteps} steps</span> : <Skeleton h={26} w={80} r={99} />}
              <span style={pill("tru")}>forged part refused</span>
              <span style={pill("lif")}>tamper caught at the exact entry</span>
            </div>
          </div>
        </div>
      </section>

      <section className="rise d3 grid g260" style={{ marginTop: 40, gap: 12 }}>
        <div className="card tight row" style={{ gap: 14, flexWrap: "nowrap", borderRadius: 14 }}>
          <span className="row" style={{ gap: 4, flex: "none", flexWrap: "nowrap" }}><Chip kind="built">Built</Chip><Chip kind="prototype">Prototype</Chip><Chip kind="planned">Planned</Chip></span>
          <span className="small muted">Every block and story shows how real it is.</span>
        </div>
        <div className="card tight row" style={{ gap: 14, flexWrap: "nowrap", borderRadius: 14 }}><Chip kind="emu">EMULATED</Chip><span className="small muted">Runs use QEMU and software copies of devices, not real hardware.</span></div>
        <div className="card tight row" style={{ gap: 14, flexWrap: "nowrap", borderRadius: 14 }}><Chip kind="ok">SAVED RUN</Chip><span className="small muted">Numbers come from saved run bundles. Nothing is typed in.</span></div>
      </section>

      {/* where it started */}
      <section className="rise d4 card" style={{ marginTop: 72, borderRadius: 24, padding: 28 }}>
        <div style={{ display: "flex", justifyContent: "space-between", alignItems: "start", gap: 16, flexWrap: "wrap" }}>
          <div style={{ maxWidth: 760 }}>
            <div className="eyebrow" style={{ color: "var(--sig)" }}>Where it started</div>
            <h2 style={{ fontSize: "clamp(22px, 3vw, 30px)", letterSpacing: "-.9px", lineHeight: 1.15, margin: "6px 0 8px", fontWeight: 700 }}>A GPU fails at 2 a.m. and the operating system is dead. Can the BMC still get the error report?</h2>
            <p className="muted" style={{ fontSize: 15, margin: 0 }}>That was the first question, and it is built. The accelerator sends its hardware error record (CPER) to the BMC over the management link, not the network the OS uses. The BMC stores it byte for byte, decodes the AMD-specific fields and shows it in Redfish with the original kept.</p>
          </div>
          <a className="btn gbtn" href={flagshipHref} style={{ background: "var(--sig)", color: "#fff", borderColor: "transparent" }}>Watch a report travel <Arrow /></a>
        </div>
        <div style={{ position: "relative", marginTop: 26 }}>
          <div style={{ position: "absolute", left: "6%", right: "6%", top: 21, height: 2, background: "var(--line2)" }} />
          <div className="travel" style={{ position: "absolute", top: 15, width: 14, height: 14, marginLeft: -7, borderRadius: 9999, background: "var(--sig)", boxShadow: "0 0 0 5px var(--sigT)" }} />
          <div className="ov-origin" style={{ position: "relative" }}>
            {([["GPU", "Accelerator", "emulated; writes the CPER record"], ["MCTP", "Three cables", "serial, I²C, USB (emulated)"], ["PLDM", "CPER event", "stored byte for byte"], ["AMD", "Decoded", "our AMD plugin, public API"], ["REST", "Redfish", "event, original kept"]] as const).map(([k, t, s]) => (
              <div key={k}>
                <div className="mono" style={{ width: 44, height: 44, margin: "0 auto", borderRadius: 14, background: "var(--sigT)", color: "var(--sigI)", display: "flex", alignItems: "center", justifyContent: "center", fontSize: 11, fontWeight: 700 }}>{k}</div>
                <div style={{ fontSize: 13.5, fontWeight: 600, marginTop: 8 }}>{t}</div>
                <div className="tiny faint s">{s}</div>
              </div>
            ))}
          </div>
        </div>
        <div className="row" style={{ gap: 8, marginTop: 22 }}>
          {ORIGIN.facts.map((f) => <span key={f.text} style={{ fontSize: 12.5, fontWeight: 600, padding: "5px 10px", borderRadius: 9, ...(f.k === "ok" ? { background: "var(--okT)", color: "var(--okI)" } : f.k === "emu" ? { background: "var(--muteT)", color: "var(--muteI)" } : { border: "1px dashed var(--line2)", color: "var(--ink2)" }) }}>{f.text}</span>)}
        </div>
        <p className="tiny faint" style={{ margin: "14px 0 0" }}>Source: {ORIGIN.source}</p>
      </section>

      {/* six planes */}
      <section className="section" style={{ marginTop: 80 }}>
        <div style={{ display: "flex", alignItems: "end", justifyContent: "space-between", gap: 16, flexWrap: "wrap", marginBottom: 20 }}>
          <div><div className="eyebrow">Six jobs, one brain</div><h2 className="h2">The six planes</h2></div>
          <p className="muted" style={{ fontSize: 15, maxWidth: 480, margin: 0 }}>Each plane has one colour, used the same way everywhere in this console. Open one to see its stories in the library.</p>
        </div>
        <div className="grid" style={{ gap: 14 }}>
          {PLANES.map((p, i) => {
            const b = stats?.per[p.id];
            return (
              <a key={p.id} className={`ov-tile lift rise d${Math.min(6, i + 1)}`} data-p={p.id} href="#/stories" onClick={() => { try { sessionStorage.setItem("sentinel-lib-plane", p.id); } catch { /* storage blocked */ } }}>
                <span style={{ display: "flex", alignItems: "start", justifyContent: "space-between", gap: 12 }}>
                  <span className="ov-ico"><PlaneIcon id={p.id} /></span>
                  <span className="mono" style={{ fontSize: 12, fontWeight: 600, padding: "4px 9px", borderRadius: 9999, background: "rgba(255,255,255,.22)" }}>{stories.data ? `${storyCount[p.id] ?? 0} stories` : "…"}</span>
                </span>
                <span style={{ display: "block", fontSize: 24, fontWeight: 700, letterSpacing: "-.5px", marginTop: 18 }}>{p.name}</span>
                <span style={{ display: "block", fontSize: 15, fontWeight: 600, marginTop: 2, opacity: .92 }}>{p.job}</span>
                <span style={{ display: "block", fontSize: 14, lineHeight: 1.45, marginTop: 8, opacity: .88 }}>{p.desc}</span>
                <span className="mono" style={{ display: "block", fontSize: 12, marginTop: 14, opacity: .9 }}>{b ? `${b.built} built · ${b.proto} prototype blocks` : stats ? "0 blocks" : "…"}</span>
              </a>
            );
          })}
        </div>
      </section>

      {/* where things stand */}
      <section className="section">
        <div className="eyebrow">Where things stand</div>
        <h2 className="h2" style={{ marginBottom: 20 }}>What is built, and what it has proved</h2>
        <div className="grid" style={{ gridTemplateColumns: "repeat(auto-fit, minmax(min(290px, 100%), 1fr))", gap: 14 }}>
          <div className="card rise d1" style={{ borderRadius: 16 }} data-testid="ov-blocks">
            <div style={{ fontSize: 15, fontWeight: 600 }}>Blocks</div>
            <div className="small muted" style={{ marginTop: 2 }}>Drop-in steps the stories are made of</div>
            {stats ? <Donut built={stats.built} proto={stats.proto} stories={stories.data?.length} /> : <Skeleton h={140} style={{ marginTop: 18 }} />}
          </div>
          <div className="card rise d2" style={{ borderRadius: 16 }}>
            <div style={{ fontSize: 15, fontWeight: 600 }}>Blocks per plane</div>
            <div className="small muted" style={{ marginTop: 2 }}>Solid = built · tint = prototype</div>
            {stats ? <PlaneBars per={stats.per} /> : <Skeleton h={170} style={{ marginTop: 18 }} />}
          </div>
          <div className="card rise d3" style={{ borderRadius: 16 }}>
            <div style={{ fontSize: 15, fontWeight: 600 }}>Phases</div>
            <div className="small muted" style={{ marginTop: 2 }}>P00 to P09 closed (prototypes where marked); P10 built, awaiting sign-off</div>
            <div className="stack" style={{ gap: 6, marginTop: 16 }}>
              {PHASES.map((ph) => (
                <div key={ph.id} className="row" style={{ gap: 10, fontSize: 13, flexWrap: "nowrap" }}>
                  <span className="mono faint" style={{ width: 40, fontSize: 11 }}>{ph.id}</span>
                  <span style={{ flex: 1, minWidth: 0, whiteSpace: "nowrap", overflow: "hidden", textOverflow: "ellipsis" }}>{ph.name}</span>
                  <span style={{ flex: "none", fontSize: 11, fontWeight: 600, padding: "3px 8px", borderRadius: 9999, whiteSpace: "nowrap", ...phaseChip(ph.state) }}>{ph.state}</span>
                </div>
              ))}
            </div>
            <p className="tiny faint" style={{ margin: "12px 0 0" }}>Source: {PHASES_SOURCE}</p>
          </div>
          <div className="card rise d4" style={{ borderRadius: 16 }}>
            <div style={{ fontSize: 15, fontWeight: 600 }}>Proof so far</div>
            <div className="small muted" style={{ marginTop: 2 }}>Final image pair (p10) plus P09 results; emulator only</div>
            <div className="stack" style={{ gap: 14, marginTop: 18 }}>
              <ProofRow v={`${P10.defaultOk + P10.hardenedOk}`}>stories rerun and passing on the final p10 images: {P10.defaultOk} default, {P10.hardenedOk} hardened. The other {P10.carried} are carried from an older image and labelled so</ProofRow>
              <ProofRow v={STAGE_B.flagshipRuns}>runs of the three flagship stories pass</ProofRow>
              <ProofRow v={String(STAGE_B.regression.earlier + STAGE_B.regression.stageA)}>bundles re-run and passing: {STAGE_B.regression.earlier} earlier-phase, {STAGE_B.regression.stageA} Stage A and flagship (the 9 flagship runs are among the {STAGE_B.regression.stageA})</ProofRow>
              {soak.loading ? <Skeleton h={34} /> : sk ? (
                <ProofRow v={String(firstInt(sk.cycles) ?? "?")}>soak cycles in {String(sk.wall_clock_h ?? "?")} h{growthFailed ? <>, all passed, but the memory-growth check <b style={{ color: "var(--badI)" }}>failed</b></> : null}</ProofRow>
              ) : <ProofRow v="—">soak not measured yet</ProofRow>}
              {soak.loading ? <Skeleton h={34} /> : vex ? (
                <ProofRow v={String(vex.advisories_cvss7 ?? "?")}>serious advisories triaged: {byStatus.affected ?? 0} affected by version, {byStatus.fixed ?? 0} fixed, {byStatus.not_affected ?? 0} not affected, {byStatus.under_investigation ?? 0} open</ProofRow>
              ) : <ProofRow v="—">CVE triage not available</ProofRow>}
            </div>
            <p className="tiny faint" style={{ margin: "12px 0 0" }}>Source: evidence/P10/index; {STAGE_B.source}; evidence/P09/soak, evidence/P09/vex. No new soak on p10</p>
          </div>
        </div>
      </section>

      {/* open limits */}
      <section className="section">
        <div style={{ display: "flex", alignItems: "end", justifyContent: "space-between", gap: 16, flexWrap: "wrap", marginBottom: 20 }}>
          <div><div className="eyebrow" style={{ color: "var(--shi)" }}>What it does not show yet</div><h2 className="h2">Open limits, in plain view</h2></div>
          <p className="muted" style={{ fontSize: 15, maxWidth: 480, margin: 0 }}>These stay on the page that concerns them. None is hidden to make the demo look finished.</p>
        </div>
        <div className="grid" style={{ gridTemplateColumns: "repeat(auto-fit, minmax(min(380px, 100%), 1fr))", gap: 12 }}>
          {LIMITS.map((l) => (
            <a key={l.t} href={l.href} className="card tight lift" style={{ display: "flex", gap: 14, alignItems: "start", textDecoration: "none", color: "var(--ink)" }}>
              <Chip kind="bad">OPEN</Chip>
              <div style={{ minWidth: 0 }}>
                <div style={{ fontSize: 15, fontWeight: 600, letterSpacing: "-.2px" }}>{l.t}</div>
                <div className="muted" style={{ fontSize: 13.5, marginTop: 4 }}>{l.d}</div>
              </div>
            </a>
          ))}
        </div>
      </section>

      {/* way in */}
      <section className="section" style={{ marginTop: 80 }}>
        <div className="eyebrow">The way in</div>
        <h2 className="h2" style={{ marginBottom: 20 }}>Where to go next</h2>
        <div className="grid" style={{ gridTemplateColumns: "repeat(auto-fit, minmax(min(240px, 100%), 1fr))", gap: 14 }}>
          {WAY_IN.map((s) => {
            const navy = s.t === "navy";
            const accent = navy ? "#02093a" : tone(s.t as Tone).c;
            return (
              <div key={s.eyebrow} className="lift" style={{ borderRadius: 20, padding: 22, ...(navy ? { background: "#02093a", color: "#fff" } : { background: "var(--card)", border: "1px solid var(--line)", boxShadow: `inset 0 3px 0 ${accent}` }) }}>
                <div className="mono" style={{ fontSize: 11, fontWeight: 600, letterSpacing: ".06em", color: navy ? "#ffd27a" : tone(s.t as Tone).i }}>{s.eyebrow}</div>
                <a href={s.href} style={{ display: "block", fontSize: 22, fontWeight: 700, letterSpacing: "-.5px", marginTop: 8, textDecoration: "none", color: navy ? "#fff" : "var(--ink)" }}>{s.title}</a>
                <p style={{ fontSize: 14, lineHeight: 1.5, margin: "6px 0 0", color: navy ? "rgba(255,255,255,.82)" : "var(--ink2)" }}>{s.body}</p>
                <div className="stack" style={{ gap: 6, marginTop: 14, paddingTop: 12, borderTop: `1px solid ${navy ? "rgba(255,255,255,.18)" : "var(--line)"}` }}>
                  {s.links.map(([l, h]) => <a key={h + l} href={h} style={{ display: "flex", alignItems: "center", justifyContent: "space-between", gap: 8, fontSize: 13.5, fontWeight: 600, textDecoration: "none", padding: "4px 0", color: navy ? "#fff" : "var(--blue)" }}>{l}<Arrow s={13} /></a>)}
                </div>
              </div>
            );
          })}
        </div>
      </section>

      <footer className="row small muted" style={{ marginTop: 80, paddingTop: 24, borderTop: "1px solid var(--line)", gap: "12px 24px" }}>
        <span>Counts are read live from the repository: {stats ? `${stats.total} blocks` : "blocks"}, {stories.data ? `${stories.data.length} stories` : "stories"}, {runs.data ? `${runs.data.length} saved runs (${savedStories} stories)` : "saved runs"}.</span>
        <span>Pass and fail come only from saved run bundles. Emulated, not real hardware. <a href="#/data">See the data format</a>.</span>
      </footer>
    </div>
  );
}

const pill = (t: Tone): CSSProperties => ({ fontSize: 12.5, padding: "6px 10px", borderRadius: 9999, background: tone(t).t, color: tone(t).i, fontWeight: 600 });
const phaseChip = (s: string): CSSProperties => s === "closed" ? { background: "var(--okT)", color: "var(--okI)" } : s === "open" ? { background: "var(--blueT)", color: "var(--blue)" } : s === "reading done" ? { background: "var(--muteT)", color: "var(--muteI)" } : { background: "var(--warnT)", color: "var(--warnI)" };

function ProofRow({ v, children }: { v: string; children: ReactNode }) {
  return <div className="row" style={{ alignItems: "baseline", gap: 12, flexWrap: "nowrap" }}><span style={{ fontSize: 26, fontWeight: 700, letterSpacing: "-.8px", minWidth: 72 }}>{v}</span><span className="small muted">{children}</span></div>;
}

/** Built/prototype ring; the arcs draw in. */
function Donut({ built, proto, stories }: { built: number; proto: number; stories?: number }) {
  const C = 2 * Math.PI * 54, total = built + proto || 1, a = (built / total) * C, b = (proto / total) * C;
  return (
    <div className="row" style={{ gap: 20, marginTop: 18, flexWrap: "nowrap" }}>
      <div style={{ position: "relative", width: 140, height: 140, flex: "none" }}>
        <svg viewBox="0 0 140 140" width="140" height="140" role="img" aria-label={`${total} blocks: ${built} built, ${proto} prototype`}>
          <style>{`@keyframes ovd{from{stroke-dashoffset:var(--o0)}}`}</style>
          <circle cx="70" cy="70" r="54" fill="none" stroke="var(--muteT)" strokeWidth="18" />
          <circle cx="70" cy="70" r="54" fill="none" stroke="var(--ok)" strokeWidth="18" strokeDasharray={`${a} ${C}`} transform="rotate(-90 70 70)" style={{ ["--o0" as string]: `${a}`, animation: "ovd 1s cubic-bezier(.2,.8,.2,1) both" }} />
          <circle cx="70" cy="70" r="54" fill="none" stroke="var(--warn)" strokeWidth="18" strokeDasharray={`${b} ${C}`} strokeDashoffset={-a} transform="rotate(-90 70 70)" />
        </svg>
        <div style={{ position: "absolute", inset: 0, display: "flex", flexDirection: "column", alignItems: "center", justifyContent: "center" }}><span style={{ fontSize: 30, fontWeight: 700, letterSpacing: "-1px" }}><CountUp to={total} /></span><span style={{ fontSize: 11.5, color: "var(--ink2)" }}>blocks</span></div>
      </div>
      <div className="stack" style={{ gap: 10, fontSize: 13.5 }}>
        <span className="row" style={{ gap: 8, flexWrap: "nowrap" }}><span style={{ width: 10, height: 10, borderRadius: 3, background: "var(--ok)" }} />Built <b className="mono" style={{ marginLeft: "auto", paddingLeft: 12 }}>{built}</b></span>
        <span className="row" style={{ gap: 8, flexWrap: "nowrap" }}><span style={{ width: 10, height: 10, borderRadius: 3, background: "var(--warn)" }} />Prototype <b className="mono" style={{ marginLeft: "auto", paddingLeft: 12 }}>{proto}</b></span>
        <span style={{ fontSize: 11.5, color: "var(--ink2)", lineHeight: 1.4, maxWidth: 160 }}>{stories != null ? `${stories} stories are built from them. ` : ""}Status read from each block's manifest.</span>
      </div>
    </div>
  );
}

function PlaneBars({ per }: { per: Record<string, { built: number; proto: number }> }) {
  const bars = [...PLANES.map((p) => ({ k: p.id, short: p.short, c: `var(--${p.t})`, t: `var(--${p.t}T)` })), { k: "shared", short: "Shared", c: "var(--ink2)", t: "var(--muteT)" }];
  const max = Math.max(1, ...bars.map((b) => (per[b.k]?.built ?? 0) + (per[b.k]?.proto ?? 0)));
  const H = 120;
  return (
    <>
      <div style={{ display: "flex", alignItems: "end", gap: 10, height: 150, marginTop: 18, paddingBottom: 2, borderBottom: "1px solid var(--line)" }}>
        {bars.map((b, i) => {
          const v = per[b.k] ?? { built: 0, proto: 0 };
          return (
            <div key={b.k} style={{ flex: 1, display: "flex", flexDirection: "column", alignItems: "center", justifyContent: "end", height: "100%" }} title={`${b.short}: ${v.built} built, ${v.proto} prototype`}>
              <span className="mono" style={{ fontSize: 12, fontWeight: 600, marginBottom: 6 }}>{v.built + v.proto}</span>
              {v.proto > 0 && <span className="growy" style={{ display: "block", width: "100%", maxWidth: 34, height: (v.proto / max) * H, borderRadius: "8px 8px 0 0", background: b.t, boxShadow: `inset 0 0 0 1.5px ${b.c}`, animationDelay: `${i * 0.06}s` }} />}
              {v.built > 0 && <span className="growy" style={{ display: "block", width: "100%", maxWidth: 34, height: (v.built / max) * H, borderRadius: v.proto ? "0 0 3px 3px" : "8px 8px 3px 3px", background: b.c, animationDelay: `${i * 0.06}s` }} />}
            </div>
          );
        })}
      </div>
      <div style={{ display: "flex", gap: 10, marginTop: 8 }}>{bars.map((b) => <span key={b.k} style={{ flex: 1, textAlign: "center", fontSize: 11, color: "var(--ink2)" }}>{b.short}</span>)}</div>
    </>
  );
}
