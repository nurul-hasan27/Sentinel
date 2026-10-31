/** kit.tsx — shared building blocks for every console screen (page header, sections, chips, stats, loaders).
 *  Plain English: the canvas design turned into small React pieces, so every page looks and loads the same way.
 *  Links: src/styles.css, docs/adr/0054-console-from-canvas.md */
import { useEffect, useRef, useState, type CSSProperties, type ReactNode } from "react";

export type Status = "built" | "prototype" | "planned";
export type Tone = "blue" | "sig" | "tru" | "shi" | "lif" | "fac" | "sca" | "obs" | "cor" | "ok" | "bad" | "warn" | "mute";

/** CSS colour vars for a tone: main, tint, ink. */
export const tone = (t: Tone) => t === "mute" ? { c: "var(--muteI)", t: "var(--muteT)", i: "var(--muteI)" }
  : t === "blue" ? { c: "var(--blue)", t: "var(--blueT)", i: "var(--blue)" } : { c: `var(--${t})`, t: `var(--${t}T)`, i: `var(--${t}I)` };

/** Plane name (as in block ids and traces) to its tone. */
export const planeTone = (p: string): Tone => ({ signal: "sig", trust: "tru", shield: "shi", lifecycle: "lif", facility: "fac", scale: "sca", observe: "obs", core: "cor", fault: "bad", system: "mute" } as Record<string, Tone>)[p] ?? "mute";

/** Page header: eyebrow, a title with one highlighted word, a lede. */
export function PageHead({ eyebrow, title, highlight, hl = "fac", after, lede, children, eyebrowTone = "blue" }:
  { eyebrow: string; title: string; highlight?: string; hl?: Tone; after?: string; lede?: ReactNode; children?: ReactNode; eyebrowTone?: Tone }) {
  return (
    <header className="rise" style={{ maxWidth: 920 }}>
      <div className="eyebrow" style={{ color: tone(eyebrowTone).i }}>{eyebrow}</div>
      <h1 className="h1">{title}{highlight && <> <span className="pill-word" style={{ background: tone(hl).c, color: hl === "fac" || hl === "lif" ? "#191918" : "#fff" }}>{highlight}</span></>}{after && <> {after}</>}</h1>
      {lede && <p className="lede">{lede}</p>}
      {children}
    </header>
  );
}

/** A titled section with an eyebrow and optional right-hand slot. */
export function Section({ id, eyebrow, title, right, children, first, eyebrowTone = "blue", lede, testid }:
  { id?: string; eyebrow?: string; title?: ReactNode; right?: ReactNode; children?: ReactNode; first?: boolean; eyebrowTone?: Tone; lede?: ReactNode; testid?: string }) {
  return (
    <section id={id} className={`section${first ? " first" : ""}`} data-testid={testid}>
      {(eyebrow || title || right) && (
        <div style={{ display: "flex", alignItems: "end", justifyContent: "space-between", gap: 16, flexWrap: "wrap", marginBottom: 18 }}>
          <div style={{ minWidth: 0 }}>
            {eyebrow && <div className="eyebrow" style={{ color: tone(eyebrowTone).i }}>{eyebrow}</div>}
            {title && <h2 className="h2">{title}</h2>}
          </div>
          {right}
        </div>
      )}
      {lede && <p className="lede" style={{ marginBottom: 18, fontSize: 15.5 }}>{lede}</p>}
      {children}
    </section>
  );
}

export function Chip({ kind, children, style, testid }: { kind?: Status | "ok" | "bad" | "fail" | "warn" | "blue" | "emu"; children: ReactNode; style?: CSSProperties; testid?: string }) {
  return <span className={`chip ${kind ?? ""}`} style={style} data-testid={testid}>{children}</span>;
}
export const StatusChip = ({ s }: { s: Status }) => <Chip kind={s}>{s}</Chip>;
export const Emulated = () => <Chip kind="emu">EMULATED · NOT REAL HARDWARE</Chip>;

export function Dot({ t, size = 10 }: { t: Tone; size?: number }) { return <span className="dot" style={{ width: size, height: size, background: tone(t).c }} />; }

export function Stat({ value, label, sub, t, testid, className = "" }: { value: ReactNode; label: ReactNode; sub?: ReactNode; t?: Tone; testid?: string; className?: string }) {
  return (
    <div className={`stat lift ${className}`} data-testid={testid} style={t ? { boxShadow: `inset 0 3px 0 ${tone(t).c}` } : undefined}>
      <div className="v" style={t ? { color: tone(t).i } : undefined}>{value}</div>
      <div className="l">{label}</div>
      {sub && <div className="s">{sub}</div>}
    </div>
  );
}

