/** Future.tsx — the "Next" screen: hitless-update research, measured dark times, open items and their order.
 *  Plain English: what comes after the prototype, and what is honestly still not done.
 *  Links: src/content/future.ts, design canvas board Future, docs/adr/0054-console-from-canvas.md */
import { Bar, Chip, Dot, PageHead, Section, Source, tone } from "../ui/kit";
import { FINDINGS, IDEAS, MEASURES, OPEN, SOURCE, STAGES, STATE_LABEL, STEPS, THIN, WHY_NOT, type State } from "../content/future";

const stateKind = (s: State) => (s === "shown" ? "ok" : s === "partly" ? "warn" : s === "no" ? "bad" : "emu") as "ok" | "warn" | "bad" | "emu";

export default function Future() {
  return (
    <div className="page">
      <PageHead eyebrow="Next · future work" title="What comes" highlight="after" hl="lif" after="the prototype"
        lede="Two things on one page: what the research on updating without interruption found, and the work still open before this can leave the emulator. Nothing here is claimed as done unless it says built." />

      <div className="grid g220 rise d1" style={{ marginTop: 28 }}>
        {[["PART 1", "Hitless update research", "Done in the emulator (P07h R1 to R4): ranking, experiments, verdicts and a manager brief.", "#hitless", "lif"],
          ["PART 2", "Open items of the prototype", "Eight things not done yet, each with where it stands today.", "#open", "shi"],
          ["PART 3", "The order to do them in", "From the manager demo to real hardware and upstream.", "#steps", "blue"]].map(([k, t, b, h, c]) => (
          <a key={k} className="card lift" href={h} onClick={(e) => { e.preventDefault(); document.getElementById(h.slice(1))?.scrollIntoView({ behavior: "smooth" }); }}
             style={{ textDecoration: "none", color: "var(--ink)" }}>
            <div className="mono" style={{ fontWeight: 600, letterSpacing: ".06em", color: tone(c as never).i }}>{k}</div>
            <div style={{ fontSize: 19, fontWeight: 700, letterSpacing: "-.3px", marginTop: 6 }}>{t}</div>
            <div className="small muted" style={{ marginTop: 4 }}>{b}</div>
          </a>
        ))}
      </div>

      <Section id="hitless" eyebrow="Part 1 · hitless update research (P07h)" eyebrowTone="lif" title="Can a part take new firmware with no interruption?"
        right={<Chip kind="emu">R1 to R4 done · emulated, not real hardware</Chip>}
        lede="Interruption has four meanings, and a hitless claim must say which one is zero: the part stops doing its job, the BMC cannot talk to it, nobody watches fans and leaks, or the host sees a device change. The reading covered public specs, upstream code and published research.">
        <div className="grid">
          {FINDINGS.map((f, i) => (
            <div key={f.title} className={`card rise d${i + 1}`}>
              <div className="row" style={{ gap: 8 }}><Dot t={f.t} /><h3 className="h3">{f.title}</h3></div>
              <ul className="small muted" style={{ margin: "12px 0 0", paddingLeft: 18, lineHeight: 1.6 }}>{f.items.map((x) => <li key={x}>{x}</li>)}</ul>
              <div className="tiny faint" style={{ marginTop: 12, fontSize: 13 }}>{f.foot}</div>
              {f.warn && <div className="errbox" style={{ marginTop: 14, fontWeight: 600, fontSize: 13.5 }}>{f.warn}</div>}
            </div>
          ))}
        </div>

        <div style={{ marginTop: 40 }}>
          <div className="eyebrow" style={{ color: "var(--lifI)" }}>What we measured so far</div>
          <h3 style={{ fontSize: 24, letterSpacing: "-.6px", margin: "6px 0 0" }}>Dark time, measured the same way every time</h3>
          <p className="small muted" style={{ margin: "8px 0 18px", maxWidth: 900, fontSize: 14.5 }}>Dark time = last good answer before the event to the first good answer after it, polled every 0.5 s (ADR 0032). All emulated on a laptop: the ratios mean something, the absolute seconds are not hardware numbers.</p>
          <div className="grid" data-testid="future-measures">
            {MEASURES.map((m) => (
              <div key={m.tag} className="card lift">
                <div className="row" style={{ justifyContent: "space-between", gap: 8 }}><span className="mono faint" style={{ fontSize: 10.5, fontWeight: 600, letterSpacing: ".06em" }}>{m.tag}</span><Chip kind={stateKind(m.state)}>{STATE_LABEL[m.state]}</Chip></div>
                <div style={{ fontSize: 16, fontWeight: 700, marginTop: 8 }}>{m.title}</div>
                <div className="stack" style={{ gap: 10, marginTop: 14 }}>
                  {[m.a, m.b].map(([l, v, p, t]) => (
                    <div key={l}><div className="row small" style={{ justifyContent: "space-between", flexWrap: "nowrap" }}><span className="muted">{l}</span><b style={{ whiteSpace: "nowrap" }}>{v}</b></div><div style={{ marginTop: 5 }}><Bar pct={p} t={t} /></div></div>
                  ))}
                </div>
                <div className="small muted" style={{ marginTop: 12 }}>{m.note}</div>
                <div className="tiny faint" style={{ marginTop: 8 }}>Source: {m.source}</div>
              </div>
            ))}
          </div>
          <div className="grid" style={{ marginTop: 16 }}>
            <div className="card"><h3 className="h3" style={{ fontSize: 16 }}>Why a real BMC update is not hitless today</h3><ul className="small muted" style={{ margin: "10px 0 0", paddingLeft: 18, lineHeight: 1.6 }}>{WHY_NOT.map((x) => <li key={x}>{x}</li>)}</ul></div>
            <div className="card"><h3 className="h3" style={{ fontSize: 16 }}>Where the information is thin</h3><ul className="small muted" style={{ margin: "10px 0 0", paddingLeft: 18, lineHeight: 1.6 }}>{THIN.map((x) => <li key={x}>{x}</li>)}</ul></div>
          </div>
        </div>

        <div className="card" style={{ marginTop: 40, padding: 0, overflow: "hidden" }}>
          <div className="row" style={{ justifyContent: "space-between", padding: "18px 22px 10px" }}>
            <h3 className="h3">The 13 ideas and what we already show</h3>
            <div className="row" style={{ gap: 6 }}>{(["shown", "partly", "none", "no"] as State[]).map((s) => <Chip key={s} kind={stateKind(s)}>{STATE_LABEL[s]}</Chip>)}</div>
          </div>
          <div className="scrollx">
            <table style={{ minWidth: 760 }}>
              <thead><tr><th style={{ width: 56 }}>ID</th><th>Idea</th><th>What the reading says</th><th style={{ width: 190 }}>In Sentinel</th></tr></thead>
              <tbody>{IDEAS.map(([id, idea, says, st, where]) => (
                <tr key={id}><td className="mono" style={{ fontWeight: 600 }}>{id}</td><td style={{ fontWeight: 600 }}>{idea}</td><td className="muted">{says}</td>
                  <td><Chip kind={stateKind(st)}>{STATE_LABEL[st]}</Chip>{where && <div className="tiny faint" style={{ marginTop: 4 }}>{where}</div>}</td></tr>
              ))}</tbody>
            </table>
          </div>
        </div>

        <div className="grid g220" style={{ marginTop: 16 }}>
          {STAGES.map((s) => (
            <div key={s.id} className="card tight">
              <div className="row" style={{ justifyContent: "space-between" }}><span className="mono" style={{ fontWeight: 600 }}>{s.id}</span><Chip kind={s.k}>{s.state}</Chip></div>
              <div style={{ fontSize: 15, fontWeight: 600, marginTop: 8 }}>{s.title}</div>
              <div className="small muted" style={{ marginTop: 4 }}>{s.body}</div>
              <div className="tiny faint" style={{ marginTop: 8 }}>{s.cost}</div>
            </div>
          ))}
        </div>
      </Section>

      <Section id="open" eyebrow="Part 2 · open items of the prototype" eyebrowTone="shi" title="What is not done yet" lede="Each item says where it stands today. The same limits are shown on the page they concern.">
        <div className="grid" data-testid="future-open">
          {OPEN.map((o) => (
            <div key={o.title} className="card lift stack" style={{ gap: 8 }}>
              <div className="row" style={{ justifyContent: "space-between", alignItems: "flex-start" }}>
                <span className="row" style={{ gap: 8 }}><Dot t={o.t} /><span className="mono faint" style={{ fontSize: 10.5, fontWeight: 600, letterSpacing: ".06em" }}>{o.plane}</span></span>
                <Chip kind={o.k}>{o.state}</Chip>
              </div>
              <h3 className="h3">{o.title}</h3>
              <div className="small muted">{o.now}</div>
              <div className="small" style={{ paddingTop: 8, borderTop: "1px solid var(--line)" }}><b>Next: </b><span className="muted">{o.next}</span></div>
              <a href={o.href} className="small" style={{ fontWeight: 600, textDecoration: "none" }}>{o.link} →</a>
            </div>
          ))}
        </div>
      </Section>

      <Section id="steps" eyebrow="Part 3 · the order" title="From this demo to a real thing">
        <div style={{ position: "relative" }}>
          <div className="grow" style={{ position: "absolute", left: 0, right: 0, top: 19, height: 3, borderRadius: 9999, background: "linear-gradient(90deg, var(--lif), var(--blue), var(--tru))" }} />
          <div className="grid g220" style={{ position: "relative" }}>
            {STEPS.map((s) => (
              <div key={s.n}>
                <div className="pop" style={{ width: 40, height: 40, borderRadius: 9999, display: "flex", alignItems: "center", justifyContent: "center", fontWeight: 700, background: "var(--card)", border: `2px solid ${tone(s.t).c}`, boxShadow: "var(--sh)" }}>{s.n}</div>
                <div style={{ fontSize: 15, fontWeight: 700, marginTop: 12 }}>{s.title}</div>
                <div className="small muted" style={{ marginTop: 4 }}>{s.body}</div>
                <div className="tiny faint" style={{ marginTop: 6 }}>{s.who}</div>
              </div>
            ))}
          </div>
        </div>
      </Section>
      <Source>{SOURCE}. Emulated, not real hardware.</Source>
    </div>
  );
}
