/** Compare.tsx — "Forged part": the same story and the same forged part on two builds, before and after, from two saved runs.
 *  Plain English: without trust anchors the BMC never asks the part who it is and lets it in; with Sentinel it demands proof and refuses it.
 *  Links: stories/forged-part-refused.yaml, docs/adr/0054-console-from-canvas.md */
import { useEffect, useMemo, useRef, useState } from "react";
import { api } from "../api";
import type { TraceEvent } from "../types";
import { useData } from "../ui/useData";
import { Bar, Chip, Empty, ErrorBox, PageHead, Section, Skeleton, Source, Stat } from "../ui/kit";

const STORY = "forged-part-refused";
const isUnfixed = (ev: TraceEvent[]) => ev.some((e) => e.title_plain.startsWith("The BMC has NO provisioned trust anchors"));

/** Without ids: the newest saved runs of the story, sorted into fixed / unfixed by what their own trace says
 *  ("The BMC has NO provisioned trust anchors" can only come from the unfixed build). */
async function pair(fixedRun?: string, unfixedRun?: string) {
  const out: { fixed?: { id: string; ev: TraceEvent[] }; unfixed?: { id: string; ev: TraceEvent[] } } = {};
  const ids = fixedRun || unfixedRun ? [fixedRun, unfixedRun].filter(Boolean) as string[]
    : (await api.runs()).filter((r) => r.story === STORY).slice(0, 6).map((r) => r.run_id);
  for (const id of ids) {
    const t = await api.trace(id).catch(() => null);
    if (!t) continue;
    const k = id === unfixedRun || (!unfixedRun && isUnfixed(t.events)) ? "unfixed" : "fixed";
    if (!out[k]) out[k] = { id, ev: t.events };
  }
  return out;
}

type Side = { t: string; plain: string; eng: string; chip: string; k: "ok" | "bad" | "mute"; ms?: number };
const find = (ev: TraceEvent[], re: RegExp) => ev.find((e) => re.test(e.title_plain) && e.source.probe !== "orchestrator");
const asked = (ev: TraceEvent[], names: string[]) => names.map((n) => find(ev, new RegExp(`^The BMC asks the device: ${n}$`))).filter((e): e is TraceEvent => !!e);
const secs = (ms?: number) => (ms == null ? "" : `${(ms / 1000).toFixed(1)} s`);

/** One row of the paired step-through, built from each trace: present → what it said, absent → "never asked". */
function side(ev: TraceEvent[], row: number): Side {
  const answer = (q: TraceEvent) => ev.find((e) => e.seq > q.seq && e.source.probe === "wire" && e.title_plain.startsWith("The device answers"));
  const wire = (names: string[], plain: string, never: string): Side => {
    const qs = asked(ev, names);
    if (!qs.length) return { t: never, plain: "No identity protocol message is sent.", eng: "0 SPDM messages", chip: "SKIPPED", k: "mute" };
    const eng = qs.map((q) => { const a = answer(q); return `${q.result}${a ? ` → ${a.result}` : ""}`; }).join("; ");
    return { t: names.join(" and "), plain, eng, chip: "WIRE", k: "ok", ms: qs[0].t_ms };
  };
  switch (row) {
    case 0: {
      const e = find(ev, /provisioned trust/);
      if (!e) return { t: "Trust anchors not read", plain: "", eng: "", chip: "NONE", k: "mute" };
      const none = e.title_plain.includes("NO provisioned");
      return { t: e.title_plain, plain: e.result, eng: e.detail_eng ?? "", chip: none ? "NO ANCHORS" : "OK", k: none ? "bad" : "ok", ms: e.t_ms };
    }
    case 1: {
      const c = ev.filter((e) => e.source.probe === "wire" && /MCTP control message/.test(e.result ?? ""));
      return { t: "The BMC finds the part on the serial lane", plain: "Short control messages: the part is reachable.", eng: `${c.length} MCTP control messages (${c.map((e) => e.result.split("-")[0]).join(", ")} bytes)`, chip: c.length ? "OK" : "NONE", k: c.length ? "ok" : "mute", ms: c[0]?.t_ms };
    }
    case 2: return wire(["GET_VERSION", "GET_CAPABILITIES"], "The BMC and the part agree on how to talk.", "Never asked which version it speaks");
    case 3: return wire(["NEGOTIATE_ALGORITHMS"], "They pick the hash and signature methods.", "Never agreed on algorithms");
    case 4: return wire(["GET_DIGESTS", "GET_CERTIFICATE"], "The part shows its certificate. It looks fine: it was copied from a real part.", "Never looked at the certificate");
    case 5: return wire(["CHALLENGE"], "Sign this fresh number: only the holder of the real private key can.", "Never asked it to sign anything");
    case 6: {
      const v = ev.find((e) => e.kind === "decision" && e.title_plain.startsWith("BMC verdict on"));
      if (!v) return { t: "No verdict at all", plain: "Nothing checks the part, so there is nothing to refuse.", eng: "no verdict event in the trace", chip: "NO CHECK", k: "bad" };
      const word = v.title_plain.split(": ").pop() ?? "";
      return { t: v.title_plain, plain: v.result, eng: v.detail_eng ?? "", chip: word, k: "ok", ms: v.t_ms };
    }
    default: {
      const d = [...ev].reverse().find((e) => e.kind === "decision" && e.plane === "trust" && /device\.use/.test(e.title_plain));
      if (!d) return { t: "device.use not asked", plain: "", eng: "", chip: "NONE", k: "mute" };
      const allow = / ALLOW$/.test(d.title_plain);
      return { t: d.title_plain, plain: d.result, eng: d.detail_eng ?? "", chip: allow ? "ALLOW" : "DENY", k: allow ? "bad" : "ok", ms: d.t_ms };
    }
  }
}
const ROWS = 8, BUG_ROW = 6;

