#!/usr/bin/env bash
# Simulate a grader: clone the repository into an empty temp directory, follow
# the documented setup, and run every automated check. Prints a Markdown table
# suitable for pasting into evidence.
#
#   bash scripts/fresh_clone_check.sh [repo-url-or-path] [branch-or-tag]
#
# Defaults: https://github.com/ljgordon3/PathFinderUA.git and main.
# Environment overrides:
#   PY=/path/to/python   Python 3.11+ (needed on Cygwin, which has no `py`)
#   SKIP_E2E=1           skip Playwright (ports 8000 and 5173 must be free otherwise)
#   SKIP_DOCKER=1        skip the container test (also skipped if Docker is not running)
#   KEEP_WORK=1          keep the temporary clone for inspection
#   EVIDENCE_OUT=file    also write the result table to this file
set -uo pipefail

REPO="${1:-https://github.com/ljgordon3/PathFinderUA.git}"
REF="${2:-main}"
WORK="$(mktemp -d)"
if [ "${KEEP_WORK:-0}" != "1" ]; then trap 'rm -rf "$WORK"' EXIT; fi

RESULTS=()
FAILED=0

run() { # run <label> <command...>: record PASS/FAIL and keep going
  local label="$1"; shift
  echo; echo "=== $label"
  local start=$SECONDS
  "$@"
  local code=$?
  local seconds=$((SECONDS - start))
  if [ "$code" -eq 0 ]; then
    RESULTS+=("| $label | PASS | ${seconds}s |")
  else
    RESULTS+=("| $label | FAIL (exit $code) | ${seconds}s |"); FAILED=1
  fi
  return 0
}

skip() { RESULTS+=("| $1 | skipped ($2) | - |"); }

echo "Cloning $REPO ($REF) into $WORK/repo"
git clone --quiet --branch "$REF" "$REPO" "$WORK/repo" || { echo "clone failed"; exit 2; }
cd "$WORK/repo" || exit 2
COMMIT="$(git rev-parse HEAD)"

PYBIN="${PY:-}"
if [ -z "$PYBIN" ]; then
  for candidate in python3 python; do
    if command -v "$candidate" >/dev/null 2>&1; then PYBIN="$candidate"; break; fi
  done
fi
[ -n "$PYBIN" ] || { echo "No Python found; set PY=/full/path/to/python"; exit 2; }

backend_setup() {
  "$PYBIN" -m venv backend/.venv || return 1
  local candidate=backend/.venv/bin/python
  [ -x "$candidate" ] || candidate=backend/.venv/Scripts/python.exe
  "$candidate" -m pip install -q -r backend/requirements.txt || return 1
  VENV_PY="$candidate"   # set only when installation succeeded
}

run "Backend: create venv, install requirements" backend_setup
if [ -n "${VENV_PY:-}" ]; then
  run "Backend: pytest + coverage (80% lines)" "$VENV_PY" -m pytest -q backend/tests --cov=backend/app --cov-branch --cov-fail-under=80
else
  skip "Backend: pytest + coverage (80% lines)" "no venv"
fi
run "Frontend: npm ci" npm ci
run "Frontend: lint" npm run lint
run "Frontend: unit tests + coverage" npm run test:coverage
run "Frontend: production build" npm run build

if [ "${SKIP_E2E:-0}" = "1" ]; then
  skip "Browser: Playwright scenarios" "SKIP_E2E=1"
else
  run "Browser: install Chromium" npx playwright install chromium
  run "Browser: Playwright scenarios" npm run test:e2e
fi

if [ "${SKIP_DOCKER:-0}" = "1" ]; then
  skip "Docker: build, start, smoke test" "SKIP_DOCKER=1"
elif [ ! -f compose.yaml ]; then
  skip "Docker: build, start, smoke test" "no compose.yaml on this ref"
elif ! docker info >/dev/null 2>&1; then
  skip "Docker: build, start, smoke test" "Docker not running"
else
  run "Docker: build, start, smoke test" bash scripts/docker_smoke.sh
fi

REPORT="# Fresh-clone verification

- Repository: $REPO
- Ref: $REF
- Commit: $COMMIT
- Host: $(uname -srm)
- Python: $("$PYBIN" --version 2>&1) | Node: $(node --version 2>&1) | Docker: $(docker --version 2>&1 | head -1)
- Date (UTC): $(date -u +%Y-%m-%dT%H:%M:%SZ)

| Step | Result | Time |
| --- | --- | --- |
$(printf '%s\n' "${RESULTS[@]}")

Overall: $([ "$FAILED" -eq 0 ] && echo PASS || echo FAIL)"

echo; echo "$REPORT"
if [ -n "${EVIDENCE_OUT:-}" ]; then
  # Resolve relative paths against the directory the user started in, not the clone.
  case "$EVIDENCE_OUT" in /*|[A-Za-z]:*) OUT="$EVIDENCE_OUT" ;; *) OUT="$OLDPWD/$EVIDENCE_OUT" ;; esac
  echo "$REPORT" > "$OUT" && echo "Wrote $OUT"
fi
exit "$FAILED"
