/** Shell.tsx — the glass two-level navigation, the honesty badges and the theme switch around every screen.
 *  Plain English: the top bar picks a section, the second bar picks a page inside it; the EMULATED badge is always visible.
 *  Links: src/shell/routes.tsx, src/styles.css */
import { useEffect, useState, type ReactNode } from "react";
import { STATIC, STATIC_NOTE } from "../api";
import { SECTIONS, locate, preload } from "./routes";
import { Dot } from "../ui/kit";

function Logo() {
  return (
    <svg viewBox="0 0 48 48" width="30" height="30" aria-hidden="true"><path d="M24 4l16 6v12c0 10-7 17-16 22C15 39 8 32 8 22V10z" fill="#02093a" /><path d="M24 4l16 6v12c0 10-7 17-16 22z" fill="#1b2560" /><circle cx="24" cy="22" r="7" fill="#ffb110" /><circle cx="24" cy="22" r="3" fill="#02093a" /><circle cx="26" cy="20" r="1.2" fill="#fff" /></svg>
  );
}

function getTheme(): "light" | "dark" { return document.documentElement.dataset.theme === "dark" ? "dark" : "light"; }
function ThemeToggle() {
  const [t, setT] = useState(getTheme);
  const flip = () => {
    const n = t === "dark" ? "light" : "dark";
    document.documentElement.dataset.theme = n; setT(n);
    try { localStorage.setItem("sentinel-theme", n); } catch { /* storage may be blocked */ }
  };
  return (
    <button className="theme-toggle gbtn" type="button" onClick={flip} aria-label="Switch light or dark theme" aria-pressed={t === "dark"}>
      <span className="knob">
        {t === "dark"
          ? <svg viewBox="0 0 24 24" width="14" height="14" aria-hidden="true"><path d="M20 14.5A8 8 0 0 1 9.5 4a8 8 0 1 0 10.5 10.5z" fill="#ffd27a" /></svg>
          : <svg viewBox="0 0 24 24" width="14" height="14" aria-hidden="true"><circle cx="12" cy="12" r="5" fill="#ffb110" /><path d="M12 2v2M12 20v2M2 12h2M20 12h2M4.9 4.9l1.4 1.4M17.7 17.7l1.4 1.4M4.9 19.1l1.4-1.4M17.7 6.3l1.4-1.4" stroke="#ffb110" strokeWidth="2" strokeLinecap="round" /></svg>}
      </span>
    </button>
  );
}

export default function Shell({ pageKey, children }: { pageKey: string; children: ReactNode }) {
  const { section, page } = locate(pageKey);
  const active = section?.key ?? (pageKey === "present" ? "" : "overview");
  const sub = section && section.pages.length > 0 ? section : undefined;
  useEffect(() => { window.scrollTo({ top: 0 }); }, [pageKey]);
  let lastGroup = "";
  return (
    <>
      <a href="#main" className="btn sm" style={{ position: "absolute", left: -9999 }} onFocus={(e) => (e.currentTarget.style.left = "8px")} onBlur={(e) => (e.currentTarget.style.left = "-9999px")}>Skip to content</a>
      <div className="shell-head">
        <nav className="glass nav1" aria-label="Console sections">
          <a href="#/" className="brand"><Logo /><span>Sentinel</span></a>
          <div className="nav-tabs" role="list">
            {SECTIONS.map((s) => (
              <a key={s.key} role="listitem" className="navl" href={s.href} aria-current={active === s.key ? "page" : undefined}
                 onMouseEnter={() => preload((s.pages[0]?.key) ?? s.key)} onFocus={() => preload((s.pages[0]?.key) ?? s.key)}>{s.label}</a>
            ))}
          </div>
          <a className="btn dark sm gbtn" href="#/present" onMouseEnter={() => preload("present")} aria-current={pageKey === "present" ? "page" : undefined}>
            <svg viewBox="0 0 24 24" width="13" height="13" aria-hidden="true"><path d="M7 5l12 7-12 7z" fill="currentColor" /></svg>Present
          </a>
          <span className="emu-badge wm" data-testid="emulated-banner" title="Everything here runs on an emulated BMC (QEMU)">EMULATED<span className="long"> · NOT REAL HARDWARE</span></span>
          <ThemeToggle />
        </nav>
        {sub && (
          <nav className="glass nav2" aria-label={`Pages in ${sub.label}`}>
            {sub.pages.map((p) => {
              const g = p.group && p.group.label !== lastGroup ? p.group : undefined;
              if (p.group) lastGroup = p.group.label;
              return (
                <span key={p.key} style={{ display: "inline-flex", alignItems: "center" }}>
                  {g && <span className="navgroup"><Dot t={g.t} size={7} />{g.label}</span>}
                  <a className="navl" href={p.href} aria-current={page?.key === p.key ? "page" : undefined} onMouseEnter={() => preload(p.key)} onFocus={() => preload(p.key)}>{p.label}</a>
                </span>
              );
            })}
          </nav>
        )}
      </div>
      {STATIC && <div className="static-note" data-testid="static-banner">{STATIC_NOTE.toUpperCase()}</div>}
      <main id="main" tabIndex={-1} style={{ outline: "none" }}>{children}</main>
    </>
  );
}
