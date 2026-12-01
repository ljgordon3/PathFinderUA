Generated 2026-12-01 01:35 UTC from commit `dd1eae0`.

## Coverage trend

Targets: 80% lines and 75% branches per scope.

| Point | Date | Commit | Backend lines | Backend branches | Frontend lines | Frontend branches |
| --- | --- | --- | --- | --- | --- | --- |
| Milestone 2 | 2026-11-01 | `6485bfc` | 94.81% | 87.27% | 98.36% | 92.45% |
| Milestone 3 (CI) | 2026-11-29 | `5f53f6a` | 95.09% (+0.28) | 87.27% (+0.00) | 98.36% (+0.00) | 92.45% (+0.00) |

2 point(s) recorded. Add one with `python scripts/metrics_report.py record LABEL BACKEND_JSON FRONTEND_JSON`.

## Code-quality indicator

| Indicator | Value | Target | Status |
| --- | --- | --- | --- |
| Lint findings (ruff, CI ruleset) | 0 | 0 | pass |
| Python functions with McCabe complexity > 10 | 2 (`backend/app/data_loader.py:_validate_referential_integrity`, `backend/app/recommendations.py:build_roadmap`) | <= 2 (no growth) | pass |
| Coverage at latest recorded point (Milestone 3 (CI)) | backend 95.09%/87.27%, frontend 98.36%/92.45% | >= 80% / 75% | pass |
| TypeScript strict compile, tests, build | measured by CI (`Lint`, `Frontend tests and build`) | green | see CI |

Quality gate (measured rows above): **PASS**.

## Delivery and deployment frequency

- Pull requests merged to `origin/main`: **6** between 2026-09-29 and 2026-11-30 (about 0.69 per week over 8.7 weeks).
- Merges per ISO week: 2026-W40: 1, 2026-W44: 1, 2026-W45: 1, 2026-W48: 1, 2026-W49: 2.
- Release tags: milestone-0 2026-09-02, milestone-1 2026-10-30, milestone-2 2026-11-02.
- Recorded deployments: **6** (6 successful), about 6.00 successful per week since 2026-11-28.
