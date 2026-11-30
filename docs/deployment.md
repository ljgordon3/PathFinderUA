# Deployment and local reproduction

## Current status

Deployed on Render from `render.yaml`:

| Service | URL | Deployed (UTC) |
| --- | --- | --- |
| Frontend (static) | https://pathfinderua.onrender.com | 2026-11-30 17:42:06 |
| API (Docker) | https://pathfinderua-api.onrender.com | 2026-11-30 17:42:48 |

Both run commit `dd1eae050de036c95da6666853609860f864f81f`. Verification results are in
[VERIFICATION.md](../VERIFICATION.md) and [public-deployment-check.md](evidence/public-deployment-check.md).
The final `milestone-3` and `v1.0` tags remain team release work.

## Local production setup

Install Docker Desktop with Linux containers and Compose v2. From a fresh clone:

```sh
docker compose up --build -d --wait
docker compose ps
```

Open http://localhost:8080. The Nginx frontend serves the production React build
and forwards `/api/` to FastAPI on the internal Compose network. Only the frontend
is published, bound to this computer's loopback interface. No database, migrations,
seed command, demo account, paid API, or secret is needed. Curated JSON data is
included in the backend image and validated before requests are accepted.

```sh
curl http://localhost:8080/api/health
curl http://localhost:8080/api/courses
docker compose logs --tail 50
docker compose down
```

Health must return `{"status":"ok"}` and courses must return the 57-course
catalog. Complete setup, change career/completed courses, save and compare courses,
export a roadmap, and reload to check persistence. Browser-local saved profiles
are separate for localhost, the development URL, and the hosted site. Containers
do not store student profiles. Clearing browser data removes the saved profile.

Rebuild with `docker compose up --build -d --wait` after source changes. If startup
fails, inspect logs; invalid catalog data must prevent backend startup. If port
8080 is occupied, stop its owner or change the host side of the Compose mapping.
The frontend health check exercises the backend through the reverse proxy.

If dependency downloads fail with a certificate-verification error on a managed
network, obtain a PEM CA bundle from the computer's trusted certificate store or
network administrator. Both Dockerfiles accept the optional BuildKit secret
`build_ca`. Build locally with:

```sh
docker build --secret id=build_ca,src=/path/to/trusted-ca.pem -f backend/Dockerfile -t pathfinderua-backend .
docker build --secret id=build_ca,src=/path/to/trusted-ca.pem -t pathfinderua-frontend .
docker compose up -d --no-build --wait
```

Use the repository folder name's lowercase Compose project prefix in the image
tags if the folder is not `PathFinderUA`. The certificate is mounted only for
dependency installation and is not copied into either final image. Do not disable
TLS certificate verification. Normal networks need no build secret.

## Render deployment

The Blueprint defines a Docker API web service and a static frontend built from
the same repository. Docker Compose remains the reproducible two-container local
setup. Hosting uses the static build rather than the local Nginx container.

1. Merge these files into the repository branch to be deployed and push it.
2. In the intended Render workspace, create a Blueprint from
   `https://github.com/ljgordon3/PathFinderUA`, using `render.yaml`. Select the
   intended branch explicitly. Review the resource names to avoid modifying an
   unrelated existing service.
3. Set `ALLOWED_ORIGINS` on the API to the frontend's exact public origin
   (for example `https://your-frontend.onrender.com`, without a trailing slash).
   Set the frontend's `VITE_API_BASE_URL` to the API's actual HTTPS public URL,
   without `/api` or a trailing slash. Use assigned URLs, not assumed names.
   If initial setup requires provisional values, replace them with assigned URLs
   and redeploy both services before verification.
4. Apply the Blueprint and monitor both builds. The API binds to port 8000,
   configured in the Blueprint. Its `/health` endpoint is the readiness check.
5. Verify API health, then run the complete user workflow through the frontend
   public URL. Check browser network requests for CORS or mixed-content errors.
6. Record both actual URLs, deployed commit SHA, successful deployment timestamps,
   and verification results in the final report and README.

The API uses a free compute plan and the frontend is static hosting. Confirm
availability and any displayed charges before applying. Free API cold starts can
delay the first request; allow startup to finish before demonstrating. No custom
domain or persistent disk is required.

## Configuration

| Setting | Where | Meaning |
| --- | --- | --- |
| `ALLOWED_ORIGINS` | API environment | Comma-separated browser origins. Production must include the actual frontend HTTPS origin. |
| `VITE_API_BASE_URL` | Hosted frontend build environment | Actual API HTTPS URL. Vite embeds it at build time; changing it requires rebuilding. Local Docker/dev defaults to `/api`. |
| `DATA_DIR` | API environment, optional | Defaults to bundled `/app/data` in Docker. Preserve unless intentionally supplying another validated dataset. |
| `RECOMMENDATION_COUNT`, `MIN_RECOMMENDATION_COUNT` | API environment, optional | Existing legacy recommendation endpoint settings; defaults are retained. |

Docker builds exclude local `.env` files. Compose defines its configuration
explicitly. The manual development backend does not automatically load
`backend/.env`; export variables in your shell when overriding defaults.
`sync: false` Blueprint values are entered during initial creation; update later
values in the service environment settings and redeploy.

## Automatic deployment and rollback

Both services use Render's Git-triggered CD: a commit to the linked branch
triggers a build and deployment. This prepares CD without implementing Logan's
GitHub Actions checks. Once his CI is merged, change both `autoDeployTrigger`
values from `commit` to `checksPass`, sync the Blueprint, and verify a passing
commit deploys. Keep required PR checks and branch protection as his work.

For a failed release, use Render's deployment history to redeploy the last known
working version, or revert the bad change in Git and deploy the revert. Restore
the matching frontend and API versions if their contract changed. Recheck health
and the user workflow. Preserve the failed deployment log for troubleshooting.

## Test commands

After installing development dependencies as described in README:

```sh
python scripts/verify.py
```

This runs the existing coverage gates, build, and browser scenarios. Backend-only
Windows command: `backend\.venv\Scripts\python.exe -m pytest -q backend/tests`.
Frontend-only command: `npm test`. Production container smoke checks supplement
these tests; they do not replace browser verification.

Known application limits remain those in README: modeled CS/ECE prerequisites
only, no full degree audit, no enrollment/availability checks, and no cloud profile
sync. No authentication is required for this browser-local profile design.

References: [Render Blueprint specification](https://render.com/docs/blueprint-spec)
and [environment variables](https://render.com/docs/configure-environment-variables).
