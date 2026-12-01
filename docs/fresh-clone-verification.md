# Fresh-clone and container verification

Two scripts let anyone (a teammate, the TA, CI) prove the project builds and passes from
nothing. Both work in Git Bash, macOS, and Linux; in Cygwin set `PY` to the Windows
`python.exe` (see the README).

## Fresh clone: install, test, build, and containers

```sh
bash scripts/fresh_clone_check.sh                      # clones main from GitHub
bash scripts/fresh_clone_check.sh <repo-url-or-path> <branch-or-tag>
EVIDENCE_OUT=docs/evidence/fresh-clone-run.md bash scripts/fresh_clone_check.sh
```

It clones into a temporary empty directory (so nothing from your working copy leaks in),
creates `backend/.venv`, installs `backend/requirements.txt`, runs `pytest` with the 80%
line gate, then `npm ci`, `npm run lint`, `npm run test:coverage`, `npm run build`,
installs Chromium and runs the Playwright scenarios, and finally runs the Docker smoke test
if Docker is running. It prints a Markdown table of PASS/FAIL per step, and exits
non-zero if any step failed. Ports 8000 and 5173 must be free for the browser step;
set `SKIP_E2E=1` or `SKIP_DOCKER=1` to skip a step.

## Docker only

```sh
bash scripts/docker_smoke.sh
```

Runs `docker compose up --build -d --wait`, then checks, from inside the containers
(so no host Python, Node, or curl is needed), that the reverse proxy forwards
`/api/health`, the frontend serves the React shell, and `/api/courses` through the proxy
returns exactly the courses in `backend/data/courses.json`. It tears the stack down
afterwards (use `KEEP_UP=1` to leave it running) and prints container logs on failure.

To run the browser scenarios against containers, or against the public site:

```sh
PATHFINDER_BASE_URL=http://127.0.0.1:8080 npm run test:e2e
PATHFINDER_BASE_URL=https://<public-frontend-url> npm run test:e2e
```

With `PATHFINDER_BASE_URL` set, Playwright starts no local servers. The scenarios treat the API proxy prefix as optional: local and Docker runs call `/api/courses`, while a hosted frontend that uses `VITE_API_BASE_URL` calls `/courses` on the API origin, and both are accepted. CI runs the first form
in the `Docker build and smoke test` check.

## Reproducibility problems found and fixed

| Problem | Effect on a fresh clone | Fix |
| --- | --- | --- |
| `backend/README.md` and `backend/.env.example` said to `cp .env.example .env`, but nothing in the backend loads a `.env` file | A grader's overrides (for example `ALLOWED_ORIGINS`) are silently ignored | Both now say settings come from the process environment and show how to export them |
| No automated check that the Compose stack works from a clean checkout | A broken image or proxy could ship unnoticed | `scripts/docker_smoke.sh` plus the CI job `Docker build and smoke test` |
| Running the browser scenarios against containers required a hand-written temporary Playwright config | Not repeatable | `PATHFINDER_BASE_URL` in `playwright.config.ts` |
| No single command simulating a grader | Setup problems found only by hand | `scripts/fresh_clone_check.sh` |
| `pathfinder-ua-real-curriculum-update/` (a stale 19-course copy of the data, tests, and docs from Milestone 1, referenced nowhere) was tracked at the repository root | Two datasets and duplicate tests confuse a reader and were excluded by hand from lint and Docker builds | Removed |

## Known remaining risks

- Docker base images use floating tags (`node:22-alpine`, `python:3.12-slim`,
  `nginx:stable-alpine`), so a rebuild months later may pull newer patch versions.
  See the risk register.
- Python and npm dependencies are pinned (`requirements.txt`, `package-lock.json`), but
  transitive Python dependencies are not locked.
- Code formatting (Prettier) is not enforced; three existing files do not conform.

## Recorded runs

Record each real run's output table here or under `docs/evidence/`, with the machine and
commit. Results of runs that have not happened are not listed.
- 2026-11-30 (Windows with Cygwin, Python 3.13.5, Docker 29.9.2), commit `552d147`: all nine steps passed. Full output: [evidence/fresh-clone-run.md](evidence/fresh-clone-run.md).

### Cygwin with Windows Git

If `which git` shows `/cygdrive/c/Program Files/Git/...`, Git is the Windows build and reads `/tmp` as `C:\tmp`, so the script fails at `cd ...: No such file or directory`. Give the script a temporary folder both tools read the same way before running it:

```sh
mkdir -p C:/Users/<you>/fc-tmp
export TMPDIR="C:/Users/<you>/fc-tmp"
export PY="/cygdrive/c/Users/<you>/AppData/Local/Programs/Python/Python313/python.exe"
EVIDENCE_OUT=docs/evidence/fresh-clone-run.md bash scripts/fresh_clone_check.sh
```