function SideCard({ s, eng, bug, before }: { s: Side; eng: boolean; bug: boolean; before: boolean }) {
  const bg = bug ? (before ? "var(--badT)" : "var(--okT)") : "var(--card)";
  const border = bug ? `1.5px solid ${before ? "var(--bad)" : "var(--ok)"}` : s.k === "bad" ? "1px solid var(--bad)" : "1px solid var(--line)";
  return (
    <div className="pop" style={{ padding: "14px 16px", borderRadius: 16, background: bg, border, borderStyle: s.k === "mute" && !bug ? "dashed" : undefined, opacity: s.k === "mute" && !bug ? 0.7 : 1, minWidth: 0 }}>
      <div className="row" style={{ justifyContent: "space-between", gap: 8, flexWrap: "nowrap" }}>
        <Chip kind={s.k === "ok" ? "ok" : s.k === "bad" ? "bad" : undefined}>{s.chip}</Chip>
        <span className="mono faint tiny">{secs(s.ms)}</span>
      </div>
      <div style={{ fontWeight: 600, marginTop: 8, overflowWrap: "anywhere" }}>{s.t}</div>
      {(eng ? s.eng : s.plain) && <div className={`small muted ${eng ? "mono" : ""}`} style={{ marginTop: 4, overflowWrap: "anywhere", fontSize: eng ? 11.5 : undefined }}>{eng ? s.eng : s.plain}</div>}
    </div>
  );
}

