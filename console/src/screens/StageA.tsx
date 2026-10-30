import StoryRun from "./StoryRun";

/** Screens for the P09 Stage A results. Each one replays a saved run of a story; EMULATED, not real hardware. Design: canvas boards 13-15. */
function Head({ title, children, badge }: { title: string; children: React.ReactNode; badge: string }) {
  return (<><h1>{title} <span className="badge">{badge}</span></h1><p>{children}</p></>);
}

export function Peer({ run }: { run?: string }) {
  return (<>
    <Head title="Peer failover: update the spare first" badge="PROTOTYPE">Two emulated BMCs work as a pair. The waiting one is updated first and must hold a checked copy of the ledger before the other goes down. A relaunch with another image file stands in for the real BMC update; "no event lost" is not asserted.</Head>
    <StoryRun story="e39b-standby-first-update" runId={run} title="Standby-first update (E39b)" testid="peer-run" />
  </>);
}

export function Tpm({ clearRun, removedRun }: { clearRun?: string; removedRun?: string }) {
  return (<>
    <Head title="TPM-sealed ledger key" badge="PROTOTYPE">The Coordinator seals its signing seed in an emulated TPM. If the TPM is wiped or removed it keeps the ledger and the leak response, opens a hold, and makes no new key. A software TPM; it does not stop a hostile root user.</Head>
    <div style={{ display: "grid", gridTemplateColumns: "1fr 1fr", gap: 16 }}>
      <StoryRun story="e42-tpm-ledger-key" runId={clearRun} title="E42 (latest saved run)" testid="tpm-run" />
      {removedRun ? <StoryRun story="e42-tpm-ledger-key" runId={removedRun} title="E42 (second run)" testid="tpm-run2" /> : null}
    </div>
  </>);
}

export function Release({ run }: { run?: string }) {
  return (<>
    <Head title="Hold release by two logged-in people" badge="PROTOTYPE">A critical leak opens a hold. Two different logged-in users (Operator or Administrator) release it; the BMC takes name and role from the login. A read-only user and a root shell calling the Coordinator directly are refused. The web service runs as root on OpenBMC, so this guards against mistakes, not a hostile root.</Head>
    <StoryRun story="e32b-hold-release-redfish" runId={run} title="Release through the web interface (E32b)" testid="release-run" />
  </>);
}
