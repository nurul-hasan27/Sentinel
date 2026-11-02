/** StageA.tsx — three Features screens built in P09 Stage A: spare-first BMC update (E39b), TPM-sealed ledger key (E42), hold release by login (E32b).
 *  Plain English: each screen reads a saved run and shows what the emulated BMC did, with the numbers taken from the run itself and its limits stated.
 *  Links: stories/e39b-standby-first-update.yaml, stories/e42-tpm-ledger-key.yaml, stories/e32b-hold-release-redfish.yaml, docs/adr/0046 and 0049, docs/adr/0054-console-from-canvas.md */
import { useMemo, type ReactNode } from "react";
import { api } from "../api";
import type { TraceEvent } from "../types";
import { useData } from "../ui/useData";
import { Chip, ErrorBox, PageHead, Section, Skeleton, Source, Stat, tone, type Tone } from "../ui/kit";
import { REPEATS } from "../content/features";
import StoryRun, { useNewest } from "./StoryRun";

const num = (s: string | undefined, re: RegExp) => { const m = s?.match(re); return m ? m[1] : null; };
const first = (ev: TraceEvent[] | undefined, re: RegExp) => ev?.find((e) => re.test(e.title_plain) && e.source.probe !== "orchestrator");
const all = (ev: TraceEvent[] | undefined, re: RegExp) => ev?.filter((e) => re.test(e.title_plain) && e.source.probe !== "orchestrator") ?? [];
// The pair blocks (scale/failover-check, lifecycle/standby-first-update) record their results under the orchestrator probe, so the E39b numbers are
// matched on their (unique) titles from any probe; the step bookkeeping events never carry these titles.
const firstAny = (ev: TraceEvent[] | undefined, re: RegExp) => ev?.find((e) => re.test(e.title_plain));
const allAny = (ev: TraceEvent[] | undefined, re: RegExp) => ev?.filter((e) => re.test(e.title_plain)) ?? [];

function Limits({ items }: { items: ReactNode[] }) {
  return (
    <div className="card section" style={{ marginTop: 40 }}>
      <div className="row" style={{ justifyContent: "space-between" }}><h3 className="h3">What this does not show</h3><Chip>limits</Chip></div>
      <ul className="small muted" style={{ margin: "10px 0 0", paddingLeft: 18 }}>{items.map((x, i) => <li key={i}>{x}</li>)}</ul>
    </div>
  );
}
function StatsSkeleton({ n = 4 }: { n?: number }) { return <>{Array.from({ length: n }, (_, i) => <Skeleton key={i} h={130} r={20} />)}</>; }
const cell = (t: string, k: Tone | "mute", i: number, outline = false) => (
  <div key={i} className="pop mono" style={{ fontSize: 11, fontWeight: 600, letterSpacing: ".03em", padding: "9px 8px", borderRadius: 10, textAlign: "center", animationDelay: `${0.15 * i}s`, background: tone(k as Tone).t, color: tone(k as Tone).i, border: outline ? `1px solid ${tone(k as Tone).c}` : "1px solid transparent" }}>{t}</div>);

