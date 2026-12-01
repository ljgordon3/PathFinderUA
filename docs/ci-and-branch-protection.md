# Continuous integration and required checks

Workflow: [`.github/workflows/ci.yml`](../.github/workflows/ci.yml). It runs on every
pull request into `main`, on every push to `main`, and on demand (`workflow_dispatch`).
A new push to a pull request cancels that pull request's older run.

## What each check does

| Required check name | Runs | Fails when |
| --- | --- | --- |
| `Lint` | `ruff check .` (config: [`ruff.toml`](../ruff.toml); rules E4, E7, E9, F) and `npm run lint` (`tsc --noEmit`, strict mode with unused-variable errors) | syntax errors, undefined names, unused imports/variables, or any TypeScript error |
| `Backend tests` | `pytest backend/tests` with branch coverage, then `scripts/coverage_gate.py backend` | a test fails, line coverage < 80%, or branch coverage < 75% |
| `Frontend tests and build` | `npm run test:coverage` (Vitest thresholds), `scripts/coverage_gate.py frontend`, `npm run build` | a test fails, coverage < 80% lines / 75% branches, or the production build fails |
| `End-to-end tests` | Playwright (Chromium) against a freshly started API and dev server, via `npm run test:e2e` | any browser scenario fails |
| `Docker build and smoke test` | `docker compose up --build --wait`, [`scripts/docker_smoke.sh`](../scripts/docker_smoke.sh) health/proxy/catalog checks, then the same Playwright scenarios against the containers on port 8080 (`PATHFINDER_BASE_URL`) | an image fails to build, a container is unhealthy, a smoke check fails, or a browser scenario fails |

The coverage targets are the ones in [docs/qa-plan.md](qa-plan.md). Each job writes its
coverage table to the run summary and uploads coverage (90 days) or Playwright reports
(14 days) as artifacts. The same commands run locally through `python scripts/verify.py`.

Not covered: ESLint-style rules and code formatting are not enforced. The frontend
lint check is the TypeScript compiler in strict mode. Third-party actions are pinned to
major versions (`@v4`/`@v5`), not commit SHAs.

## Make failing checks block merges (repository owner, one time)

Branch protection is a repository setting; it cannot be changed from a pull request.
GitHub only lists a check as selectable after it has run at least once, so merge or open
the CI pull request first.

In GitHub: **Settings → Branches → Add branch ruleset / protection rule** for `main`:

1. Require a pull request before merging, with **1 approval** (the author cannot approve
   their own pull request, so the teammate's review is what unlocks the merge). Dismiss
   stale approvals when new commits are pushed.
2. Require status checks to pass before merging, and **Require branches to be up to date**.
   Add these five checks: `Lint`, `Backend tests`, `Frontend tests and build`,
   `End-to-end tests`, `Docker build and smoke test`.
3. Do not allow bypassing the rules (include administrators), and block force pushes and
   branch deletion.

Equivalent GitHub CLI command (run by a repository admin):

```sh
gh api -X PUT repos/ljgordon3/PathFinderUA/branches/main/protection --input - <<'JSON'
{
  "required_status_checks": {
    "strict": true,
    "contexts": ["Lint", "Backend tests", "Frontend tests and build", "End-to-end tests", "Docker build and smoke test"]
  },
  "enforce_admins": true,
  "required_pull_request_reviews": {
    "required_approving_review_count": 1,
    "dismiss_stale_reviews": true
  },
  "restrictions": null,
  "allow_force_pushes": false,
  "allow_deletions": false
}
JSON
```

## Prove that failures block merges

Do this once after enabling protection and keep the screenshot as evidence:

1. Create a branch that breaks one check (for example add `import os` unused to a backend
   file, or change an expected value in a test) and open a pull request.
2. Confirm the failing check is red and the **Merge** button is disabled with
   "Required statuses must pass before merging".
3. Close the pull request without merging and delete the branch.

## Enforcement status (verified 2026-11-30)

The repository ruleset "Branch Protection Protocol" is **active** on `main`:

- A pull request is required, with 1 approval; stale approvals are dismissed when new commits are pushed.
- The five checks above are required, and branches must be up to date before merging.
- Branch deletion and force pushes are blocked. The bypass list is empty.

Evidence: [ruleset top](evidence/ruleset-settings-top.png), [pull request and merge-method rules](evidence/ruleset-settings-1.png), [required checks](evidence/ruleset-settings-2.png), and [blocked merge](evidence/blocked-merge-pr23.png). The last is pull request #23, which added an unused import: Lint failed, the other four required checks passed, and GitHub disabled the merge button ("Merging is blocked"). It was closed without merging. The ruleset allows merge commits, squash, and rebase; the team merges with merge commits so the metrics report can count them.

## Deploy only after checks pass

The live Render frontend and API follow `main` and deploy only after CI checks pass ("After CI Checks Pass"). They were configured directly in Render and are not managed by `render.yaml`; see [deployment.md](deployment.md).
