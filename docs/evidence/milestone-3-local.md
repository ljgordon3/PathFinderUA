# Milestone 3 local validation

Date: November 27, 2026 (America/Chicago). Windows, Docker Desktop Linux
containers, Microsoft Edge. These results describe the local working changes,
not a tagged release or a hosted deployment.

| Check | Result |
| --- | --- |
| Backend pytest suite including startup regression tests | 52 passed; existing Starlette/httpx deprecation warning |
| Frontend Vitest suite | 12 passed |
| Production TypeScript/Vite build | Passed |
| Frontend and backend Docker builds | Passed |
| `docker compose config --quiet` | Passed |
| Compose startup | Both services healthy |
| Frontend `/`, proxied `/api/health`, `/api/courses` | HTTP 200; healthy API; 57 courses |
| Existing six Playwright scenarios against production containers | 6 passed in 26.1s using Microsoft Edge |
| Render Blueprint JSON Schema validation | Passed against `https://render.com/schema/render.yaml.json` |

The browser run used a temporary Playwright configuration with base URL
`http://127.0.0.1:8080`, Edge, a 1440x1050 default viewport, the existing `tests`
directory, and no development web servers. The temporary config was removed.
The existing mobile scenario also changes its viewport to 390x844.

Initial Docker dependency downloads failed certificate verification. Rebuilding
with a build-only CA bundle exported from Windows' trusted root stores succeeded;
TLS verification remained enabled. Initial three-second health probes timed out;
the final images use ten-second timeouts and a startup grace period. A browser
run started before services became ready failed with connection-refused errors;
the recorded successful run occurred after both services were healthy.

Public deployment, hosted CORS verification, Render platform-aware validation,
coverage trends, deployment frequency, CI checks, and final release approval are
not established by these checks.
