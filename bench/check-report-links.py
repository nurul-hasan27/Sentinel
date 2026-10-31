"""bench/check-report-links.py — every path named in a report must exist (P09 plan check "Report").
Plain English: a report may only point at files that are really there. Usage: python3 bench/check-report-links.py docs/reports/FINAL-REPORT.md"""
import re, sys, pathlib
root = pathlib.Path(__file__).resolve().parent.parent
bad = n = 0
for f in sys.argv[1:]:
    for m in re.finditer(r"`((?:evidence|docs|stories|blocks|bench|patches|daemons)/[^`\s]+?)`", pathlib.Path(f).read_text()):
        p = m.group(1).rstrip("/.,;:)")
        n += 1
        if not (root / p).exists() and not list(root.glob(p)):
            bad += 1; print("MISSING", f, p)
print(f"{n} paths checked, {bad} missing"); sys.exit(1 if bad else 0)