/** Horizontal bar, animated from 0 to pct. */
export function Bar({ pct, t = "blue", h = 8 }: { pct: number; t?: Tone; h?: number }) {
  return <div className="bar" style={{ height: h }}><i style={{ width: `${Math.max(0, Math.min(100, pct))}%`, background: tone(t).c }} /></div>;
}

export function Skeleton({ h = 16, w = "100%", r = 12, style }: { h?: number; w?: number | string; r?: number; style?: CSSProperties }) {
  return <div className="skel" style={{ height: h, width: w, borderRadius: r, ...style }} aria-hidden="true" />;
}
/** Placeholder for a page while its code or data loads: header lines plus cards. */
export function PageSkeleton({ cards = 6 }: { cards?: number }) {
  return (
    <div className="page" aria-busy="true" aria-label="Loading">
      <Skeleton h={14} w={180} />
      <Skeleton h={46} w="min(680px, 90%)" style={{ marginTop: 14 }} />
      <Skeleton h={18} w="min(820px, 95%)" style={{ marginTop: 14 }} />
      <div className="grid g260" style={{ marginTop: 32 }}>
        {Array.from({ length: cards }, (_, i) => <Skeleton key={i} h={140} r={20} />)}
      </div>
    </div>
  );
}
export function CardsSkeleton({ n = 3, h = 120 }: { n?: number; h?: number }) {
  return <div className="grid g260">{Array.from({ length: n }, (_, i) => <Skeleton key={i} h={h} r={20} />)}</div>;
}
export function Spinner({ label }: { label?: string }) { return <span className="row small muted" style={{ gap: 8 }}><span className="spinner" />{label}</span>; }
export function ErrorBox({ error, testid }: { error: unknown; testid?: string }) { return <div className="errbox" role="alert" data-testid={testid}>{String(error instanceof Error ? error.message : error)}</div>; }
export function Empty({ children, testid }: { children: ReactNode; testid?: string }) { return <div className="empty" data-testid={testid}>{children}</div>; }

/** Where a number came from; shown under boards so every figure can be traced. */
export function Source({ children }: { children: ReactNode }) { return <p className="footnote">Source: {children}</p>; }

/** Counts up to a number when it scrolls into view (respects reduced motion). */
export function CountUp({ to, decimals = 0, suffix = "" }: { to: number; decimals?: number; suffix?: string }) {
  const [v, setV] = useState(0);
  const ref = useRef<HTMLSpanElement>(null);
  useEffect(() => {
    const reduce = typeof matchMedia === "function" && matchMedia("(prefers-reduced-motion: reduce)").matches;
    if (reduce || typeof IntersectionObserver === "undefined") { setV(to); return; }
    let raf = 0;
    const io = new IntersectionObserver(([e]) => {
      if (!e.isIntersecting) return;
      io.disconnect();
      const t0 = performance.now();
      const step = (t: number) => { const k = Math.min(1, (t - t0) / 900); setV(to * (1 - Math.pow(1 - k, 3))); if (k < 1) raf = requestAnimationFrame(step); };
      raf = requestAnimationFrame(step);
    });
    if (ref.current) io.observe(ref.current);
    return () => { io.disconnect(); cancelAnimationFrame(raf); };
  }, [to]);
  return <span ref={ref}>{v.toLocaleString("en-US", { minimumFractionDigits: decimals, maximumFractionDigits: decimals })}{suffix}</span>;
}

/** Numbered step row used for compact run logs: number, title, status chip, short result. */
export function StepRow({ n, title, result, status = "ok", testid }: { n: number | string; title: ReactNode; result?: ReactNode; status?: "ok" | "fail" | "skipped" | "warn" | "pending"; testid?: string }) {
  const k = status === "ok" ? "ok" : status === "fail" ? "bad" : status === "warn" || status === "pending" ? "warn" : undefined;
  return (
    <div className="row" data-testid={testid} style={{ gap: 14, alignItems: "flex-start", padding: "12px 0", borderBottom: "1px solid var(--line)", flexWrap: "nowrap" }}>
      <span className="mono faint" style={{ width: 26, flex: "none", paddingTop: 2 }}>{String(n).padStart(2, "0")}</span>
      <div style={{ flex: 1, minWidth: 0 }}>
        <div style={{ fontWeight: 600, fontSize: 14.5 }}>{title}</div>
        {result && <div className="small muted" style={{ marginTop: 2, overflowWrap: "anywhere" }}>{result}</div>}
      </div>
      <Chip kind={k as never}>{status}</Chip>
    </div>
  );
}
