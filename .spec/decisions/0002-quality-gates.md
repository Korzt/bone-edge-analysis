# Quality Gates

Status: Accepted, 2026-12-01. Supersedes [0001-testing-baseline](0001-testing-baseline.md).

Decision:

CI runs through the shared platform workflow
`korzt/github-actions/.github/workflows/python.yml@v1`, plus a Compose smoke job in this
repo. A change merges only when every gate below is green.

| Gate | Rule | Where |
|---|---|---|
| Lint | `ruff check` and `ruff format --check` pass (ruff version pinned by the platform) | platform `lint` job; config in `pyproject.toml` |
| Tests | All pytest tests pass | platform `test` job |
| Coverage | Line coverage of `src/` at least 70% (`historic-code/` and `tests/` omitted) | platform `test` job, `coverage-threshold` in `ci.yml` |
| Golden images | Every registered algorithm matches `tests/golden/<id>.png`: at most 1% of pixels may differ by more than 32 grey levels. A registered algorithm without a golden image fails | `tests/test_golden.py` |
| Performance | Every registered algorithm runs within its budget on a 1024×1024 image. An algorithm without a budget fails | `tests/test_performance.py`, `tests/perf_budgets.toml` |
| Container | Image builds; `docker compose up --wait` turns healthy; `/api/health` and `/api/process` answer | `smoke` job in `ci.yml` |

Policies:

- **Golden images** change only through `pytest tests/test_golden.py --update-golden`, in a
  PR where the image diff is reviewed. Inputs are synthetic or self-made until the
  provenance of `historic-code/resources/` is confirmed.
- **Performance budgets** are about 3× the time measured on the CI runner. A budget changes
  only in a reviewed PR that states the new measurement.
- **Coverage threshold** only goes up.
- **Images** are pushed to GHCR (`:master` and `:sha-<7>`) only on a push to `master`; PRs
  build without pushing.

Reason:

- 0001 deferred linting and coverage until the codebase settled; it now has.
- The platform workflow keeps gates identical across repos; repo-specific settings live
  in `pyproject.toml` so the template stays generic.
- Golden images catch silent output changes that shape-only unit tests miss.
- Per-algorithm budgets point at the algorithm that regressed, which one overall budget
  wouldn't.
