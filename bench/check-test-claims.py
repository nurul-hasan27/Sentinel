#!/usr/bin/env python3
"""check-test-claims.py — every "N passed" a report or VERIFY.md quotes must be found in a saved raw log under evidence/ (P09 deviation 33).
Plain English: a test number in a report is only believed if a saved log file shows the same number. Numbers with no log are listed as UNRESOLVED, never counted as proven.
Usage: check-test-claims.py <doc.md> [...]   (exit 1 if any is unresolved; --list prints resolved ones too). Links: evidence/P09/deviations/track-A/33-*."""
import re, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CLAIM = re.compile(r"(?<![\w.])(\d[\d,]*)\s+(?:tests?\s+)?passed\b|\bPASSED\]\s+(\d[\d,]*)\s+tests?|(\d[\d,]*)\s+tests?\s+from\s+\d+\s+test suites ran", re.I)
LOG_GLOBS = ("**/*.log", "**/*.txt", "**/*.out")


def numbers(text: str) -> set[str]:
    return {next(g for g in m.groups() if g).replace(",", "") for m in CLAIM.finditer(text)}


def log_numbers(evidence: Path) -> dict[str, list[str]]:
    found: dict[str, list[str]] = {}
    for g in LOG_GLOBS:
        for f in evidence.glob(g):
            try:
                text = f.read_text(errors="ignore")
            except OSError:
                continue
            for n in numbers(text):
                found.setdefault(n, []).append(str(f.relative_to(ROOT)) if f.is_relative_to(ROOT) else str(f))
    return found


def check(docs: list[Path], evidence: Path) -> tuple[list[tuple[str, str, str]], list[tuple[str, str]]]:
    """(resolved [(doc, number, first log)], unresolved [(doc, number)])"""
    logs = log_numbers(evidence)
    res, unres = [], []
    for d in docs:
        for n in sorted(numbers(d.read_text()), key=int):
            (res.append((d.name, n, logs[n][0])) if n in logs else unres.append((d.name, n)))
    return res, unres


def main(argv: list[str]) -> int:
    show = "--list" in argv
    docs = [Path(a) for a in argv if not a.startswith("--")]
    if not docs:
        print(__doc__); return 2
    res, unres = check(docs, ROOT / "evidence")
    if show:
        for d, n, f in res: print(f"RESOLVED   {d}: {n} passed -> {f}")
    for d, n in unres: print(f"UNRESOLVED {d}: {n} passed (no saved log shows this number)")
    print(f"{len(res)} test numbers resolve to a saved log, {len(unres)} do not")
    return 1 if unres else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
