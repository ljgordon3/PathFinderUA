"""Generate the Milestone 3 metrics tables from repository data (stdlib only).

  python scripts/metrics_report.py [--ref main] [--out FILE]
      Print Markdown for: coverage trend, code-quality indicator, delivery and
      deployment frequency.

  python scripts/metrics_report.py record LABEL BACKEND_JSON FRONTEND_JSON
      Append a row to docs/metrics/coverage-history.csv from coverage reports
      (coverage.py JSON and Vitest json-summary), stamped with HEAD and today's date.

Inputs: docs/metrics/coverage-history.csv, docs/metrics/deployments.csv, git history,
and ruff (optional; reported as "not measured" when absent).
"""
import argparse
import csv
import json
import shutil
import subprocess
import sys
from collections import Counter
from datetime import date, datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
HISTORY = ROOT / "docs/metrics/coverage-history.csv"
DEPLOYMENTS = ROOT / "docs/metrics/deployments.csv"
LINES_TARGET, BRANCHES_TARGET = 80.0, 75.0
COMPLEXITY_LIMIT = 10
COMPLEXITY_BASELINE = 2  # functions over the limit at Milestone 3 start; must not grow


def git(*args: str) -> str:
    return subprocess.run(["git", *args], cwd=ROOT, text=True, capture_output=True, check=True).stdout.strip()


def read_rows(path: Path) -> list[dict]:
    if not path.exists():
        return []
    with path.open(newline="", encoding="utf-8") as handle:
        return list(csv.DictReader(handle))


def ruff_findings(*extra: str) -> list[dict] | None:
    if not shutil.which("ruff"):
        return None
    result = subprocess.run(
        ["ruff", "check", ".", "--no-cache", "--output-format", "json", *extra],
        cwd=ROOT, text=True, capture_output=True,
    )
    return json.loads(result.stdout or "[]")


def coverage_section() -> str:
    rows = read_rows(HISTORY)
    lines = ["## Coverage trend", "",
             f"Targets: {LINES_TARGET:.0f}% lines and {BRANCHES_TARGET:.0f}% branches per scope.", "",
             "| Point | Date | Commit | Backend lines | Backend branches | Frontend lines | Frontend branches |",
             "| --- | --- | --- | --- | --- | --- | --- |"]
    previous = None
    for row in rows:
        values = [float(row[k]) for k in ("backend_lines_pct", "backend_branches_pct", "frontend_lines_pct", "frontend_branches_pct")]
        cells = []
        for index, value in enumerate(values):
            delta = "" if previous is None else f" ({value - previous[index]:+.2f})"
            cells.append(f"{value:.2f}%{delta}")
        lines.append(f"| {row['label']} | {row['date']} | `{row['commit']}` | " + " | ".join(cells) + " |")
        previous = values
    if not rows:
        lines.append("| (none recorded) | | | | | | |")
    lines += ["", f"{len(rows)} point(s) recorded. Add one with `python scripts/metrics_report.py record LABEL BACKEND_JSON FRONTEND_JSON`."]
    return "\n".join(lines)


def quality_section() -> tuple[str, bool | None]:
    lint = ruff_findings()
    complexity = ruff_findings("--isolated", "--select", "C901", "--config", f"lint.mccabe.max-complexity={COMPLEXITY_LIMIT}")
    rows = read_rows(HISTORY)
    latest = rows[-1] if rows else None
    cov_ok = None
    if latest:
        cov_ok = (float(latest["backend_lines_pct"]) >= LINES_TARGET and float(latest["backend_branches_pct"]) >= BRANCHES_TARGET
                  and float(latest["frontend_lines_pct"]) >= LINES_TARGET and float(latest["frontend_branches_pct"]) >= BRANCHES_TARGET)
    table = ["## Code-quality indicator", "",
             "| Indicator | Value | Target | Status |", "| --- | --- | --- | --- |"]
    checks = []
    if lint is None:
        table.append("| Lint findings (ruff E4,E7,E9,F) | not measured (ruff missing) | 0 | n/a |")
    else:
        # Re-run with the repository config so the count matches the CI check.
        ok = len(lint) == 0
        checks.append(ok)
        table.append(f"| Lint findings (ruff, CI ruleset) | {len(lint)} | 0 | {'pass' if ok else 'FAIL'} |")
    if complexity is None:
        table.append(f"| Python functions with McCabe complexity > {COMPLEXITY_LIMIT} | not measured | <= {COMPLEXITY_BASELINE} (no growth) | n/a |")
    else:
        ok = len(complexity) <= COMPLEXITY_BASELINE
        checks.append(ok)
        names = ", ".join(f"`{Path(f['filename']).relative_to(ROOT).as_posix()}:{f['message'].split('`')[1]}`" for f in complexity) or "none"
        table.append(f"| Python functions with McCabe complexity > {COMPLEXITY_LIMIT} | {len(complexity)} ({names}) | <= {COMPLEXITY_BASELINE} (no growth) | {'pass' if ok else 'FAIL'} |")
    if latest:
        checks.append(bool(cov_ok))
        table.append(f"| Coverage at latest recorded point ({latest['label']}) | backend {float(latest['backend_lines_pct']):.2f}%/{float(latest['backend_branches_pct']):.2f}%, frontend {float(latest['frontend_lines_pct']):.2f}%/{float(latest['frontend_branches_pct']):.2f}% | >= {LINES_TARGET:.0f}% / {BRANCHES_TARGET:.0f}% | {'pass' if cov_ok else 'FAIL'} |")
    table.append("| TypeScript strict compile, tests, build | measured by CI (`Lint`, `Frontend tests and build`) | green | see CI |")
    overall = all(checks) if checks else None
    verdict = "n/a" if overall is None else ("PASS" if overall else "FAIL")
    table += ["", f"Quality gate (measured rows above): **{verdict}**."]
    return "\n".join(table), overall


