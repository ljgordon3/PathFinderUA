# Fresh-clone verification

- Repository: https://github.com/ljgordon3/PathFinderUA.git
- Ref: main
- Commit: 552d14713adbbf5f61d11ac4d92a28db94f0085d
- Host: CYGWIN_NT-10.0-26200 3.6.1-1.x86_64 x86_64
- Python: Python 3.13.5 | Node: v26.13.1 | Docker: Docker version 29.9.2, build a82e528
- Date (UTC): 2026-12-01T02:37:35Z

| Step | Result | Time |
| --- | --- | --- |
| Backend: create venv, install requirements | PASS | 65s |
| Backend: pytest + coverage (80% lines) | PASS | 6s |
| Frontend: npm ci | PASS | 21s |
| Frontend: lint | PASS | 4s |
| Frontend: unit tests + coverage | PASS | 3s |
| Frontend: production build | PASS | 8s |
| Browser: install Chromium | PASS | 4s |
| Browser: Playwright scenarios | PASS | 43s |
| Docker: build, start, smoke test | PASS | 21s |

Overall: PASS
