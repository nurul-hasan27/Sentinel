/** StepDiagram.tsx — the "where the messages went" picture: boxes appear when they first take part, the current step's arrow is lit.
 *  Plain English: each step lights the sender box, the receiver box and the arrow between them, in the direction the data or the command went; hover any arrow or box for "step N: what happened".
 *  Links: src/screens/Journey.tsx, docs/DEMO_SYSTEM.md (trace schema) */
import { useMemo, useRef, useState, type MouseEvent } from "react";
import type { NodeInfo, Plane, TraceEvent } from "../types";

interface Props { events: TraceEvent[]; idx: number; nodes: Record<string, NodeInfo>; colorOf: (p: Plane) => string; onPick: (i: number) => void }
interface Pos { id: string; x: number; y: number; col: "L" | "R" }

const W = 900, NW = 300, XL = 40 + NW / 2, XR = W - 40 - NW / 2;
/** Full label on one or two lines; never cut with "…". */
const lines = (s: string, n = 36): string[] => {
  if (s.length <= n) return [s];
  const cut = s.lastIndexOf(" ", n); const at = cut > 10 ? cut : n;
  return [s.slice(0, at), s.slice(at).trim()];
};
const words = (e: TraceEvent) => (e.plain ?? e.result ?? "").toString();

export default function StepDiagram({ events, idx, nodes, colorOf, onPick }: Props) {
  const [hov, setHov] = useState<{ kind: "edge" | "node"; key: string; x: number; y: number; w: number } | null>(null);
  const shown = useMemo(() => events.slice(0, idx + 1), [events, idx]);
  const cur = events[idx];
  const box = useRef<HTMLDivElement>(null);
  const at = (e: MouseEvent) => { const r = box.current?.getBoundingClientRect(); return { x: e.clientX - (r?.left ?? 0), y: e.clientY - (r?.top ?? 0), w: r?.width ?? 800 }; };

  // every box has a fixed place (from the whole run, so nothing jumps); a box is drawn once it has taken part
  const lay = useMemo(() => {
    const order: string[] = [], first = new Map<string, number>();
    events.forEach((e, i) => { for (const id of [e.from, e.to]) if (!first.has(id)) { first.set(id, i); order.push(id); } });
    const col = (id: string): "L" | "R" => ((nodes[id]?.where ?? "bmc") === "bmc" ? "R" : "L");
    const L = order.filter((i) => col(i) === "L"), R = order.filter((i) => col(i) === "R");
    const rows = Math.max(L.length, R.length, 1);
    const H = Math.max(640, rows * 48 + 80);
    const gap = Math.min(92, (H - 80) / rows);
    const top = (H - gap * rows) / 2 + gap / 2 + 8;
    const m = new Map<string, Pos>();
    L.forEach((id, k) => m.set(id, { id, x: XL, y: top + k * gap, col: "L" }));
    R.forEach((id, k) => m.set(id, { id, x: XR, y: top + k * gap, col: "R" }));
    return { m, gap, H, first };
  }, [events, nodes]);
  const pos = { m: new Map([...lay.m].filter(([id]) => (lay.first.get(id) ?? 1e9) <= idx)), gap: lay.gap };
  const H = lay.H;
  const NH = Math.max(38, Math.min(54, pos.gap - 10));

  // one arrow per direction between two boxes, remembering which steps used it
  const edges = useMemo(() => {
    const e = new Map<string, { a: string; b: string; steps: number[]; fail: boolean }>();
    shown.forEach((ev, i) => {
      if (ev.from === ev.to) return;
      const k = `${ev.from}>${ev.to}`;
      const o = e.get(k) ?? { a: ev.from, b: ev.to, steps: [], fail: false };
      o.steps.push(i); o.fail = o.fail || ev.status === "fail"; e.set(k, o);
    });
    return [...e.entries()];
  }, [shown]);

  const path = (a: Pos, b: Pos, reverse: boolean) => {
    const off = reverse ? 10 : -10;
    if (a.col !== b.col) {
      const dir = a.col === "L" ? 1 : -1;
      const x1 = a.x + dir * NW / 2, x2 = b.x - dir * NW / 2;
      return { d: `M${x1},${a.y + off} L${x2 - dir * 2},${b.y + off}`, mx: (x1 + x2) / 2, my: (a.y + b.y) / 2 + off };
    }
    const dir = a.col === "R" ? 1 : -1;               // same side: bend outwards
    const x1 = a.x + dir * NW / 2, bulge = 46 + (reverse ? 22 : 0);
    return { d: `M${x1},${a.y} C${x1 + dir * bulge},${a.y} ${x1 + dir * bulge},${b.y} ${x1 + dir * 2},${b.y}`, mx: x1 + dir * bulge * 0.75, my: (a.y + b.y) / 2 };
  };

  const stepsFor = (kind: "edge" | "node", key: string): number[] => {
    if (kind === "edge") return edges.find(([k]) => k === key)?.[1].steps ?? [];
    return shown.map((e, i) => (e.from === key || e.to === key ? i : -1)).filter((i) => i >= 0);
  };
  const tip = hov ? stepsFor(hov.kind, hov.key).slice(-4) : [];
  const selfCur = cur && cur.from === cur.to;

  return (
    <div ref={box} style={{ position: "relative", width: "100%", height: "100%" }} onMouseLeave={() => setHov(null)}>
      <svg viewBox={`0 0 ${W} ${H}`} width="100%" height="100%" preserveAspectRatio="xMidYMid meet" role="img" aria-label="Which box sent what to which box, step by step" data-testid="step-diagram">
        <defs>
          {[["a", "var(--ink3)"], ["c", "var(--blue)"], ["f", "var(--bad)"]].map(([id, c]) => (
            <marker key={id} id={`ah-${id}`} viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse"><path d="M0,0 L10,5 L0,10 z" fill={c} /></marker>
          ))}
        </defs>
        <text x={XL} y="18" textAnchor="middle" fontSize="12" fontWeight="600" fill="var(--ink3)" letterSpacing=".05em">HOST / OUTSIDE</text>
        <text x={XR} y="18" textAnchor="middle" fontSize="12" fontWeight="600" fill="var(--ink3)" letterSpacing=".05em">THE BMC</text>

        {/* arrows first, so boxes sit on top */}
        {edges.map(([k, ed]) => {
          const a = pos.m.get(ed.a), b = pos.m.get(ed.b); if (!a || !b) return null;
          const reverse = edges.some(([k2, e2]) => e2.a === ed.b && e2.b === ed.a) && ed.a > ed.b;
          const { d, mx, my } = path(a, b, reverse);
          const isCur = cur && cur.from === ed.a && cur.to === ed.b;
          const col = isCur ? (cur.status === "fail" ? "f" : "c") : ed.fail ? "f" : "a";
          const stroke = col === "c" ? "var(--blue)" : col === "f" ? "var(--bad)" : "var(--ink3)";
          const last = ed.steps[ed.steps.length - 1];
          const isHov = hov?.kind === "edge" && hov.key === k;
          return (
            <g key={k}>
              <path d={d} fill="none" stroke={stroke} strokeWidth={isCur ? 4 : isHov ? 3 : 1.5} opacity={isCur || isHov ? 1 : 0.28} markerEnd={`url(#ah-${col})`} className={isCur ? "sd-flow" : undefined} />
              <path d={d} fill="none" stroke="transparent" strokeWidth="16" style={{ cursor: "pointer" }} data-testid="sd-edge"
                onMouseMove={(e) => setHov({ kind: "edge", key: k, ...at(e) })} onClick={() => onPick(last)} />
              {(isCur || isHov) && <g transform={`translate(${mx},${my})`} style={{ pointerEvents: "none" }}>
                <rect x={-14 - (String(ed.steps.length > 1 ? last + 1 : last + 1).length - 1) * 3} y="-11" width={28 + (String(last + 1).length - 1) * 6} height="22" rx="11" fill={isCur ? stroke : "var(--card)"} stroke={stroke} strokeWidth="1.5" />
                <text textAnchor="middle" y="4.5" fontSize="12.5" fontWeight="700" fill={isCur ? "#fff" : "var(--ink2)"}>{last + 1}</text>
              </g>}
            </g>
          );
        })}

        {[...pos.m.values()].map((p) => {
          const info = nodes[p.id];
          const c = info ? colorOf(info.plane) : "var(--line2)";
          const sends = cur && cur.from === p.id && cur.from !== cur.to, gets = cur && cur.to === p.id && cur.from !== cur.to;
          const inside = selfCur && cur.from === p.id;
          const lit = sends || gets || inside;
          return (
            <g key={p.id} className="sd-pop" onMouseMove={(e) => setHov({ kind: "node", key: p.id, ...at(e) })} style={{ cursor: "default" }} data-testid="sd-node" data-active={lit ? "1" : "0"}>
              {lit && <rect x={p.x - NW / 2 - 5} y={p.y - NH / 2 - 5} width={NW + 10} height={NH + 10} rx="17" fill="none" stroke={c} strokeWidth="3" opacity=".35" className={inside ? "sd-pulse" : undefined} />}
              <rect x={p.x - NW / 2} y={p.y - NH / 2} width={NW} height={NH} rx="13" fill={lit ? "var(--card2)" : "var(--card)"} stroke={c} strokeWidth={lit ? 3 : 1.6} />
              {lit && <rect x={p.x - NW / 2} y={p.y - NH / 2} width={NW} height={NH} rx="13" fill={c} opacity=".12" />}
              <text textAnchor="middle" fontSize="14" fontWeight="600" fill="var(--ink)">{lines(info?.label ?? p.id).map((ln, k, a) => <tspan key={k} x={p.x} y={p.y + 5 + (k - (a.length - 1) / 2) * 17}>{ln}</tspan>)}</text>
              {lit && <g transform={`translate(${p.x},${p.y - NH / 2 - 1})`}>
                <rect x="-38" y="-18" width="76" height="17" rx="8.5" fill={c} />
                <text textAnchor="middle" y="-5.5" fontSize="10.5" fontWeight="700" fill="#fff">{inside ? "WORKS HERE" : sends ? "SENDS" : "RECEIVES"}</text>
              </g>}
            </g>
          );
        })}
      </svg>
      {hov && tip.length > 0 && (
        <div role="tooltip" data-testid="sd-tip" style={{ position: "absolute", left: hov.x > hov.w - 360 ? hov.x - 354 : hov.x + 14, top: hov.y + 14, maxWidth: 340, pointerEvents: "none", zIndex: 5, background: "var(--card)", border: "1px solid var(--line2)", borderRadius: 12, padding: "10px 12px", boxShadow: "0 10px 28px rgba(20,24,40,.2)", fontSize: 13, lineHeight: 1.4 }}>
          {tip.map((i) => (
            <div key={i} style={{ marginTop: i === tip[0] ? 0 : 8 }}>
              <b style={{ color: "var(--blue)" }}>Step {i + 1}</b> · <b>{events[i].title_plain}</b>
              <div className="muted" style={{ fontSize: 12.5 }}>{words(events[i])}</div>
            </div>
          ))}
        </div>
      )}
    </div>
  );
}
