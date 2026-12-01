# Maintenance and support plan

Scope: PathFinder UA after the Milestone 3 submission. This is a course project with two
maintainers and no paid services, so the commitments below are best-effort and stated
conservatively. Related: [risk register](risk-register.md), [deployment](deployment.md),
[CI and branch protection](ci-and-branch-protection.md), [metrics report](metrics-report.md).

## Ownership

| Area | Owner |
| --- | --- |
| CI, dependencies, metrics, documentation, risk register | Logan Gordon |
| Containers, hosting, deployment and rollback | Jylen Tate |
| Course data accuracy and releases | Both (one authors, the other reviews) |

Every change reaches `main` through a pull request that passes the required checks and has
the other maintainer's approval. Since November 30 the repository ruleset "Branch Protection
Protocol" enforces this (see [CI and branch protection](ci-and-branch-protection.md)). Support
requests go to GitHub Issues on `ljgordon3/PathFinderUA`.

## Routine maintenance

| When | Task | How |
| --- | --- | --- |
| Every pull request | CI green, teammate review | Required checks listed in [ci-and-branch-protection.md](ci-and-branch-protection.md) |
| Every merge to `main` | Confirm the deployment succeeded and `/health` returns `{"status":"ok"}` | Provider deployment log; record it in `docs/metrics/deployments.csv` |
| Monthly | Review and merge dependency updates | Dependabot pull requests (`.github/dependabot.yml`); CI must pass |
| Monthly | Security audit | `npm audit` and a Python audit of `backend/requirements.txt`; save results under `docs/evidence/` |
| Monthly | Review metrics | `python scripts/metrics_report.py`; investigate any coverage drop or new complexity violation |
| Each academic term | Refresh course data | Procedure below |
| Before each release or demo | Prove a fresh clone works | `bash scripts/fresh_clone_check.sh`; run the browser scenarios against the public URL |

## Dependency and security updates

- Patch and minor updates arrive as Dependabot pull requests; merge when CI passes and the
  changelog or behavior is unaffected.
- A published vulnerability in a runtime dependency is handled outside the monthly cycle:
  open a pull request that bumps the pin, run `python scripts/verify.py`, and deploy.
- Major-version upgrades (React, Vite, FastAPI, Python, Node) get their own pull request
  and a full manual walkthrough from [VERIFICATION.md](../VERIFICATION.md).
- Deferred on 2026-11-30: the open Dependabot pull requests for Node 26 (#10), React (#13),
  FastAPI (#14), httpx (#15), `@vitejs/plugin-react` 6 (#16), coverage (#17), and Vitest 5 (#18).
  The submitted build was verified end to end that day (CI, fresh clone, hosted browser run),
  and changing runtime or test dependencies afterward would invalidate that evidence; Node 26,
  plugin-react 6, and Vitest 5 are also major-version jumps. Review them after submission, one
  at a time, with CI and the manual walkthrough. The three GitHub Actions updates (#9, #11,
  #12) were merged after CI passed.
- No secrets exist in the project. If one is ever introduced, store it in the hosting
  provider's environment settings, never in git.

## Course data refresh (each term)

1. Compare the UA catalog with `backend/data/courses.json`, `careers.json`, `skills.json`,
   and `course_career_mappings.json`; edit the JSON in a branch.
2. Update `docs/course-catalog-audit.md` with the date, sources, and what changed.
3. Run `python scripts/verify.py`. The loader validates references at startup, and the
   catalog regression test fails on unreviewed changes; update its snapshot deliberately.
4. Update the course counts and dataset date in `README.md` and `VERIFICATION.md`.
5. Open a pull request, get review, merge, and confirm the deployment.

## Release, deploy, and rollback

Deploys follow `main` (see [deployment.md](deployment.md)). To release: finish the
changelog, run the fresh-clone check on `main`, create an annotated tag, publish release
notes, and record the deployment in `docs/metrics/deployments.csv`. To roll back, redeploy
the previous working deployment in the provider dashboard, or revert the bad pull request
in git and let CI and deployment run; restore matching frontend and API versions when the
API contract changed, then recheck health and the user workflow.

## Support and incident response

| Severity | Example | Target |
| --- | --- | --- |
| 1: site unusable | Public URL down, every request fails | Acknowledge within 1 day; roll back or fix within 2 days |
| 2: feature broken | Wrong recommendation, broken export | Acknowledge within 3 days; fix in the next release |
| 3: minor or request | Typo, wording, enhancement | Triage within 7 days; schedule or decline |

Targets apply while the project is actively maintained (see end of life). Triage steps:
reproduce on the current `main` using the fresh-clone script, check `/health` and the
provider logs, decide rollback versus fix, write the fix with a regression test, and note
the cause in the issue. Because profiles live only in each user's browser, support never
involves recovering or handling student data.

## Monitoring

The API exposes `GET /health`, which the container and hosting health checks use. CI status
on `main` and the per-merge metrics summary are the only other signals; there is no
alerting service, so the maintainer on duty checks the public URL after each deploy and
before any demonstration.

## End of life and handoff

When the project is no longer maintained: publish a final release, state the end date in
the README, archive the GitHub repository, and delete the hosted services so no stale
copy of the course data remains online. To hand the project to someone else, give them
repository admin access and hosting access, point them to this plan and the
[fresh-clone verification](fresh-clone-verification.md), and have them run it once.
