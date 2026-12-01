# Public deployment check ? Logan Gordon

| Item | Value |
| --- | --- |
| Frontend | https://pathfinderua.onrender.com |
| API | https://pathfinderua-api.onrender.com |
| Deployed commit | `dd1eae050de036c95da6666853609860f864f81f` (merge of PR #7) |
| Frontend deployed (UTC) | 2026-11-30 17:42:06 |
| API deployed (UTC) | 2026-11-30 17:42:48 |
| Checked | 2026-11-30 |

Deployment times were read from the Render deployment history; the commit was confirmed
with `git log -1 dd1eae0` in a clone of the repository, which showed the merge of pull
request #7 and that `origin/main` contains it.

This record is incorporated from Logan's PR #20. It is a separate verification run
from the Codex-assisted run documented in [milestone-3-hosted.md](milestone-3-hosted.md).
Results below are attributed to Logan's record; the consolidation does not independently
rerun or certify his session.

## Checks

1. `GET /health` on the API returned `{"status":"ok"}` and `GET /courses` returned 57 courses
   when called from the frontend's origin (no CORS error).
2. In a browser session on the public frontend, Robotics with CS 338, CS 301, and ECE 383
   completed produced all three recommendation tiers with CS 460 Strongly recommended. The
   page made successful requests to `/courses`, `/careers`, `/eligibility`, and `/roadmap` on
   the API origin. (Claude-assisted browser session run for Logan Gordon.)
3. `PATHFINDER_BASE_URL=https://pathfinderua.onrender.com npm run test:e2e`: **6 passed** (20.5 s).

## Local Docker walkthrough reported in PR #20

Logan reports a Windows/Cygwin clone of `main` at the deployed commit and a local
`docker compose up` walkthrough at `http://localhost:8080` on November 30.
VERIFICATION.md section E steps 1?6, including the required-course check, passed
according to that record. Machine identity and raw local-run output were not attached;
this is not labeled independently verified second-machine evidence.

## Not covered

Cold-start timing was not measured. This check does not replace local reproduction
(VERIFICATION.md sections B and C) or the second-machine verification.
