"""Enforce coverage targets and publish a summary table.

Usage: python scripts/coverage_gate.py backend|frontend [path-to-report.json]

Targets match docs/qa-plan.md: 80% lines and 75% branches per scope.
Backend reads coverage.py JSON (pytest-cov --cov-report=json); frontend reads
Vitest's json-summary. Writes a Markdown table to the GitHub Actions job
summary when GITHUB_STEP_SUMMARY is set. Exits 1 when a target is missed.
"""
import json
import os
import sys
from pathlib import Path

LINES_TARGET = 80.0
BRANCHES_TARGET = 75.0
DEFAULT_REPORTS = {
    "backend": "coverage/backend-coverage.json",
    "frontend": "coverage/frontend/coverage-summary.json",
}


def read_percentages(scope: str, report: dict) -> tuple[float, float]:
    if scope == "backend":
        totals = report["totals"]
        return totals["percent_statements_covered"], totals["percent_branches_covered"]
    total = report["total"]
    return total["lines"]["pct"], total["branches"]["pct"]


def main(argv: list[str]) -> int:
    if len(argv) < 2 or argv[1] not in DEFAULT_REPORTS:
        print(__doc__)
        return 2
    scope = argv[1]
    path = Path(argv[2] if len(argv) > 2 else DEFAULT_REPORTS[scope])
    lines, branches = read_percentages(scope, json.loads(path.read_text(encoding="utf-8")))
    ok = lines >= LINES_TARGET and branches >= BRANCHES_TARGET
    row = (
        f"| {scope} | {lines:.2f}% (target {LINES_TARGET:.0f}%) "
        f"| {branches:.2f}% (target {BRANCHES_TARGET:.0f}%) | {'pass' if ok else 'FAIL'} |"
    )
    table = "| Scope | Lines | Branches | Result |\n| --- | --- | --- | --- |\n" + row
    print(table)
    summary = os.environ.get("GITHUB_STEP_SUMMARY")
    if summary:
        with open(summary, "a", encoding="utf-8") as handle:
            handle.write(f"### {scope.capitalize()} coverage\n\n{table}\n\n")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv))
