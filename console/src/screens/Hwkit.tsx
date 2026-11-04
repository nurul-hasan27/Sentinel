/** Hwkit.tsx — the hardware validation kit: its five checks, the emulator dry run, and the rule for claiming "hardware".
 *  Plain English: ready for a real board, not run on one; every result shown comes from the saved emulator dry run.
 *  Links: design canvas board Hwkit, hwkit/sentinel_hwkit.py, evidence/P09/deviations/track-C/37/hwkit-full-dryrun, evidence/P09/hwkit-refusal, docs/adr/0052-hardware-kit.md, docs/adr/0054-console-from-canvas.md */
import { api } from "../api";
import { useData } from "../ui/useData";
import { CardsSkeleton, Chip, Empty, ErrorBox, PageHead, Section, Source } from "../ui/kit";
import type { HwkitStep } from "../types";

const CHECKS: { key: string; q: string; what: string }[] = [
  { key: "preflight", q: "Is it the BMC we think it is?", what: "Login, program fingerprint, Redfish answers, no failed services, clock close to the laptop's." },
  { key: "redfish-validate", q: "Does the Redfish tree follow the standard?", what: "Runs DMTF's Redfish-Service-Validator. A skip never counts as a pass. A FAIL means the validator found rules that bmcweb (the upstream web server) does not meet on the emulator; we did not investigate them further and did not fix them." },
  { key: "power-diff", q: "Do two power readings agree within 5 %?", what: "Monitoring page against Redfish. Needs real power sensors; the emulator has only a model." },
  { key: "soak", q: "Does it stay up?", what: "Same recorder as the 22 h soak. A short run shows only \"no crash seen\"; growth is judged from 4 hours up." },
  { key: "power-cycle", q: "Does it survive a power cut? (dry run: emulator restart)", what: "Cuts power with the operator's own commands, checks a new boot and that the ledger kept every line." },
];
const RULES = [
  ["Dry run", "no claim"], ["Target is this computer (127.0.0.1)", "no claim"], ["Any sign of an emulator", "no claim"],
  ["Board, operator or serial number missing", "no claim"], ["All given", "\"claimed by the operator; not proven by the kit\""],
];
const NOT_SHOWN = [
  "That the I²C lane stall is fixed: its cause is still unknown after three attempts.",
  "That the accelerator and TPM paths work: the board needs those real devices.",
  "Whether any advisory is exploitable: reachability is untested.",
  "Our exact image on cheap hardware: the AST2600 EVB is quote-only; a used AST2500 board tests the process, not this image.",
];
const MANUAL = [
  "Back up the board's flash and practise restoring it (FLASH-RESTORE.md)", "Change the factory password before anything else",
  "Record the serial number, a photo of the board and the wiring", "Wire a switchable plug or PDU for the power-cut check",
  "Run the kit without --dry-run, giving board, operator and serial",
];

/** PASS only when the step ran and its own status is not a skip; never upgrade a skipped or unavailable step. */
function verdict(s: HwkitStep | undefined): { label: string; kind: "ok" | "warn" | "bad" | "emu" } {
  if (!s) return { label: "NOT RUN", kind: "emu" };
  if (s.status === "COMPARED") return s.ok ? { label: "PASS", kind: "ok" } : { label: "DIFFERENT", kind: "bad" };
  if (s.status && s.status !== "RAN") return { label: s.status, kind: s.status === "SKIPPED" || s.status === "NOT AVAILABLE" ? "warn" : "bad" };
  return s.ok ? { label: "PASS", kind: "ok" } : { label: "FAIL", kind: "bad" };
}
function detail(key: string, s: HwkitStep | undefined): string {
  if (!s) return "";
  if (key === "preflight") { const c = (s.checks as { name: string; ok: boolean; detail: string }[] | undefined) ?? []; const sk = c.find((x) => x.name.includes("clock")); return `${c.filter((x) => x.ok).length} of ${c.length} checks passed${sk ? `; ${sk.detail}` : ""}.`; }
  if (key === "power-cycle") { const cy = (s.cycles as { up_after_s: number; rebooted: boolean; ledger_kept: boolean }[] | undefined) ?? []; return `${cy.length} cycles: back after ${cy.map((c) => `${c.up_after_s} s`).join(" and ")}; ${cy.every((c) => c.rebooted) ? "a new boot each time" : "not every cycle rebooted"}; ${cy.every((c) => c.ledger_kept) ? `ledger kept all ${s.ledger_lines_before} lines` : "ledger shrank"}. Commands: ${Object.values((s.commands as Record<string, string> | undefined) ?? {}).join(" / ") || "not recorded"}${s.kind === "emulator-dry-run" || /qemu/.test(JSON.stringify(s.commands ?? "")) ? " (an emulator restart, not a power cut)" : ""}.`; }
  if (key === "soak") { return `${s.minutes} min, ${s.samples_ok} of ${s.samples} samples ok. ${String(s.ok_means ?? "")}`; }
  if (key === "redfish-validate") { const t = s.totals as { pass: number; warn: number; fail: number; not_tested: number } | undefined; return t ? `DMTF validator ran against bmcweb on the emulated board (not checked on a stock image): ${t.pass.toLocaleString("en-US")} passed, ${t.warn.toLocaleString("en-US")} warnings, ${t.fail} failed, ${t.not_tested.toLocaleString("en-US")} not tested. The 4 failures are not fixed.` : String(s.reason ?? ""); }
  if (key === "power-diff") { return s.status === "COMPARED" ? `COMPARED: ${String(s.metrics_watts)} W (monitoring page) against ${String(s.redfish_watts)} W (Redfish), difference ${String(s.diff_w)} W, limit ${String(s.tolerance_w)} W. Source: ${String(s.power_source ?? "?")}, so this is a model, not a sensor.` : String(s.reason ?? ""); }
  return String(s.reason ?? "");
}

