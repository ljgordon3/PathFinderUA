# Deployment and local reproduction

## Current status

The existing services in the **PathFinderUA** Render workspace are live:

| Service | Public URL | Runtime |
| --- | --- | --- |
| `pathfinderua` | https://pathfinderua.onrender.com | Static frontend |
| `pathfinderua-api` | https://pathfinderua-api.onrender.com | Native Python API |

Both follow `main` and use `autoDeployTrigger=checksPass`. Verified source:
`dd1eae050de036c95da6666853609860f864f81f`. Both deployed November 30;
all six hosted browser scenarios passed. See [hosted evidence](evidence/milestone-3-hosted.md).
Final `milestone-3` and `v1.0` tags remain team release work.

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

The existing services were configured directly and are not Blueprint-managed.
The repository's `render.yaml` is an alternative Docker API/static-site template;
applying it is not how the existing native Python API is managed and could create
additional services. Local Docker Compose remains the two-container reproduction path.

1. Keep both existing services linked to `main`, with **After CI Checks Pass** enabled.
2. Frontend build: `npm ci --include=dev && npm run build`; publish directory: `dist`.
3. API build: `pip install -r backend/requirements.txt`; start:
   `python -m uvicorn app.main:app --app-dir backend --host 0.0.0.0 --port "$PORT"`;
   HTTP readiness check: `/health`.
4. Frontend `VITE_API_BASE_URL=https://pathfinderua-api.onrender.com`;
   API `ALLOWED_ORIGINS=https://pathfinderua.onrender.com`. Vite embeds its value
   during the build, so changing it requires rebuilding the frontend.
5. Confirm CI passes for the intended source, monitor both deployments to `live`,
   check readiness, and run the hosted browser scenarios. Record timestamps and SHA.

The API uses free compute. No custom domain, persistent disk, database, application
API key, or student account is required. Free API cold starts may delay the first request.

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

Both services follow `main` and use Render's **After CI Checks Pass** trigger.
Future passing commits can deploy at the existing URLs. The November 30 source was
explicitly triggered after confirming CI passed; this does not by itself demonstrate
a later automatic trigger. Merge protection is separate: the configured GitHub ruleset
was disabled when checked November 30.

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
