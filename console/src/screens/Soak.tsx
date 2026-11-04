/** Soak.tsx — the 22-hour soak, the memory-growth finding, the image footprint and a link to the CVE triage.
 *  Plain English: does it stay up, and what does it cost? Every number is read from evidence/P09 through the server; nothing is typed in.
 *  Links: design canvas board Soak, evidence/P09/soak/summary.json, evidence/P09/footprint/footprint.json, docs/adr/0050-soak-method.md, docs/adr/0054-console-from-canvas.md */
import { api } from "../api";
import { useData } from "../ui/useData";
import { Bar, CardsSkeleton, Chip, Empty, ErrorBox, PageHead, Section, Source, Stat } from "../ui/kit";

type Doc = Record<string, unknown>;
const num = (v: unknown) => (typeof v === "number" ? v : Number(String(v ?? "").match(/[\d.]+/)?.[0] ?? NaN));
const fmt = (n: number) => n.toLocaleString("en-US");
/** "1949 -> 4957 (+154 %)" → [1949, 4957] */
function pair(s: unknown): [number, number] | null {
  const m = String(s ?? "").match(/(\d[\d.]*)\s*->\s*(\d[\d.]*)/);
  return m ? [Number(m[1]), Number(m[2])] : null;
}

function Growth({ g }: { g: Doc }) {
  const rows: [string, [number, number] | null][] = [
    ["Safety Coordinator", pair(g["sentinel-coordinator_start_size_kb_first_boot_to_last_boot"])],
    ["spdmd", pair(g["spdmd_start_kb"])],
    ["Logging service", pair(g["logging_service_start_kb"])],
    ["journald, inside the 5 h idle boot", pair(g["recorder_failing_assertion_idle_boot_first_vs_last_10pct"])],
  ];
  const max = Math.max(...rows.map(([, p]) => (p ? p[1] : 0)), 1);
  return (
    <div className="stack" style={{ gap: 14 }}>
      {rows.filter(([, p]) => p).map(([name, p]) => {
        const [a, b] = p!; const pct = Math.round((b - a) / a * 100);
        return (
          <div key={name}>
            <div className="row small" style={{ justifyContent: "space-between", flexWrap: "nowrap" }}><b>{name}</b><span className="mono" style={{ whiteSpace: "nowrap" }}>{fmt(a)} → {fmt(b)} · <span style={{ color: "var(--badI)", fontWeight: 600 }}>+{pct} %</span></span></div>
            <div style={{ position: "relative", marginTop: 6 }}>
              <Bar pct={b / max * 100} t="bad" h={10} />
              <div style={{ position: "absolute", top: 0, left: 0, height: 10, width: `${a / max * 100}%`, borderRadius: 9999, background: "var(--muteI)", opacity: .55 }} title="first boot" />
            </div>
          </div>
        );
      })}
      <div className="row tiny faint" style={{ gap: 14 }}><span className="row" style={{ gap: 6 }}><span className="dot" style={{ background: "var(--muteI)", opacity: .55 }} />first boot</span><span className="row" style={{ gap: 6 }}><span className="dot" style={{ background: "var(--bad)" }} />last boot</span></div>
    </div>
  );
}

