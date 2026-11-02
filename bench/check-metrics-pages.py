#!/usr/bin/env python3
"""check-metrics-pages.py — every given /metrics page must pass promtool, the OpenMetrics validator and prometheus_client; a broken copy of the first must fail all three.
Plain English: the gate behind `make verify` for the monitoring page. Exit 1 if a real page is refused, a broken page is accepted, or a checker is missing.
Links: orchestrator/sentinel/metrics_validate.py, P09 DEVIATIONS 14. Usage: check-metrics-pages.py page.prom [page.prom ...]"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "orchestrator"))
from sentinel.metrics_validate import broken_variant, validate_page  # noqa: E402


def main(paths: list[str]) -> int:
    bad = 0
    if not paths:
        print("no pages given"); return 1
    for p in paths:
        for v in validate_page(Path(p).read_text()):
            state = "PASS" if v.ok else ("NOT RUN" if not v.ran else "FAIL")
            print(f"{state:7} {v.checker:40} {Path(p).name}  {v.detail.splitlines()[0] if v.detail else ''}")
            bad += state != "PASS"
    for v in validate_page(broken_variant(Path(paths[0]).read_text())):
        state = "REFUSED" if (v.ran and not v.ok) else ("NOT RUN" if not v.ran else "ACCEPTED")
        print(f"{state:8} {v.checker:40} broken copy of {Path(paths[0]).name}  {v.detail.splitlines()[0] if v.detail else ''}")
        bad += state != "REFUSED"
    print("RESULT:", "all real pages accepted by all three checkers; the broken page refused by all three" if bad == 0 else f"{bad} problem(s)")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