export default function Hwkit() {
  const { data, error, loading } = useData("proof", api.proof);
  const dry = data?.hwkit?.["hwkit-dryrun"], ref = data?.hwkit?.["hwkit-refusal"];
  const pre = dry?.steps["step-preflight"] as (HwkitStep & { device_tree?: { compatible_and_model_lines?: string[]; qemu_count_in_boot_log_and_cpuinfo?: number }; run_args?: { target?: string } }) | undefined;
  const refPre = ref?.steps["step-preflight"] as (HwkitStep & { hardware_claim_refused_because?: string; run_args?: { board?: string; operator?: string; serial?: string; target?: string } }) | undefined;
  const lines = (pre?.device_tree?.compatible_and_model_lines ?? []).map((l) => l.replace(/\u0000/g, ""));

  return (
    <div className="page">
      <PageHead eyebrow="Hardware kit" title="Ready for a real board. Not run on" highlight="one." hl="fac"
        lede="A checklist and a small program that a person with a real BMC board runs from a laptop. It repeats the checks we did in the emulator and writes a report. It was tried on the emulator only.">
        <div className="row" style={{ marginTop: 14 }}><Chip kind="built">BUILT · 7 TESTS PASS</Chip><Chip kind="warn">DRY RUN ON THE EMULATOR ONLY</Chip><Chip kind="bad">NO HARDWARE RESULT</Chip></div>
      </PageHead>
      {error ? <div style={{ marginTop: 20 }}><ErrorBox error={error} /></div> : null}

      <Section first eyebrow="What the kit checks" title="Five checks, and how the emulator dry run went" testid="hwkit-checks">
        {loading ? <CardsSkeleton n={5} h={150} /> : !dry ? <Empty testid="hwkit-missing">No saved dry run in <span className="mono">evidence/P09/deviations/track-C/37/hwkit-full-dryrun</span>.</Empty> : (
          <div className="grid g260">
            {CHECKS.map((c, i) => {
              const s = dry.steps[`step-${c.key}`]; const v = verdict(s);
              return (
                <div key={c.key} className={`card lift rise d${Math.min(6, i + 1)}`} data-testid={`hwkit-step-${c.key}`}>
                  <div className="row" style={{ justifyContent: "space-between" }}><span className="mono" style={{ fontWeight: 600 }}>{c.key}</span><Chip kind={v.kind}>{v.label}</Chip></div>
                  <h3 className="h3" style={{ marginTop: 10, fontSize: 16 }}>{c.q}</h3>
                  <p className="small muted" style={{ margin: "6px 0 0" }}>{c.what}</p>
                  {s && <p className="small" style={{ margin: "10px 0 0", paddingTop: 10, borderTop: "1px solid var(--line)", overflowWrap: "anywhere" }}><span className="faint">Dry run: </span>{detail(c.key, s)}</p>}
                </div>
              );
            })}
          </div>
        )}
        {dry && <p className="tiny faint" style={{ marginTop: 12 }}>Run kind: <span className="mono">{dry.result.kind}</span> · target <span className="mono">{dry.result.targets.join(", ")}</span> · hardware claim: <b>{dry.result.hardware_claim ? String(dry.result.hardware_claim) : "none"}</b></p>}
      </Section>

      <Section eyebrow="The most important finding" eyebrowTone="shi" title="The BMC cannot tell the emulator from a real board"
        lede={`QEMU's AST2600 EVB shows the same device-tree name as the real one, and its boot log never says "qemu". So the kit never decides by itself that it is looking at hardware.`}>
        {loading ? <CardsSkeleton n={1} h={120} /> : pre ? (
          <div className="term" data-testid="hwkit-devtree">
            {lines.map((l) => <div key={l}><span style={{ color: "#8b93c9" }}>{l.includes(",") ? "compatible " : "model      "}</span>{l}</div>)}
            <div><span style={{ color: "#8b93c9" }}>"qemu" seen </span>{pre.device_tree?.qemu_count_in_boot_log_and_cpuinfo ?? "?"} times</div>
            <div><span style={{ color: "#8b93c9" }}>target     </span>{pre.run_args?.target ?? "?"} (the emulator on the Mac)</div>
          </div>
        ) : <Empty>Device-tree evidence not saved.</Empty>}
      </Section>

      <Section eyebrow="The claim rule" title={`When does the report say "hardware"?`}>
        <div className="grid g2">
          <div className="card stack" style={{ gap: 10 }}>
            {RULES.map(([w, r], i) => (
              <div key={w} className="row" style={{ flexWrap: "nowrap", gap: 12, padding: "6px 0", borderBottom: i < RULES.length - 1 ? "1px solid var(--line)" : undefined }}>
                <span className="dot" style={{ background: i < RULES.length - 1 ? "var(--bad)" : "var(--warn)" }} />
                <span style={{ flex: 1 }}>{w}</span><b className="small" style={{ textAlign: "right" }}>{r}</b>
              </div>
            ))}
          </div>
          <div className="card" data-testid="hwkit-refusal">
            <div className="row" style={{ justifyContent: "space-between" }}><h3 className="h3">Safety test: the kit refuses to claim hardware</h3>{refPre ? <Chip kind="ok">refused, as designed</Chip> : <Chip kind="emu">not saved</Chip>}</div>
            {refPre ? <p className="small muted" style={{ margin: "10px 0 0" }}>In plain words: we pointed the kit at the emulator and filled in a made-up board <b>{refPre.run_args?.board}</b>, operator <b>{refPre.run_args?.operator}</b> and serial <b>{refPre.run_args?.serial}</b>. The kit still refused to say "real hardware", because the target is this computer (a <b>{refPre.hardware_claim_refused_because}</b>, {refPre.run_args?.target}). This shows it cannot be tricked into a fake hardware result. A genuine claim needs a person: the real serial number, a photo, and a physical power cut.</p>
              : <p className="small muted">The refusal run is not in the saved evidence.</p>}
          </div>
        </div>
      </Section>

      <Section eyebrow="For the person with the board" title="Not needed for the demo: what a pass would not show, and what the operator does by hand">
        <details className="card" data-testid="hwkit-operator"><summary style={{ cursor: "pointer", fontWeight: 600 }}>Open the operator notes</summary>
        <div className="grid g2" style={{ marginTop: 14 }}>
          <div className="card" style={{ boxShadow: "inset 0 3px 0 var(--warn)" }}><h3 className="h3">A pass on a real board would still not show</h3><ul className="small muted" style={{ margin: "10px 0 0", paddingLeft: 18, lineHeight: 1.6 }}>{NOT_SHOWN.map((x) => <li key={x}>{x}</li>)}</ul></div>
          <div className="card"><h3 className="h3">What the operator does by hand</h3>
            <ol style={{ margin: "10px 0 0", padding: 0, listStyle: "none" }}>{MANUAL.map((m, i) => <li key={m} className="row small" style={{ flexWrap: "nowrap", gap: 12, padding: "7px 0", borderBottom: i < MANUAL.length - 1 ? "1px solid var(--line)" : undefined }}><span className="mono faint">{String(i + 1).padStart(2, "0")}</span>{m}</li>)}</ol>
          </div>
        </div>
        </details>
      </Section>
      <Source>docs/hardware-kit/, hwkit/sentinel_hwkit.py, evidence/P09/deviations/track-C/37/hwkit-full-dryrun (earlier dry run: evidence/P09/hwkit-dryrun) and hwkit-refusal, ADR 0052. Every result on this page is from the emulator (QEMU AST2600 on the Mac), not real hardware.</Source>
    </div>
  );
}
