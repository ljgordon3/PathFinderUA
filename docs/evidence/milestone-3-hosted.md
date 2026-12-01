# Milestone 3 hosted verification

Verified November 30, 2026, on Windows using Playwright Chromium, assisted by Codex.
Application/test source: `dd1eae050de036c95da6666853609860f864f81f`.
This identifies the verified deployment, not a final v1.0 release.

| Item | Verified value |
| --- | --- |
| Frontend | https://pathfinderua.onrender.com |
| API health | https://pathfinderua-api.onrender.com/health |
| Frontend deploy complete | 2026-11-30T17:42:06.2922Z (11:42:06 AM CST) |
| API deploy complete | 2026-11-30T17:42:48.769956Z (11:42:48 AM CST) |
| Both services | Branch `main`, trigger `checksPass`, deployment status `live` |
| HTTP/catalog | Frontend 200; health 200 with `{"status":"ok"}`; courses 200 with 57 records |
| CORS | API permits origin `https://pathfinderua.onrender.com` |
| Hosted browser suite | 6 passed, 0 failed; Playwright reported 36.0 seconds |
| Runtime error query | No API error-level entries returned during deployment verification |

CI for this source: https://github.com/ljgordon3/PathFinderUA/actions/runs/46460695843
(all six jobs passed). The deployments were explicitly triggered after checking CI;
future merges are configured for automatic deployment after CI passes.

The scenarios cover setup, recommendations, prerequisite readiness, comparison,
saved roadmaps, export, reload, profile deletion, mobile navigation, profile migration,
changed preferences, and catalog views. See the sanitized
[browser results](hosted-browser-2026-11-30.json) and
[Render snapshot](render-deployments-2026-11-30.json).

Reproduce after `npm ci` and `npx playwright install chromium`:

```powershell
$env:PATHFINDER_BASE_URL = "https://pathfinderua.onrender.com"
npm.cmd run test:e2e
Remove-Item Env:PATHFINDER_BASE_URL
```

The user confirmed the documented local setup works. No additional independent-machine
details were supplied. Automated hosted testing is not a human live demonstration.

## Team-provided demonstration recording

Jylen supplied the [final public-application demo video](https://drive.google.com/file/d/1XyaOfjYaZMcHUmlADLvyT_MEUQf74QBN/view).
This is separate from automated test evidence and the historical Milestone 2 recording.
Playback, viewer permissions, and any separate live-presentation completion were not
independently verified by this documentation update.

## Final release status

As checked November 30, `milestone-3` and `v1.0` do not exist. After team finalization,
create both tags and publish the v1.0 release, verify that source locally and on Render,
then record its exact SHA and release URLs. No final release or human demo is claimed.

## Separate teammate evidence

[Logan's public deployment check](public-deployment-check.md), incorporated from PR #20,
reports a separate 6/6 browser run in 20.5 seconds, a Claude-assisted public walkthrough,
and a local Docker walkthrough. Keep these results separately attributed; this record's
sanitized raw results describe only the Codex-assisted 36.0-second run above.