export default function Soak() {
  const { data: d, error, loading } = useData("soak", api.soak);
  const soak = d?.soak as Doc | null | undefined, fp = d?.footprint as Doc | null | undefined, vex = d?.vex as Doc | null | undefined, f19 = d?.footprint_s19 as Doc | null | undefined;
  const g = (soak?.growth_findings ?? {}) as Doc;
  const ram = (fp?.idle_ram_default_image_after_22h_soak ?? {}) as Doc;
  const ipk = (fp?.sentinel_package_ipk_bytes ?? {}) as Record<string, number>;
  const cycles = String(soak?.cycles ?? "");
  const good = num(cycles.match(/(\d+) good/)?.[1]), bad = num(cycles.match(/(\d+) bad/)?.[1]);
  const total = num(soak?.cycles);
  /** passed count read from the summary text ("…; all 120 passed"), never assumed equal to the total */
  const passedCycles = (s: typeof soak) => { const m = /all (\d+) passed|(\d+) passed/.exec(String(s?.cycles ?? "")); return m ? Number(m[1] ?? m[2]).toLocaleString("en-US") : undefined; };
  const by = (vex?.by_status ?? {}) as Record<string, number>;
  const measured = !!(soak || fp || vex);

  return (
    <div className="page">
      <PageHead eyebrow="Soak and footprint" title="Does it stay up, and what does it" highlight="cost?" hl="fac"
        lede="The emulated BMC ran update and rollback cycles for almost a day, then sat idle for five hours while a recorder sampled memory. Every update cycle passed. The memory-growth check did not.">
        <div className="row" style={{ marginTop: 14 }}><Chip kind={measured ? "ok" : "planned"} testid="soak-badge">{loading ? "LOADING" : measured ? "MEASURED · EMULATED" : "PLANNED"}</Chip><Chip kind="emu">QEMU AST2600 · not real hardware</Chip></div>
      </PageHead>
      {error ? <div style={{ marginTop: 24 }}><ErrorBox error={error} /></div> : null}

      <Section first testid="soak-box">
        {loading ? <CardsSkeleton n={4} /> : !soak ? <Empty testid="soak-box-empty">Not measured yet. This fills from <span className="mono">evidence/P09/soak</span> once the run exists.</Empty> : (<>
          <div className="grid g260">
            <Stat t="ok" value={<>{passedCycles(soak) ?? "?"} / {fmt(total)}</>} label="Update cycles passed" sub={String(soak.steps_passed ?? "")} />
            <Stat value={<>{String(soak.wall_clock_h)} h</>} label="Time running" sub={`planned 24 h · last ${soak.idle_tail_h} h idle · ${fmt(num(soak.samples))} samples`} />
            <Stat t="ok" value={String(soak.oom_lines ?? 0)} label="Crashes" sub={`${soak.service_restarts} service restarts · ${soak.oom_lines} out-of-memory lines · ${soak.bmc_boots} BMC boots`} />
            <Stat t="bad" value="FAILED" label="Memory-growth check" sub={String(soak.limit ?? "")} />
          </div>
          <div className="grid g2" style={{ marginTop: 16 }}>
            <div className="card">
              <div className="row" style={{ justifyContent: "space-between" }}><h3 className="h3">What the {fmt(total)} cycles were</h3><span className="tiny faint">each cycle reboots the BMC</span></div>
              {good > 0 && bad >= 0 && (<>
                <div style={{ display: "flex", height: 34, borderRadius: 12, overflow: "hidden", marginTop: 16 }} aria-label={`${good} good updates, ${bad} bad firmware rolled back`}>
                  <div className="grow" style={{ width: `${good / (good + bad) * 100}%`, background: "var(--lif)", color: "#05301d", display: "flex", alignItems: "center", paddingLeft: 12, fontWeight: 700, fontSize: 13 }}>{good}</div>
                  <div className="grow d2" style={{ flex: 1, background: "var(--fac)", color: "#2b1b00", display: "flex", alignItems: "center", paddingLeft: 12, fontWeight: 700, fontSize: 13 }}>{bad}</div>
                </div>
                <div className="row small muted" style={{ marginTop: 10, gap: 16 }}><span className="row" style={{ gap: 6 }}><span className="dot" style={{ background: "var(--lif)" }} />{good} good updates and downgrades</span><span className="row" style={{ gap: 6 }}><span className="dot" style={{ background: "var(--fac)" }} />{bad} bad firmware, rolled back</span></div>
              </>)}
              {soak.wall_clock_note ? <p className="tiny faint" style={{ marginTop: 14 }}>{String(soak.wall_clock_note)}</p> : null}
            </div>
            <div className="card" style={{ boxShadow: "inset 0 3px 0 var(--bad)" }}>
              <div className="row" style={{ justifyContent: "space-between" }}><h3 className="h3">Memory grows with every boot</h3><Chip kind="bad">FINDING · ACCEPTED, NOT FIXED</Chip></div>
              <div className="tiny faint" style={{ margin: "6px 0 14px" }}>Start size per service, first boot → last boot (kB)</div>
              <Growth g={g} />
            </div>
          </div>
          <div className="grid g260" style={{ marginTop: 16 }}>
            <div className="card tight"><h3 className="h3" style={{ fontSize: 15 }}>Likely cause (read from the code)</h3><p className="small muted" style={{ margin: "8px 0 0" }}>The Coordinator keeps the whole evidence ledger in memory, and the ledger survives restarts, so its start size follows the ledger's length. Not yet proven by ledger counts. spdmd's growth was not investigated.</p></div>
            <div className="card tight"><h3 className="h3" style={{ fontSize: 15 }}>journald</h3><p className="small muted" style={{ margin: "8px 0 0" }}>The recorder's own SSH logins write to the journal every minute; that is not separated from other causes.</p></div>
            <div className="card tight"><div className="row" style={{ justifyContent: "space-between" }}><h3 className="h3" style={{ fontSize: 15 }}>Decision</h3><Chip kind="warn">fix built, soak not repeated</Chip></div><p className="small muted" style={{ margin: "8px 0 0" }}>Accepted as a documented finding on 2026-10-31. The Coordinator ledger memory fix (follow-up P09-F1) is now in the final p10 image: unit tests and a Linux memory test pass. The 22-hour soak was not repeated on it, and the other growing services are not covered.</p></div>
          </div>
        </>)}
      </Section>

      <Section eyebrow="Footprint" title="How much room Sentinel takes" testid="footprint-box">
        {loading ? <CardsSkeleton n={2} h={220} /> : !fp ? <Empty testid="footprint-box-empty">Not measured yet. This fills from <span className="mono">evidence/P09/footprint</span> once it exists.</Empty> : (
          <div className="grid g2">
            <div className="card">
              <div className="row" style={{ justifyContent: "space-between" }}><h3 className="h3">Image size</h3><Chip kind="warn">s17, collected by hand, superseded by the s19 table below</Chip></div>
              <div style={{ fontSize: 34, fontWeight: 700, letterSpacing: "-1px", marginTop: 10 }}>≈ {String(fp.sentinel_share_of_rootfs_percent_compressed_ipk_vs_squashfs)} %</div>
              <div className="small muted">of the compressed root file system: {fmt(num(fp.sentinel_ipk_total_bytes))} bytes of Sentinel packages in {fmt(num(fp.rootfs_squashfs_xz_bytes))} bytes</div>
              <div className="stack" style={{ gap: 10, marginTop: 16 }}>
                {Object.entries(ipk).sort((a, b) => b[1] - a[1]).map(([k, v]) => (
                  <div key={k}><div className="row small" style={{ justifyContent: "space-between" }}><span className="mono">{k}</span><span>{fmt(v)} B</span></div><div style={{ marginTop: 4 }}><Bar pct={Math.max(1, v / Math.max(...Object.values(ipk)) * 100)} t="sig" h={6} /></div></div>
                ))}
              </div>
              <p className="tiny faint" style={{ marginTop: 14 }}>{num(fp.sentinel_packages_in_image_manifest)} of {num(fp.packages_in_image_manifest)} packages in the {Math.round(num(fp.flash_image_bytes) / 1048576)} MiB flash image. {String(fp.limits ?? "")}</p>
            </div>
            <div className="card">
              <div className="row" style={{ justifyContent: "space-between" }}><h3 className="h3">Memory at rest, after the soak</h3><Chip kind="warn">s17, collected by hand, superseded by the s19 table below</Chip></div>
              {ram.mem_total_kb ? (<>
                <div style={{ fontSize: 34, fontWeight: 700, letterSpacing: "-1px", marginTop: 10 }}>{Math.round(num(ram.mem_available_kb) / num(ram.mem_total_kb) * 100)} % free</div>
                <div className="small muted">{fmt(num(ram.mem_available_kb))} of {fmt(num(ram.mem_total_kb))} kB available on the emulated 1 GB BMC</div>
                <div style={{ marginTop: 14 }}><Bar pct={num(ram.mem_available_kb) / num(ram.mem_total_kb) * 100} t="lif" h={12} /></div>
                <table style={{ marginTop: 14 }}><tbody>
                  <tr><td>All 50 services together (PSS)</td><td className="mono" style={{ textAlign: "right" }}>{fmt(num(ram.sum_pss_kb_50_units))} kB</td></tr>
                  <tr><td>Safety Coordinator</td><td className="mono" style={{ textAlign: "right" }}>{fmt(num(ram.coordinator_pss_kb))} kB</td></tr>
                  <tr><td>Web service (bmcweb), for scale</td><td className="mono" style={{ textAlign: "right" }}>{fmt(num(ram.bmcweb_pss_kb))} kB</td></tr>
                </tbody></table>
                <p className="tiny faint" style={{ marginTop: 10 }}>{String(ram.note ?? "")}</p>
              </>) : <Empty>Idle memory not recorded.</Empty>}
            </div>
          </div>
        )}
      </Section>

      {f19 && (() => {
        const im = (f19.images ?? {}) as Record<string, Doc>;
        const cols: [string, string][] = [["stock", "Stock OpenBMC (no Sentinel)"], ["default", "Sentinel, default image"], ["hardened", "Sentinel, hardened image"]];
        const ii = ((d?.idle_s19 as Doc | null | undefined)?.images ?? {}) as Record<string, Doc>;
        const idleRam = (k: string) => ii[k] ? fmt(num(ii[k].mem_available_kb)) : "not saved";
        const idleCpu = (k: string) => ii[k] ? `≈ ${Math.round(num(ii[k].cpu_busy_percent_mean))} %` : "not saved";
        return (
          <Section eyebrow="Footprint · measured 2 Nov 2026 (images s19)" title="Default, hardened and stock side by side" testid="footprint-s19">
            <div className="card scrollx"><table><thead><tr><th></th>{cols.map(([k, t]) => <th key={k}>{t}</th>)}</tr></thead><tbody>
              <tr><td>Packages</td>{cols.map(([k]) => <td key={k} className="mono">{fmt(num(im[k]?.packages))}</td>)}</tr>
              <tr><td>Installed size (KiB, from buildhistory)</td>{cols.map(([k]) => <td key={k} className="mono">{fmt(num(im[k]?.installed_kib))}</td>)}</tr>
              <tr><td>Sentinel packages (KiB)</td>{cols.map(([k]) => <td key={k} className="mono">{fmt(num(im[k]?.sentinel_kib))}{k !== "stock" ? ` (${String(im[k]?.sentinel_share_percent)} %)` : ""}</td>)}</tr>
              <tr><td>Memory available at idle (kB)</td><td className="faint">not measured</td><td className="mono">{idleRam("default")}</td><td className="mono">{idleRam("hardened")}</td></tr>
              <tr><td>CPU busy at idle (emulator)</td><td className="faint">not measured</td><td className="mono">{idleCpu("default")}</td><td className="mono">{idleCpu("hardened")}</td></tr>
            </tbody></table></div>
            <p className="small muted" style={{ marginTop: 12 }}>Everything our build adds over the stock image comes to {fmt(num((f19.default_vs_stock as Doc | undefined)?.extra_installed_kib))} KiB across {String((f19.default_vs_stock as Doc | undefined)?.extra_packages)} more packages (Sentinel packages, TPM tools and kernel options). The CPU figure is emulator time, good for comparing the two images, not a hardware number. Idle RAM and CPU: 10 minutes idle, one boot per image, raw files and summary.json (made by bench/idle-summary.py) in evidence/P09/footprint/idle-s19.</p>
          </Section>
        );
      })()}

      <Section testid="vex-box">
        {loading ? <CardsSkeleton n={1} h={90} /> : !vex ? <Empty testid="vex-box-empty">Not measured yet. CVE triage fills from <span className="mono">evidence/P09/vex</span>.</Empty> : (
          <a href="#/security" className="card lift row" style={{ textDecoration: "none", color: "var(--ink)", justifyContent: "space-between", flexWrap: "nowrap" }}>
            <span><b>Known security advisories in the image</b><div className="small muted" style={{ marginTop: 4 }}>{String(vex.advisories_cvss7)} serious advisories triaged: {by.affected} affected by version, {by.fixed} fixed, {by.not_affected} not affected, {by.under_investigation} open</div></span>
            <svg viewBox="0 0 24 24" width="20" height="20" aria-hidden="true"><path d="M5 12h14M13 6l6 6-6 6" stroke="currentColor" strokeWidth="2" fill="none" strokeLinecap="round" strokeLinejoin="round" /></svg>
          </a>
        )}
      </Section>
      <Source>evidence/P09/soak/summary.json evidence/P09/footprint/footprint.json (s17, hand-collected, superseded) and footprint-s19.json (buildhistory). Emulated BMC (QEMU AST2600), emulated timing, not real hardware. {soak?.bmc_boots_note ? `BMC boots ${String(soak.bmc_boots_note)}.` : ""}</Source>
    </div>
  );
}