def delivery_section(ref: str) -> str:
    merges = []
    for line in git("log", ref, "--first-parent", "--format=%cI\t%s").splitlines():
        stamp, _, subject = line.partition("\t")
        if subject.startswith("Merge pull request #"):
            merges.append((datetime.fromisoformat(stamp), subject))
    out = ["## Delivery and deployment frequency", ""]
    if merges:
        first, last = min(m[0] for m in merges), max(m[0] for m in merges)
        weeks = max((last - first).days / 7, 1)
        per_week = Counter(f"{m[0].isocalendar().year}-W{m[0].isocalendar().week:02d}" for m in merges)
        out += [f"- Pull requests merged to `{ref}`: **{len(merges)}** between {first.date()} and {last.date()} "
                f"(about {len(merges) / weeks:.2f} per week over {weeks:.1f} weeks).",
                "- Merges per ISO week: " + ", ".join(f"{k}: {v}" for k, v in sorted(per_week.items())) + "."]
    else:
        out.append(f"- No pull-request merges found on `{ref}`.")
    tags = git("for-each-ref", "--sort=creatordate", "--format=%(refname:short) %(creatordate:short)", "refs/tags").splitlines()
    out.append("- Release tags: " + (", ".join(tags) if tags else "none") + ".")
    deployments = read_rows(DEPLOYMENTS)
    ok = [d for d in deployments if d.get("result", "").lower() == "success"]
    if deployments:
        first = min(datetime.fromisoformat(d["deployed_at_utc"].replace("Z", "+00:00")) for d in deployments)
        span = max((datetime.now(timezone.utc) - first).days / 7, 1)
        out.append(f"- Recorded deployments: **{len(deployments)}** ({len(ok)} successful), "
                   f"about {len(ok) / span:.2f} successful per week since {first.date()}.")
    else:
        out.append("- Recorded deployments: **0**. No public deployment has been recorded in `docs/metrics/deployments.csv`; "
                   "until one is, delivery frequency is measured by merges to `main`.")
    return "\n".join(out)


def record(label: str, backend_path: str, frontend_path: str) -> None:
    backend = json.loads(Path(backend_path).read_text(encoding="utf-8"))["totals"]
    frontend = json.loads(Path(frontend_path).read_text(encoding="utf-8"))["total"]
    row = [label, date.today().isoformat(), git("rev-parse", "--short", "HEAD"),
           f"{backend['percent_statements_covered']:.2f}", f"{backend['percent_branches_covered']:.2f}",
           f"{frontend['lines']['pct']:.2f}", f"{frontend['branches']['pct']:.2f}",
           "recorded by scripts/metrics_report.py record"]
    with HISTORY.open("a", newline="", encoding="utf-8") as handle:
        csv.writer(handle, lineterminator="\n").writerow(row)
    print("Recorded:", ", ".join(row))


def main() -> int:
    if len(sys.argv) > 1 and sys.argv[1] == "record":
        if len(sys.argv) != 5:
            print(__doc__)
            return 2
        record(*sys.argv[2:])
        return 0
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--ref", default="main")
    parser.add_argument("--out")
    args = parser.parse_args()
    quality, _ = quality_section()
    stamp = f"Generated {datetime.now(timezone.utc):%Y-%m-%d %H:%M UTC} from commit `{git('rev-parse', '--short', 'HEAD')}`."
    report = "\n\n".join([stamp, coverage_section(), quality, delivery_section(args.ref)]) + "\n"
    if args.out:
        Path(args.out).write_text(report, encoding="utf-8")
    print(report)
    return 0


if __name__ == "__main__":
    sys.exit(main())
