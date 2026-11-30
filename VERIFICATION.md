# Final verification guide (Milestone 3)

Use the commit or tag under review. Teammate approval and independent-machine verification are recorded separately (last section). Verifying the public site does not replace reproducing the project locally; do both. The milestone-1 tag preserves the earlier semester-planning version.

## Public deployment record

| Item | Value |
| --- | --- |
| Frontend URL | https://pathfinderua.onrender.com |
| API URL | https://pathfinderua-api.onrender.com (health check: <https://pathfinderua-api.onrender.com/health>) |
| Deployed commit | `dd1eae050de036c95da6666853609860f864f81f` (merge of pull request #7 on `main`) |
| Deployed at (UTC) | Frontend 2026-11-30 17:42:06; API 2026-11-30 17:42:48 (from the Render deployment history) |
| Verified by / date | Logan Gordon, 2026-11-30 (see below); evidence in [public-deployment-check.md](docs/evidence/public-deployment-check.md) |

Browser check of the public site, 2026-11-30 (Claude-assisted browser session, run for Logan Gordon): the frontend loaded; the API returned `{"status":"ok"}` at `/health` and 57 courses at `/courses`; choosing Robotics and marking CS 338, CS 301, and ECE 383 completed produced all three recommendation tiers with CS 460 Strongly recommended; the page made successful requests to `/courses`, `/careers`, `/eligibility`, and `/roadmap` on the API origin, and the browser showed no CORS errors. The six Playwright browser scenarios also passed against the public frontend (`PATHFINDER_BASE_URL=https://pathfinderua.onrender.com npm run test:e2e`, 6 passed in 20.5 s, run from a Windows/Cygwin clone of `main` at the deployed commit). These cover setup, compare, save, persistence, export, and profile deletion on the live site.

Local Docker check, 2026-11-30 (`docker compose up`, `http://localhost:8080`): the section E walkthrough (steps 1 to 6, including the required-course check) passed.

Keep the README's live-site link in sync with this table. See [deployment](docs/deployment.md) for hosting steps. The free API tier may need up to a minute to wake: open `<API URL>/health` first and wait for `{"status":"ok"}`.

## A. Verify the public site

1. Open the frontend URL and complete the walkthrough in section E (setup, recommendations, save, compare, export, reload).
2. In the browser's network tab, confirm requests go to the API URL and return 200 with no CORS or mixed-content errors.
3. Optional: from a local checkout with `npm install` and `npx playwright install chromium`, run the same browser scenarios against the live site: `PATHFINDER_BASE_URL=<frontend URL> npm run test:e2e`.

## B. Reproduce locally without Docker

Install Git, Python 3.11+, and Node.js 22.12+. Then run:

```powershell
git clone https://github.com/ljgordon3/PathFinderUA.git
cd PathFinderUA
cd backend
python -m venv .venv
.venv\Scripts\python.exe -m pip install -r requirements.txt
cd ..
npm.cmd install
```

On macOS/Linux, use `python3 -m venv .venv`, `.venv/bin/python -m pip install -r requirements.txt`, and `npm install`. No `.env` file or database is needed with the default settings.

On Windows, follow the "Windows with Cygwin" or "Windows with Git Bash" steps in the [README](README.md). The two shells use different paths to the same Python: `/cygdrive/c/...` in Cygwin and `/c/...` in Git Bash. Use `.venv/Scripts/python.exe` for backend commands in both. Run `npm install` from the repository root before `npm run dev`, `npm test`, or `npm run test:e2e`; skipping it causes `Cannot find package '@vitejs/plugin-react'`.

On a fresh machine, also install the browser used by the end-to-end tests once: `npx playwright install chromium`.

Run the application in two terminals. In the first, run `cd backend` and `.venv\Scripts\python.exe -m uvicorn app.main:app --host 127.0.0.1 --port 8000`. In the second, from the root, run `npm.cmd run dev -- --port 5173`. Check <http://127.0.0.1:8000/health> for `{"status":"ok"}`, then open <http://127.0.0.1:5173>. API docs: <http://127.0.0.1:8000/docs>.

## C. Reproduce with Docker

Install Docker Desktop (Linux containers, Compose v2). No Python, Node, database, or account is needed on the host. From the repository root:

```sh
docker compose up --build -d --wait
```

Open <http://localhost:8080> and check <http://localhost:8080/api/health>. Stop with `docker compose down`. To run the automated container check, run `docker compose down` first if the app is up, then `bash scripts/docker_smoke.sh` (Git Bash, macOS, Linux); it builds, starts, tests, and stops its own stack. If a managed network blocks dependency downloads, see the certificate note in [deployment](docs/deployment.md).

## D. Environment, data, accounts, and test commands

| Topic | Answer |
| --- | --- |
| Environment configuration | None required; defaults work. Optional: `ALLOWED_ORIGINS`, `DATA_DIR`, `RECOMMENDATION_COUNT`, `MIN_RECOMMENDATION_COUNT` (API) and `VITE_API_BASE_URL` (hosted frontend build). The API reads the process environment only and does not load a `.env` file. See [backend/.env.example](backend/.env.example). |
| Migrations | None. There is no database. |
| Seed data | The 57-course curated dataset in `backend/data/*.json` is loaded and validated every time the API starts; invalid data stops startup. |
| Demonstration accounts | None. There is no authentication. Saved profiles live in the browser. |

| Check | Command |
| --- | --- |
| Backend tests with coverage | `backend/.venv/Scripts/python.exe -m pytest -q backend/tests --cov=backend/app --cov-branch` (macOS/Linux: `backend/.venv/bin/python`) |
| Frontend tests with coverage | `npm run test:coverage` |
| Lint | `ruff check .` and `npm run lint` |
| Production build | `npm run build` |
| Browser scenarios (6) | `npm run test:e2e` (starts the API and website itself) |
| Everything, with saved reports | `python scripts/verify.py` (see [QA plan](docs/qa-plan.md)) |
| Fresh clone, end to end | `bash scripts/fresh_clone_check.sh` (see [fresh-clone verification](docs/fresh-clone-verification.md)) |
| Security demonstration | `backend/.venv/Scripts/python.exe -m pytest -q backend/tests/test_security.py`; see [security evidence](docs/security-evidence.md) |

Continuous integration runs the same checks on every pull request and on `main`; required checks and branch-protection settings are in [CI and branch protection](docs/ci-and-branch-protection.md). Quality and delivery metrics are in the [metrics report](docs/metrics-report.md); risks and support in the [risk register](docs/risk-register.md) and [maintenance plan](docs/maintenance-and-support-plan.md). The security demonstration shows excessive course lists rejected with 422, ordinary requests accepted, and CORS preflights allowed or rejected by origin; the initial failing baseline is preserved separately.

## E. Live working demonstration

Recorded walkthrough: https://drive.google.com/file/d/1qFKDaulPsH8DVgPciqOcNboeZi2AhEyM/view?usp=drive_link

1. The app opens on **Explore courses**. The sidebar contains only **Explore courses**, **Career paths**, and **My roadmap**. The inline form appears immediately for new users. Choose Robotics, continue to completed courses, and select **Show my recommendations**. Returning users can use **Edit my preferences**.
2. Inspect Strongly recommended, Worth considering, and Broaden your skills. CS 460 is Strongly recommended for Robotics, with missing CS 338, CS 301, and ECE 383 prerequisites shown independently of its tier.
3. Save CS 460 despite unmet prerequisites. Open **My roadmap**, export the saved interest, reload, and verify persistence.
4. Mark CS 338, CS 301, and ECE 383 completed. CS 460 stays Strongly recommended and now matches the modeled prerequisites. Mark CS 460 completed: it leaves saved interests and all recommendation tiers; its completed status remains visible in All courses.
5. Compare courses, change career interests, and delete the profile. Inspect category labels and source limitations.
6. Show requests to `/api/courses`, `/api/careers`, `/api/eligibility`, `/api/roadmap`, and `/api/courses/compare`.

Required course and simplified-card check: with any career selected, confirm that uncompleted required courses, including CS 403, CS 470, and CS 495, are in Strongly recommended even when their prerequisites are missing. Cards show career skills and an Eligibility line. Mark CS 201 complete: CS 338 should say to take CS 200, with CS 201 already completed. Mark CS 200 complete too: CS 338 should name CS 201 and CS 200 as the courses that unlocked it. The removed explanation headings do not appear on cards.

## Known limitations

The 57-course set is a curated subset, not a degree audit. Math/general education prerequisites, grades, overrides, alternate paths outside the set, and availability are not checked. Saved profiles are stored per browser and are not synced. Confirm current requirements with UA.

## Independent verification record

Second computer / verifier: **Pending**. Record the machine/OS, commit SHA, date, test results, demo result, and any issues in `docs/review-evidence.md` after the teammate performs the run. Do not mark that record complete based on this workspace's tests. Results of `scripts/fresh_clone_check.sh` and the first CI run belong there too.
