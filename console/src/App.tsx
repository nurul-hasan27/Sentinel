import { Component, Suspense, useEffect, useState, type ReactNode } from "react";
import Shell from "./shell/Shell";
import { screen, TITLES } from "./shell/routes";
import { ErrorBox, PageSkeleton } from "./ui/kit";
import type { Mode } from "./types";

function useHash() {
  const [h, setH] = useState(location.hash || "#/");
  useEffect(() => { const f = () => setH(location.hash || "#/"); addEventListener("hashchange", f); return () => removeEventListener("hashchange", f); }, []);
  return h.replace(/^#\/?/, "").split("/").map(decodeURIComponent);
}

/** Maps a hash route to [page key, props]. Older links (#/run/..., #/evidence/<id>, ...) keep working. */
function route([a, b, c]: string[]): [string, Record<string, unknown>] {
  if (a === "run" && (b === "live" || b === "replay") && c) return ["journey", { mode: b as Mode, runId: c }];
  switch (a) {
    case "": case undefined: return ["overview", {}];
    case "stories": return ["stories", {}];
    case "journey": return ["journeyPick", {}];
    case "evidence": return ["evidence", { runId: b }];
    case "compare": return ["compare", { fixedRun: b, unfixedRun: c }];
    case "blind": return ["blind", { classicRun: b, preparedRun: c }];
    case "rack": return ["rack", { failoverRun: b, powerRun: c }];
    case "present": return ["present", { runId: b }];
    case "peer": return ["peer", { run: b }];
    case "tpm": return ["tpm", { clearRun: b, removedRun: c }];
    case "release": return ["release", { run: b }];
    case "planned": return ["planned", { name: b }];
    case "live": case "break-it": case "composer": case "soak": case "security": case "hwkit": case "what-it-took": case "impact": case "data": case "next": return [a, {}];
    default: return ["overview", {}];
  }
}
const navKey = (k: string) => (k === "journeyPick" ? "journey" : k);

class Boundary extends Component<{ children: ReactNode; k: string }, { err: unknown }> {
  state = { err: undefined as unknown };
  static getDerivedStateFromError(err: unknown) { return { err }; }
  componentDidUpdate(p: { k: string }) { if (p.k !== this.props.k && this.state.err) this.setState({ err: undefined }); }
  render() {
    if (!this.state.err) return this.props.children;
    return <div className="page"><ErrorBox error={this.state.err} /><p className="small muted" style={{ marginTop: 12 }}>This page failed to load. <a href="" onClick={() => location.reload()}>Reload</a></p></div>;
  }
}

function Fallback() { return <><div className="route-bar" aria-hidden="true"><i /></div><PageSkeleton /></>; }

export default function App() {
  const parts = useHash();
  const [key, props] = route(parts);
  const Screen = screen(key);
  const rk = parts.join("/");
  useEffect(() => { document.title = `${TITLES[navKey(key)] ?? "Sentinel"} · Sentinel Console`; }, [key]);
  return (
    <Shell pageKey={navKey(key)}>
      <Boundary k={rk}>
        <Suspense fallback={<Fallback />}>
          <div key={rk} className="fade"><Screen {...props} /></div>
        </Suspense>
      </Boundary>
    </Shell>
  );
}