/* ---------------- Spare-first update (E39b) ---------------- */
export function Peer({ run }: { run?: string }) {
  const { data, error } = useNewest("e39b-standby-first-update", run);
  const ev = data && data !== "none" ? data.events : undefined;
  const v = useMemo(() => {
    if (!ev) return null;
    const pair = firstAny(ev, /^The pair is formed/), take = firstAny(ev, /in charge after/);
    const leaks = allAny(ev, /answered the leak report in/), back = allAny(ev, /runs the new image and is back as the waiting partner after/);
    const copy = firstAny(ev, /partner's copy of the ledger has the leak hold/);
    return {
      pair: num(pair?.result, /^([\d.]+) s/), pairCopy: pair?.result.split("; ")[1],
      leak1: num(leaks[0]?.title_plain, /in ([\d.]+) s/), leak2: num(leaks[1]?.title_plain, /in ([\d.]+) s/),
      b2: num(back[0]?.title_plain, /after ([\d.]+) s/), b1: num(back[1]?.title_plain, /after ([\d.]+) s/),
      b2copy: back[0]?.result.split("; ")[1], b1copy: back[1]?.result.split("; ")[1],
      warn: num(take?.title_plain, /warned after ([\d.]+) s/), take: num(take?.title_plain, /in charge after ([\d.]+) s/),
      copyAfter: num(copy?.title_plain, /after ([\d.]+) s/),
      fp: back[0]?.result.split("; ")[0], image: firstAny(ev, /is switched to the new firmware image/)?.result,
    };
  }, [ev]);
  const s = (x: string | null | undefined) => (x ? `${x} s` : "—");
  const moments = v ? [["Pair formed", s(v.pair)], ["Leak at BMC 1", s(v.leak1)], ["BMC 2 updated first", s(v.b2)], ["BMC 1 killed", ""], ["BMC 2 takes over", s(v.take)], ["BMC 1 back, updated", s(v.b1)]] : [];
  const B1: [string, Tone | "mute"][] = [["ACTIVE", "ok"], ["ACTIVE", "ok"], ["ACTIVE", "ok"], ["DOWN", "bad"], ["DOWN", "bad"], ["WAITING · NEW", "lif"]];
  const B2: [string, Tone | "mute"][] = [["WAITING", "mute"], ["WAITING", "mute"], ["WAITING · NEW", "lif"], ["WAITING · NEW", "lif"], ["ACTIVE · NEW", "ok"], ["ACTIVE · NEW", "ok"]];
  const HOLD: [string, Tone | "mute"][] = [["none", "mute"], ["leak-critical", "fac"], ["leak-critical", "fac"], ["leak-critical", "fac"], ["leak-critical", "fac"], ["leak-critical", "fac"]];
  return (
    <div className="page">
      <PageHead eyebrow="Lifecycle · spare-first update" eyebrowTone="lif" title="Update the" highlight="spare" hl="lif" after="first."
        lede="Two emulated BMCs work as a pair. The waiting one is updated first and must hold a checked copy of the evidence ledger before the one in charge goes down. Then the roles swap, and the safety hold is still open on the new BMC after the takeover. A relaunch with another image file stands in for the real BMC update.">
        <div className="row" style={{ marginTop: 16 }}><Chip kind="prototype">prototype</Chip><Chip kind="emu">EMULATED</Chip></div>
      </PageHead>
      <section className="grid g260 section first">
        {!v ? <StatsSkeleton /> : <>
          <Stat t="lif" value={s(v.take)} label="Updated partner in charge" sub={`limit 20 s · thin margin · ${REPEATS.e39b.def}`} />
          <Stat t="sca" value={s(v.b2)} label="BMC 2 on the new image and back as the waiting partner" sub={v.b2copy} />
          <Stat t="fac" value={s(v.leak2)} label="New leak answered by the new active BMC" sub={`before the swap: ${s(v.leak1)}`} />
          <Stat t="mute" value={REPEATS.e39b.hard} label="Hardened image" sub="default image only" />
        </>}
      </section>
      {error ? <div className="section"><ErrorBox error={error} /></div> : null}
      {v && (
        <Section eyebrow="Who is in charge, step by step" eyebrowTone="lif" title="Six moments of the saved run">
          <div className="card scrollx">
            <div style={{ minWidth: 720, display: "grid", gridTemplateColumns: "90px repeat(6, minmax(0,1fr))", gap: 8, alignItems: "center" }}>
              <span />
              {moments.map(([t, val], i) => <div key={i} style={{ textAlign: "center" }}><div className="small" style={{ fontWeight: 600 }}>{t}</div><div className="mono tiny faint">{val || " "}</div></div>)}
              <span className="mono small faint">BMC 1</span>{B1.map(([t, k], i) => cell(t, k as Tone, i, k === "lif"))}
              <span className="mono small faint">BMC 2</span>{B2.map(([t, k], i) => cell(t, k as Tone, i + 6, k === "lif"))}
              <span className="mono small faint">Hold</span>{HOLD.map(([t, k], i) => cell(t, k as Tone, i + 12))}
            </div>
          </div>
        </Section>
      )}
      <section className="grid g2 section">
        <StoryRun story="e39b-standby-first-update" runId={run} title="Recorded steps (E39b)" testid="peer-run" limit={12}
          keep={/pair is formed|answered the leak report|partner's copy|switched to the new firmware image|runs the new image|: kill$|in charge after|open holds are/} />
        <div className="stack">
          <div className="card">
            <h3 className="h3">Image fingerprint, old to new</h3>
            {v ? <p className="mono" style={{ fontSize: 15, margin: "12px 0 6px" }}>{v.fp ?? "—"}</p> : <Skeleton h={22} style={{ marginTop: 12 }} />}
            <p className="small muted" style={{ margin: 0 }}>VERSION_ID is "none" on all our images, so the checksum prefix tells them apart.{v?.image ? ` New image: ${v.image}.` : ""}</p>
          </div>
          <div className="card">
            <h3 className="h3">The ledger copy</h3>
            <p className="small muted" style={{ margin: "8px 0 0" }}>{v ? `Pair formed with ${v.pairCopy ?? "a ledger copy"}; the leak hold reached the partner's copy after ${s(v.copyAfter)}; BMC 2 rejoined with ${v.b2copy ?? "—"}, BMC 1 with ${v.b1copy ?? "—"}.` : "…"}</p>
          </div>
        </div>
      </section>
      <PeerRuns />
      <Limits items={["A relaunch with another image file stands in for a BMC update. The real procedure (upload, signature check, dual flash) is not used.",
        "\"No event lost\" and \"hold open the whole time\" are not asserted (DEVIATIONS 17).",
        `Takeover at about ${v?.take ?? "18"} s against a 20 s limit is a thin margin.`, "Not run on the hardened image."]} />
      <Source>the saved run of e39b-standby-first-update (its trace file); repeat counts from {REPEATS.source}. Emulator, not real hardware.</Source>
    </div>
  );
}

/** Every saved E39b run side by side (P09 dev. 32): the same numbers, read from each run's own trace, so a repeat can be compared with the first. */
type PeerRow = { runId: string; ok: boolean; take: string | null; b2: string | null; b1: string | null; leak1: string | null; leak2: string | null };
async function peerRows(): Promise<PeerRow[]> {
  const runs = (await api.runs()).filter((r) => r.story === "e39b-standby-first-update").slice(0, 6);
  const rows = await Promise.all(runs.map(async (r) => {
    const ev = (await api.trace(r.run_id).catch(() => null))?.events ?? [];
    const take = firstAny(ev, /in charge after/), leaks = allAny(ev, /answered the leak report in/), back = allAny(ev, /runs the new image and is back as the waiting partner after/);
    return { runId: r.run_id, ok: r.ok, take: num(take?.title_plain, /in charge after ([\d.]+) s/), b2: num(back[0]?.title_plain, /after ([\d.]+) s/), b1: num(back[1]?.title_plain, /after ([\d.]+) s/),
             leak1: num(leaks[0]?.title_plain, /in ([\d.]+) s/), leak2: num(leaks[1]?.title_plain, /in ([\d.]+) s/) };
  }));
  return rows.sort((a, b) => a.runId.localeCompare(b.runId));
}
function PeerRuns() {
  const { data, error, loading } = useData("peer-rows", peerRows);
  const s = (x: string | null) => (x ? `${x} s` : "—");
  return (
    <Section eyebrow="Repeats" eyebrowTone="lif" title="Saved runs side by side" testid="peer-runs-compare"
      lede="Each row is one saved run of the same story; every number is read from that run's own trace. Takeover must stay within the 20 s limit in each.">
      {error ? <ErrorBox error={error} /> : loading || !data ? <Skeleton h={120} r={20} /> : data.length < 2 ? <p className="small muted" data-testid="peer-runs-few">{data.length} saved run here; a side-by-side view needs two.</p> : (
        <div className="card scrollx" style={{ padding: 0 }}>
          <table style={{ minWidth: 640 }}>
            <thead><tr><th>Run</th><th>Result</th><th>Takeover</th><th>BMC 2 back (new image)</th><th>BMC 1 back (new image)</th><th>Leak before / after</th></tr></thead>
            <tbody>{data.map((r) => (
              <tr key={r.runId} data-testid="peer-run-row">
                <td className="mono" style={{ overflowWrap: "anywhere" }}><a href={`#/run/replay/${r.runId}`}>{r.runId}</a></td>
                <td><Chip kind={r.ok ? "ok" : "bad"}>{r.ok ? "passed" : "failed"}</Chip></td>
                <td style={{ fontWeight: 600, color: r.take && Number(r.take) <= 20 ? "var(--okI)" : "var(--badI)" }}>{s(r.take)}</td>
                <td>{s(r.b2)}</td><td>{s(r.b1)}</td><td>{s(r.leak1)} / {s(r.leak2)}</td>
              </tr>))}</tbody>
          </table>
        </div>)}
    </Section>
  );
}

/* ---------------- TPM-sealed ledger key (E42) ---------------- */
type KeyRun = { runId: string; ok: boolean; events: TraceEvent[]; action: string };
async function e42Runs(clearRun?: string, removedRun?: string): Promise<KeyRun[]> {
  const runs = await api.runs();
  const ids = clearRun || removedRun ? [clearRun, removedRun].filter(Boolean) as string[] : runs.filter((r) => r.story === "e42-tpm-ledger-key").slice(0, 4).map((r) => r.run_id);
  const out: KeyRun[] = [];
  for (const id of ids) {
    const t = await api.trace(id).catch(() => null);
    if (!t) continue;
    const last = [...t.events].reverse().find((e) => /^Key source after '(tpm-[\w-]+)'/.test(e.title_plain));
    out.push({ runId: id, ok: runs.find((r) => r.run_id === id)?.ok ?? false, events: t.events, action: last?.title_plain.match(/'(tpm-[\w-]+)'/)?.[1] ?? "" });
  }
  return out;
}

export function Tpm({ clearRun, removedRun }: { clearRun?: string; removedRun?: string }) {
  const { data, error } = useData(`tpm:${clearRun ?? ""}:${removedRun ?? ""}`, () => e42Runs(clearRun, removedRun));
  const ev = data?.[0]?.events;
  const keyEv = (runs: KeyRun[] | undefined, action: RegExp) => { for (const r of runs ?? []) { const e = r.events.find((x) => action.test(x.title_plain)); if (e) return { e, runId: r.runId }; } return null; };
  const sealed = keyEv(data, /^Key source after 'restart'/), cleared = keyEv(data, /^Key source after 'tpm-clear/), removed = keyEv(data, /^Key source after 'tpm-removed'/);
  const defer = first(ev, /firmware\.activate is DEFER/), grade = first(ev, /^Coordinator graded it/), ledgers = all(ev, /^Ledger verified$/);
  const pub = num(sealed?.e.result, /public key ([0-9a-f]+…?)/);
  const src = (e?: TraceEvent) => num(e?.title_plain, /: ([\w-]+)$/) ?? "—";
  const card = (title: string, k: { e: TraceEvent; runId: string } | null, body: string, t: Tone, tag: string) => (
    <div className="card lift rise" style={{ boxShadow: `inset 0 3px 0 ${tone(t).c}` }}>
      <div className="row" style={{ justifyContent: "space-between" }}><h3 className="h3">{title}</h3><Chip kind={t === "ok" ? "ok" : "warn"}>{tag}</Chip></div>
      <div className="mono small" style={{ marginTop: 8, color: tone(t).i }}>KeySource: {k ? src(k.e) : "not in this copy"}</div>
      <p className="small muted" style={{ margin: "8px 0 0" }}>{body}</p>
      {k && <p className="tiny faint" style={{ margin: "8px 0 0", overflowWrap: "anywhere" }}>{k.e.result} · {k.runId}</p>}
    </div>);
  return (
    <div className="page">
      <PageHead eyebrow="Shield · TPM-sealed ledger key" eyebrowTone="shi" title="If the key is gone," highlight="say so" hl="shi" after=". Never make a new one quietly."
        lede="The Coordinator seals the seed of its ledger signing key in an emulated TPM. When the TPM is wiped or removed it keeps its ledger and its leak response, opens a hold and makes no new key. A software TPM; it does not stop a hostile root user.">
        <div className="row" style={{ marginTop: 16 }}><Chip kind="prototype">prototype</Chip><Chip kind="emu">EMULATED</Chip></div>
      </PageHead>
      <Section first eyebrow="Three key states" eyebrowTone="shi" title="Where the key lives, and what happens when it cannot be opened">
        {error ? <ErrorBox error={error} /> : !data ? <div className="grid g260"><StatsSkeleton n={3} /></div> : (
          <div className="grid g260">
            {card("Key sealed", sealed, `The seed is moved into the TPM; the clear key file is removed. Same public key${pub ? ` (${pub})` : ""} after a restart, so the old ledger still verifies.`, "ok", "hold not open")}
            {card("TPM cleared", cleared, "The sealed seed can no longer be opened. The BMC keeps its ledger chain and its leak response, opens the hold ledger-key-unavailable and makes no new key.", "warn", `E42 clear · ${REPEATS.e42.def} · hardened ${REPEATS.e42.hard}`)}
            {card("TPM removed", removed, "Same result when the TPM device disappears. The public half stays readable, so old entries still verify.", "warn", `E42 removed · ${REPEATS.e42.def} · hardened ${REPEATS.e42.hard}`)}
          </div>)}
      </Section>
      <section className="grid g2 section">
        <StoryRun story="e42-tpm-ledger-key" runId={data?.[0]?.runId ?? clearRun} title="Recorded steps (E42)" testid="tpm-run" limit={10}
          keep={/^Key source after|^The ledger key before|^Ledger verified$|firmware\.\w+ is (ALLOW|DEFER)|^Coordinator graded|^Hold set|^Step close_valve/} />
        <div className="stack">
          <div className="term">
            <div style={{ color: "#ffd27a", fontWeight: 600, letterSpacing: ".06em", fontSize: 11 }}>WHEN THE KEY IS GONE</div>
            {ev ? <><div style={{ marginTop: 8, color: "#fff", fontSize: 14 }}>{defer ? defer.title_plain.replace(/^Coordinator: /, "") : "no DEFER decision in this run"}</div>
              {defer && <div style={{ marginTop: 6, color: "#c9cde6" }}>"{defer.result}"</div>}</> : <Skeleton h={60} style={{ marginTop: 8 }} />}
          </div>
          <div className="card">
            <div className="eyebrow" style={{ color: "var(--okI)" }}>And safety still works</div>
            <p className="small muted" style={{ margin: "8px 0 0" }}>{ev ? `${grade ? grade.title_plain.replace(/^Coordinator /, "The Coordinator ") : "No leak in this run"}; ${ledgers.length ? `final check: ${ledgers[ledgers.length - 1].result.split(", root")[0]}` : ""}.` : "…"}</p>
          </div>
        </div>
      </section>
      <Limits items={["Protects against a copied key file. It does not stop a hostile root user on the BMC. The TPM is software (swtpm), not a real chip.",
        "The TPM seals the seed instead of signing, because the emulated TPM library has no Ed25519 (ADR 0046).",
        "The power-off request is delivered, but this emulated board has no power-off unit, so nothing is switched."]} />
      <Source>the saved runs of e42-tpm-ledger-key{data?.length ? ` (${data.map((r) => r.runId).join(", ")})` : ""}; repeat counts from {REPEATS.source}; ADR 0046. Emulator, not real hardware.</Source>
    </div>
  );
}

/* ---------------- Hold release by two logged-in people (E32b) ---------------- */
export function Release({ run }: { run?: string }) {
  const { data, error } = useNewest("e32b-hold-release-redfish", run);
  const ev = data && data !== "none" ? data.events : undefined;
  const tries = useMemo(() => {
    if (!ev) return [];
    let slots = 0;
    return ev.filter((e) => e.block_id === "core/hold-release-redfish" && (/asked to release/.test(e.title_plain) || /root shell/.test(e.title_plain))).map((e) => {
      const m = e.title_plain.match(/^(\w+) \((\w+)\) asked to release/);
      const raw = e.result;
      let chip = "REFUSED", k: Tone = "bad";
      if (/; ok$/.test(raw)) { chip = "RELEASED"; k = "ok"; slots = 2; }
      else if (/pending$/.test(raw)) { chip = "PENDING"; k = "warn"; slots = Math.max(slots, 1); }
      else if (/same-person$/.test(raw)) { chip = "COUNTS ONCE"; k = "warn"; }
      return { who: m ? m[1] : "root shell", role: m ? m[2] : "calls the Coordinator directly", raw, chip, k, slots };
    });
  }, [ev]);
  const refused = tries.filter((t) => t.chip === "REFUSED").length, once = tries.filter((t) => t.chip === "COUNTS ONCE").length;
  const ledger = [...all(ev, /^Ledger verified$/)].pop();
  const entries = num(ledger?.result, /(\d+) entries/), cps = num(ledger?.result, /(\d+) signed checkpoint/);
  return (
    <div className="page">
      <PageHead eyebrow="Facility · hold release by login" eyebrowTone="fac" title="Two" highlight="different people" hl="fac" after=", or nothing."
        lede="A critical leak opens a safety hold. It is released only when two different people, logged in to the BMC's web interface as Operator or Administrator, approve it. The BMC takes who they are from the login, not from the request, and the ledger records name and role. The web service runs as root on OpenBMC, so this guards against mistakes, not a hostile root.">
        <div className="row" style={{ marginTop: 16 }}><Chip kind="prototype">prototype</Chip><Chip kind="emu">EMULATED</Chip></div>
      </PageHead>
      <section className="grid g220 section first">
        {!ev && !error ? <StatsSkeleton /> : <>
          <Stat t="ok" value={REPEATS.e32b.def} label="Runs passed on the default image" sub={`hardened image ${REPEATS.e32b.hard}`} />
          <Stat t="bad" value={`${refused} refused`} label="Read-only user and a root shell calling the Coordinator directly" />
          <Stat t="warn" value={once ? "once" : "—"} label="The same person twice counts once" />
          <Stat t="blue" value={entries ?? "—"} label="Ledger entries verified at the end" sub={cps ? `${cps} signed checkpoint${cps === "1" ? "" : "s"}` : undefined} />
        </>}
      </section>
      {error ? <div className="section"><ErrorBox error={error} /></div> : null}
      <Section eyebrow="The two approval slots" eyebrowTone="fac" title="Who tried, and what the BMC said">
        {!ev ? <div className="grid g220">{[0, 1, 2, 3, 4].map((i) => <Skeleton key={i} h={150} r={20} />)}</div> : (
          <div className="grid" style={{ gridTemplateColumns: "repeat(auto-fit, minmax(min(200px, 100%), 1fr))" }}>
            {tries.map((t, i) => (
              <div key={i} className={`card tight rise d${i + 1}`} style={{ boxShadow: `inset 0 3px 0 ${tone(t.k).c}` }}>
                <div className="row" style={{ justifyContent: "space-between" }}><b>{t.who}</b><Chip kind={t.k === "ok" ? "ok" : t.k === "bad" ? "bad" : "warn"}>{t.chip}</Chip></div>
                <div className="small muted" style={{ marginTop: 4 }}>{t.role}</div>
                <div className="mono tiny" style={{ marginTop: 8, overflowWrap: "anywhere" }}>{t.raw}</div>
                <div className="row" style={{ gap: 6, marginTop: 12, flexWrap: "nowrap" }} aria-label={`${t.slots} of 2 approvals`}>
                  {[0, 1].map((j) => <span key={j} style={{ flex: 1, height: 8, borderRadius: 999, background: j < t.slots ? "var(--fac)" : "var(--line2)", transition: "background .4s" }} />)}
                </div>
              </div>))}
          </div>)}
        <p className="tiny faint" style={{ margin: "10px 0 0" }}>The two bars on each card are the approval slots after that attempt.</p>
      </Section>
      <section className="grid g2 section">
        <StoryRun story="e32b-hold-release-redfish" runId={run} title="Recorded steps (E32b)" testid="release-run" limit={12}
          keep={/^Coordinator graded|^Hold set|accounts created|asked to release|root shell|firmware\.activate is|^Ledger verified$/} />
        <div className="card">
          <div className="eyebrow" style={{ color: "var(--facI)" }}>Where the identity comes from</div>
          <p className="small muted" style={{ margin: "8px 0 14px" }}>The BMC takes the user and role from the login session, not from the request body. The Coordinator accepts the call only from the web service (bmcweb). Every attempt lands in the ledger with name and role.</p>
          <div className="row" style={{ gap: 8 }}>
            {["Login", "bmcweb", "Coordinator", "Ledger"].map((x, i) => (<span key={x} className="row" style={{ gap: 8 }}>
              <span className="pop" style={{ padding: "8px 12px", borderRadius: 12, background: "var(--facT)", color: "var(--facI)", fontWeight: 600, fontSize: 13, animationDelay: `${i * 0.12}s` }}>{x}</span>
              {i < 3 && <svg viewBox="0 0 24 24" width="16" height="16" aria-hidden="true"><path d="M5 12h14M13 6l6 6-6 6" stroke="var(--ink3)" strokeWidth="2" fill="none" strokeLinecap="round" /></svg>}</span>))}
          </div>
        </div>
      </section>
      <Limits items={["The web service runs as root on OpenBMC, so this guards against mistakes and ordinary callers, not against a hostile root (ADR 0049).",
        "The power-off request is delivered, but this emulated board has no power-off unit, so nothing is switched.", "The cooling unit is a simulator."]} />
      <Source>the saved run of e32b-hold-release-redfish (its trace file); repeat counts from {REPEATS.source}; ADR 0049. Emulator, not real hardware.</Source>
    </div>
  );
}
