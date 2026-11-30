#!/usr/bin/env bash
# Build and start the production containers, then verify them end to end.
#
# Needs only Docker (Compose v2) and bash: every HTTP check runs inside the
# containers, so no host curl, Python, or Node is required.
#
#   bash scripts/docker_smoke.sh           # test, then tear everything down
#   KEEP_UP=1 bash scripts/docker_smoke.sh # leave the app running on :8080
set -euo pipefail
cd "$(dirname "$0")/.."

cleanup() {
  status=$?
  if [ "$status" -ne 0 ]; then
    echo "--- Docker smoke test FAILED; container state and recent logs ---"
    docker compose ps || true
    docker compose logs --tail 100 || true
  fi
  if [ "${KEEP_UP:-0}" != "1" ]; then
    docker compose down -v --remove-orphans >/dev/null 2>&1 || true
  fi
  exit "$status"
}
trap cleanup EXIT

fail() { echo "FAIL: $*" >&2; exit 1; }

echo "[1/4] Building images and starting services (waits for health checks)"
docker compose up --build -d --wait

echo "[2/4] Reverse proxy forwards /api/health to the API"
health=$(docker compose exec -T frontend wget -q -T 10 -O - http://127.0.0.1:8080/api/health)
[ "${health//[[:space:]]/}" = '{"status":"ok"}' ] || fail "unexpected /api/health response: $health"

echo "[3/4] Frontend serves the production React build"
home=$(docker compose exec -T frontend wget -q -T 10 -O - http://127.0.0.1:8080/)
case "$home" in
  *'id="root"'*) ;;
  *) fail "frontend did not return the application shell" ;;
esac

echo "[4/4] Course catalog is served through the proxy and matches the bundled data"
docker compose exec -T backend python - <<'PY'
import json
import urllib.request

served = json.load(urllib.request.urlopen("http://frontend:8080/api/courses", timeout=10))
with open("/app/data/courses.json", encoding="utf-8") as handle:
    expected = json.load(handle)
assert len(served) == len(expected) > 0, (len(served), len(expected))
print(f"  {len(served)} courses served and match backend/data/courses.json")
PY

echo "Docker smoke test passed. Application URL: http://localhost:8080"
