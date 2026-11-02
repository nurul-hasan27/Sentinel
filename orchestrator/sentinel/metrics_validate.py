"""metrics_validate.py — run the three independent checkers of a /metrics page: promtool, the OpenMetrics validator and the prometheus_client parser.
Plain English: three different programs written by others read the BMC's page of numbers; each must accept it. A checker that is not installed is
reported as "not run", never as passed. Links: blocks/observe/metrics-check/README.md, bench/check-metrics-pages.py, P09 DEVIATIONS 14."""
from __future__ import annotations
import shutil, subprocess
from dataclasses import dataclass
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
OM_VALIDATOR = ROOT / "bench" / ".cache" / "openmetricsvalidator"   # built by bench/build-om-validator.sh (prometheus/OpenMetrics, Apache-2.0)


@dataclass
class Verdict:
    checker: str
    ran: bool
    ok: bool
    detail: str


def _promtool(text: str) -> Verdict:
    exe = shutil.which("promtool")
    if not exe:
        return Verdict("promtool check metrics", False, False, "promtool not installed")
    # The verdict is promtool's parse (--extended --lint=none: exit 1 on any format error). promtool reads Prometheus text format, so its default
    # lint reports "no help text" for every OpenMetrics counter (HELP sits on the family name, samples end in _total): recorded as a note, not a failure.
    r = subprocess.run([exe, "check", "metrics", "--extended", "--lint=none"], input=text, capture_output=True, text=True, timeout=30)
    lint = subprocess.run([exe, "check", "metrics"], input=text, capture_output=True, text=True, timeout=30)
    notes = [l for l in (lint.stdout + lint.stderr).splitlines() if l.strip()]
    if r.returncode != 0:
        return Verdict("promtool check metrics", True, False, (r.stdout + r.stderr).strip()[:400])
    return Verdict("promtool check metrics", True, True, f"parsed; {len(notes)} lint note(s)" + (f" ({notes[0]} ...; OpenMetrics counter HELP is on the family name)" if notes else ""))


def _om_validator(text: str) -> Verdict:
    if not OM_VALIDATOR.exists():
        return Verdict("OpenMetrics validator", False, False, f"not built ({OM_VALIDATOR.relative_to(ROOT)})")
    r = subprocess.run([str(OM_VALIDATOR)], input=text, capture_output=True, text=True, timeout=30)
    return Verdict("OpenMetrics validator", True, r.returncode == 0, (r.stdout + r.stderr).strip()[:400])


def _prom_client(text: str) -> Verdict:
    try:
        from prometheus_client.openmetrics.parser import text_string_to_metric_families
    except ImportError:
        return Verdict("prometheus_client OpenMetrics parser", False, False, "prometheus-client not installed")
    try:
        fams = list(text_string_to_metric_families(text))
        return Verdict("prometheus_client OpenMetrics parser", True, True, f"{len(fams)} families")
    except Exception as e:  # the parser raises ValueError (and sometimes others) on anything it does not accept
        return Verdict("prometheus_client OpenMetrics parser", True, False, f"{type(e).__name__}: {e}"[:400])


def validate_page(text: str) -> list[Verdict]:
    """All three checkers on one page, in a fixed order."""
    return [_promtool(text), _om_validator(text), _prom_client(text)]


def broken_variant(text: str) -> str:
    """A page that every checker must refuse: the closing '# EOF' removed and one sample given a non-number value. Used only as a negative test."""
    lines = [l for l in text.splitlines() if l.strip() != "# EOF"]
    for i, l in enumerate(lines):
        if l and not l.startswith("#"):
            name = l.split()[0]
            lines[i] = f"{name} not-a-number"
            break
    return "\n".join(lines) + "\n"