export default function Compare({ fixedRun, unfixedRun }: { fixedRun?: string; unfixedRun?: string }) {
  const { data: p, error } = useData(`compare:${fixedRun ?? ""}:${unfixedRun ?? ""}`, () => pair(fixedRun, unfixedRun));
  const [eng, setEng] = useState(false);
  const [step, setStep] = useState(ROWS);
  const [playing, setPlaying] = useState(false);
  const timer = useRef<number | undefined>(undefined);
  useEffect(() => () => window.clearInterval(timer.current), []);
  const play = () => {
    window.clearInterval(timer.current); setPlaying(true); setStep(1);
    timer.current = window.setInterval(() => setStep((s) => { if (s + 1 >= ROWS) { window.clearInterval(timer.current); setPlaying(false); return ROWS; } return s + 1; }), 1300);
  };
  const rows = useMemo(() => p?.fixed && p?.unfixed ? Array.from({ length: ROWS }, (_, i) => ({ b: side(p.unfixed!.ev, i), a: side(p.fixed!.ev, i) })) : [], [p]);
  const outcome = (ev: TraceEvent[]) => { const d = [...ev].reverse().find((e) => e.kind === "decision" && e.plane === "trust"); return d ? `${d.title_plain} — ${d.result}` : "no decision was made (the build never judged the device)"; };
  const counts = useMemo(() => {
    if (!p?.fixed || !p?.unfixed) return [];
    const c = (ev: TraceEvent[]) => ({
      anchors: Number((find(ev, /provisioned trust/)?.result ?? "").match(/^(\d+)/)?.[1] ?? 0),
      spdm: ev.filter((e) => e.source.probe === "wire" && e.plane === "trust").length,
      mctp: ev.filter((e) => e.source.probe === "wire" && /MCTP control message/.test(e.result ?? "")).length,
    });
    const b = c(p.unfixed.ev), a = c(p.fixed.ev);
    return [{ label: "Trust anchors", b: b.anchors, a: a.anchors }, { label: "SPDM identity messages", b: b.spdm, a: a.spdm }, { label: "MCTP control messages", b: b.mctp, a: a.mctp }];
  }, [p]);
  const tamper = p?.fixed?.ev.filter((e) => e.block_id === "core/ledger-verify" && e.source.probe !== "orchestrator") ?? [];
  const verdictLag = (() => { const ev = p?.fixed?.ev; if (!ev) return null; const ch = find(ev, /^The device answers: CHALLENGE_AUTH$/); const v = ev.find((e) => e.title_plain.startsWith("BMC verdict on")); return ch && v ? ((v.t_ms - ch.t_ms) / 1000).toFixed(1) : null; })();
  const missing = p && (!p.fixed || !p.unfixed);

  return (
    <div className="page">
      <PageHead eyebrow="Trust · forged part" eyebrowTone="tru" title="A part with a copied certificate. Before and" highlight="after" hl="tru" after="."
        lede="The same story, the same forged part, two builds of the BMC software. Before: the open-source chain as it stood before identity checking, with no trust anchors. After: Sentinel's build. Every row below is a recorded event from one of the two saved runs.">
        <div className="row" style={{ marginTop: 16 }}><Chip kind="built">built</Chip><Chip kind="emu">EMULATED</Chip></div>
      </PageHead>

      {error ? <div className="section first"><ErrorBox error={error} /></div> : !p ? (
        <div className="grid g2 section first"><Skeleton h={180} r={20} /><Skeleton h={180} r={20} /></div>
      ) : missing ? (
        <div className="section first"><Empty testid="compare-missing">Needs one saved run of the forged-part story on each build. This copy has {p.fixed ? "only the fixed build" : p.unfixed ? "only the unfixed build" : "neither"}.</Empty></div>
      ) : (<>
        <section className="grid g2 section first">
          <div className="card rise" data-testid="compare-unfixed" style={{ boxShadow: "inset 0 3px 0 var(--bad)" }}>
            <div className="eyebrow" style={{ color: "var(--badI)" }}>Before · no identity check</div>
            <div className="mono faint small" style={{ marginTop: 4, overflowWrap: "anywhere" }}>Unfixed build · {p.unfixed!.id}</div>
            <p data-testid="compare-outcome" style={{ fontSize: 20, fontWeight: 700, letterSpacing: "-.4px", margin: "12px 0 6px" }}>{outcome(p.unfixed!.ev)}</p>
            <p className="small muted" style={{ margin: 0 }}>{rows[0]?.b.t}. Nobody asked who the part is: the "allow" is the absence of a check, not a decision about this part.</p>
          </div>
          <div className="card rise d1" data-testid="compare-fixed" style={{ boxShadow: "inset 0 3px 0 var(--ok)" }}>
            <div className="eyebrow" style={{ color: "var(--okI)" }}>After · Sentinel build</div>
            <div className="mono faint small" style={{ marginTop: 4, overflowWrap: "anywhere" }}>Fixed build · {p.fixed!.id}</div>
            <p data-testid="compare-outcome" style={{ fontSize: 20, fontWeight: 700, letterSpacing: "-.4px", margin: "12px 0 6px" }}>{outcome(p.fixed!.ev)}</p>
            <p className="small muted" style={{ margin: 0 }}>{rows[BUG_ROW]?.a.t}{verdictLag ? `, ${verdictLag} s after the last challenge answer` : ""}. The part could not prove who it is, so it is quarantined.</p>
          </div>
        </section>

        <Section eyebrow="Step through" eyebrowTone="tru" title="Both runs, side by side"
          right={<div className="row">
            <div className="seg" role="group" aria-label="Detail level"><button type="button" aria-pressed={!eng} onClick={() => setEng(false)}>Plain</button><button type="button" aria-pressed={eng} onClick={() => setEng(true)}>Engineering</button></div>
            <button type="button" className="btn primary sm" onClick={play} disabled={playing}>{playing ? <><span className="spinner" style={{ borderTopColor: "#fff" }} />Playing</> : "Step through both runs together"}</button>
            {step < ROWS && !playing && <button type="button" className="btn sm" onClick={() => setStep(ROWS)}>Show all</button>}
          </div>}>
          <div className="card" style={{ padding: 0, overflow: "hidden" }}>
            <div style={{ display: "grid", gridTemplateColumns: "minmax(0,1fr) 44px minmax(0,1fr)", gap: 12, padding: "12px 18px", borderBottom: "1px solid var(--line)" }} className="mono tiny faint">
              <span>BEFORE: NO TRUST ANCHORS</span><span style={{ textAlign: "center" }}>STEP</span><span>AFTER: SENTINEL BUILD</span>
            </div>
            <div style={{ padding: "14px 18px", display: "grid", gap: 12 }}>
              {rows.slice(0, step).map((r, i) => (
                <div key={i}>
                  <div style={{ display: "grid", gridTemplateColumns: "minmax(0,1fr) 44px minmax(0,1fr)", gap: 12, alignItems: "stretch" }}>
                    <SideCard s={r.b} eng={eng} bug={i === BUG_ROW} before />
                    <div style={{ display: "grid", placeItems: "center" }}><span className="mono" style={{ width: 30, height: 30, borderRadius: 999, display: "grid", placeItems: "center", background: i === BUG_ROW ? "var(--bad)" : "var(--muteT)", color: i === BUG_ROW ? "#fff" : "var(--ink2)", fontSize: 12, fontWeight: 600 }}>{i + 1}</span></div>
                    <SideCard s={r.a} eng={eng} bug={i === BUG_ROW} before={false} />
                  </div>
                  {i === BUG_ROW && (
                    <div className="grid g2 fade" style={{ marginTop: 10, gap: 12 }}>
                      <div className="small" style={{ padding: "10px 14px", borderRadius: 12, background: "var(--badT)", color: "var(--badI)" }}><b>Why this is dangerous.</b> The copied certificate is never even looked at. A part that cannot prove who it is gets used like any other.</div>
                      <div className="small" style={{ padding: "10px 14px", borderRadius: 12, background: "var(--okT)", color: "var(--okI)" }}><b>What happens now.</b> The BMC demands proof, the part cannot sign the fresh challenge with a trusted key, and it is quarantined before anyone can use or update it.</div>
                    </div>
                  )}
                </div>
              ))}
              <div className="tiny faint" aria-live="polite">step {Math.min(step, ROWS)} of {ROWS}</div>
            </div>
          </div>
        </Section>

        <Section eyebrow="How it works" eyebrowTone="tru" title="The chain the check crosses">
          <div className="grid g260">
            {[["Who asks", "spdmd on the BMC, over MCTP message type 5 on the serial lane, against DMTF's spdm_responder_emu."],
              ["Who decides", "The Safety Coordinator, rule attest-identity-failed: identity failed, so the part is quarantined."],
              ["Who enforces", "Rule quarantine-blocks-use answers device.use with DENY; the decision is written to the evidence ledger."]].map(([h, t], i) => (
              <div key={h} className={`card lift rise d${i + 1}`}><div className="eyebrow" style={{ color: "var(--truI)" }}>{h}</div><p className="small muted" style={{ margin: "8px 0 0" }}>{t}</p></div>))}
          </div>
        </Section>

        <section className="grid g2 section">
          <div className="card">
            <div className="row" style={{ justifyContent: "space-between" }}><h3 className="h3">Counted in the two saved runs</h3><Chip kind="ok">REAL</Chip></div>
            <p className="small faint" style={{ margin: "4px 0 14px" }}>Events from the two trace files, not estimates.</p>
            <div className="stack" style={{ gap: 14 }}>
              {counts.map((c) => { const max = Math.max(1, c.a, c.b); return (
                <div key={c.label}>
                  <div className="small" style={{ fontWeight: 600, marginBottom: 6 }}>{c.label}</div>
                  <div className="row small" style={{ flexWrap: "nowrap", gap: 10 }}><span className="faint" style={{ width: 50 }}>Before</span><div style={{ flex: 1 }}><Bar pct={(c.b / max) * 100} t="bad" /></div><span className="mono" style={{ width: 24, textAlign: "right" }}>{c.b}</span></div>
                  <div className="row small" style={{ flexWrap: "nowrap", gap: 10, marginTop: 4 }}><span className="faint" style={{ width: 50 }}>After</span><div style={{ flex: 1 }}><Bar pct={(c.a / max) * 100} t="ok" /></div><span className="mono" style={{ width: 24, textAlign: "right" }}>{c.a}</span></div>
                </div>); })}
            </div>
          </div>
          <div className="stack">
            <Stat value={tamper.length ? "caught" : "not run"} label="Also in the fixed run: tampering with the ledger" t="ok"
              sub={tamper.map((e) => e.result).join(" · ") || "no ledger check in this run"} />
            <div className="card">
              <div className="row" style={{ justifyContent: "space-between" }}><h3 className="h3">What this does not show</h3><Chip>limits</Chip></div>
              <ul className="small muted" style={{ margin: "10px 0 0", paddingLeft: 18 }}>
                <li>Test certificates only (a DMTF sample CA); the device is an emulator.</li>
                <li>The "before" ALLOW is the absence of a check, not a decision about this part.</li>
                <li>Emulated BMC (QEMU), not real hardware.</li>
              </ul>
            </div>
          </div>
        </section>
        <div className="row section" style={{ marginTop: 32 }}>
          <a className="btn primary" href={`#/run/replay/${p.fixed!.id}`}>Replay the fixed run in the Journey player</a>
          <a className="btn" href={`#/evidence/${p.fixed!.id}`}>Open its evidence ledger</a>
        </div>
        <Source>saved runs {p.fixed!.id} (fixed) and {p.unfixed!.id} (unfixed), story forged-part-refused.yaml. Emulator, not real hardware.</Source>
      </>)}
    </div>
  );
}
