# Showcase upgrade: spec

Status: In progress, paused 2026-12-01. E0 done (`github-actions` v1 released). E1–E6
files written on `master`'s working tree, uncommitted and not yet run (no tests, lint or
Docker executed). See "Resume here" in the epics for the next steps.

## Context

This repo is the first tenant on the `github-actions` delivery platform and a pinned
flagship. Source plan: `job-search/resources/portfolio-eval/showcase-plan.md`.
Definition of done: the **flagship tier** of `showcase-standard.md` (P1–P11, F1–F10).

Roles this repo carries:

- **SE / CI/CD flagship:** "Designed for testability, and the pipeline enforces it."
- **AI-assisted engineering story:** `.spec/` → `prompts/` → `historic-code/` as the
  before and after.
- **Computer vision / medical imaging** depth (yardstick).

## Current state (checked 2026-12-01)

| Area | State | Gap |
|---|---|---|
| CI | `.github/workflows/ci.yml` runs pytest on push/PR to `master` | No lint, no coverage gate, no image |
| Tests | 9 modules in `tests/`, synthetic fixtures in `conftest.py` | No golden-image tests; no direct test for `segmentation/active_contour.py` (issues.md #4) |
| Container | Multi-stage, non-root, `HEALTHCHECK` on `/health` | Meets F8. Not verified end to end (issues.md #1) |
| Compose | `docker-compose.yml` is a **dev** setup: `FLASK_ENV=development`, `--reload`, `./src` mounted | It isn't a deployment contract |
| Config | `src/config.py` reads 6 env vars (`ALLOWED_EXTENSIONS` is fixed) | No `.env.example` (F9) |
| Licence | None | P5 |
| `.gitignore` | Contains only the word `hello` | P9 |
| Junk | `tests/__pycache__/*.pyc` present | Must be untracked, if it's tracked now |
| README | Good structure and run instructions | No pitch line, "What it shows", badge, visual, diagram or "What I'd do next"; hard-coded "117 tests" |
| Decisions | `0001-testing-baseline.md`: "no coverage threshold yet, no linting yet" | Superseded by this work |

## Changes

### 1. Prerequisite (outside this repo)

- `github-actions` v1 released and tagged `v1`, with its self-test green.
- **Branch name (decided 2026-12-01): this repo stays on `master`.** `python.yml` only
  pushes the image from `refs/heads/main`, so the template has to change before `v1`
  (`github-actions` v1-release spec §1, Option B or C). That change ships first.
- **Image tag (decided, implemented in `github-actions` `main` at `23e1574`):** the moving
  tag is named after the default branch, so this repo's image is
  `ghcr.io/korzt/bone-edge-analysis:master`, plus `:sha-<7>`. The image is pushed only on
  a push to `master`; PRs build without pushing.

### 2. Hygiene

1. Replace `.gitignore` with a Python one: `__pycache__/`, `*.pyc`, `.venv/`,
   `.pytest_cache/`, `.coverage`, `coverage.json`, `.ruff_cache/`, `.env`, IDE folders.
2. `git rm -r --cached` any tracked `__pycache__` folders.
3. Add `LICENSE` (MIT unless decided otherwise; see Open questions).
4. Run a full-history secret scan (`gitleaks detect`). It must come back clean (P10).
5. Add `.env.example` listing all 6 variables from `src/config.py` with their defaults.

### 3. CI: adopt the platform

1. Replace `ci.yml` with a short caller:

   ```yaml
   name: CI
   on:
     push:
       branches: [master]
     pull_request:
   permissions:
     contents: read
   jobs:
     python:
       uses: korzt/github-actions/.github/workflows/python.yml@v1
       with:
         publish-image: true
       permissions:
         contents: read
         packages: write
   ```

2. Repo-specific config in `pyproject.toml`, so the template stays generic:
   - `[tool.ruff]` with `extend-exclude = ["historic-code"]`
   - `[tool.coverage.run]` with `omit = ["historic-code/*", "tests/*"]`
3. Fix whatever `ruff check` / `ruff format --check` reports in `src/` and `tests/`.
4. Coverage threshold: 70%. If the first run measures less, use the current level rounded
   down and record the plan to raise it (standard F6).
5. Verify imports resolve without `PYTHONPATH=.`. `tests/__init__.py` should make pytest put
   the repo root on `sys.path`. If it doesn't, set `pythonpath = ["."]` under
   `[tool.pytest.ini_options]`. Don't change the template for this.
6. Show each gate failing once (lint, coverage) on a throwaway PR, and link the runs in
   the README.
7. Add this repo to the consumers table in the `github-actions` README.

### 4. Compose as the deployment contract

1. `compose.yaml` becomes the production-shaped contract:
   - `image: ghcr.io/korzt/bone-edge-analysis:master`, with `build: .` as a fallback
   - no reload, no source mount
   - `env_file: .env` (optional), port 5000, the existing health check
2. Move the dev setup (reload, `./src` mount, debug logging) to `compose.dev.yaml`, used as
   `docker compose -f compose.yaml -f compose.dev.yaml up`.
3. Add a CI smoke job to `ci.yml`, next to the template call, depending on it:
   - `docker compose up -d --build --wait`. `--build` is required: the template doesn't
     share its built image with later jobs, so without it a PR would be smoke-tested
     against the last `:master` image instead of its own code.
   - `GET /api/health` returns 200 (the route; the old health check's `/health` was a 404)
   - POST one fixture image to the process endpoint (`src/web/routes/api.py`) and check
     the response.

   This closes issues.md #1.

### 5. Golden-image regression tests

1. Add `tests/golden/`: one input image, plus one expected output per registered algorithm
   at default parameters.
2. Inputs are **synthetic or self-made only**. Don't use `historic-code/resources/Bone*.png`
   until its provenance is confirmed (see Open questions).
3. Add `tests/test_golden.py`, parametrised over the registry: run the algorithm, then
   compare against the stored PNG with a tolerance (the share of pixels that differ by more
   than N). A new algorithm without a golden file must fail the test.
4. Add a regenerate path (`pytest --update-golden` or `scripts/update_golden.py`). Document
   it, and note that a golden change needs a reviewed diff.
5. Add `tests/test_segmentation.py` for active contour (issues.md #4).

### 6. Performance budget gate

Shape still open (see Open questions). Default proposal:

- Add `tests/test_performance.py` with marker `perf`.
- Run each algorithm on a 1024×1024 synthetic image.
- Fail if it exceeds a per-algorithm budget set at about 3× the measured CI time.
- Keep the budgets in one table (`tests/perf_budgets.toml`), so changes are visible in review.

### 7. README (flagship tier)

1. A one-sentence pitch as the first paragraph (P1).
2. A screenshot of the UI showing a processed X-ray, before the first heading (F1).
3. A CI badge (P7).
4. **What it shows** (P2, F4, F5), each item linking to the file that proves it:
   - layered architecture and the registry pattern (`src/core/registry.py`)
   - CI gates through `github-actions` (`ci.yml`)
   - golden-image tests (`tests/test_golden.py`)
   - container plus the Compose contract (`Dockerfile`, `compose.yaml`)
   - the performance budget
   - spec-driven, AI-assisted development (`.spec/`, `prompts/`)
5. A Mermaid architecture diagram to replace the ASCII one (F2).
6. **How this was built:** the spec → prompt → review loop, `historic-code/` as the "before",
   and **where the human overrode the AI** (input needed; see Open questions).
7. **How to run:** `docker compose up` first (F3), then local Python.
8. Remove the hard-coded test count.
9. **What I'd do next:** at least 3 items, for example click-to-select points for distance
   (issues.md #3), traceability report (Alt 2), accessibility (issues.md #9).

### 8. Records

- Add `.spec/decisions/0002-quality-gates.md` to supersede 0001. It records the lint gate,
  the coverage threshold, the golden-image policy and the platform workflow.

## Out of scope (log as follow-ups, don't do)

- issues.md #3 (distance UI), #5, #6, #7, #8, #9
- Traceability report and IEC 62304-style risk notes (Alt 2 layer)
- Cloud deployment or IaC (decided 2026-11-08: Compose only)

## Acceptance criteria

- [ ] CI calls `github-actions@v1`: lint, tests, coverage gate and image are all green on
      the default branch
- [ ] Lint and coverage gates each shown failing once; runs linked
- [ ] Image pushed to GHCR at `:master` and `:sha-<short>` on a push to `master`
- [ ] `docker compose up` on a clean clone starts the app; CI smoke job is green
- [ ] Golden-image test covers every registered algorithm; a missing golden file fails
- [ ] Performance gate in CI, in whichever form is agreed
- [ ] `LICENSE`, `.env.example`, a real `.gitignore`, no tracked `__pycache__`
- [ ] gitleaks full-history scan is clean
- [ ] README meets P1–P4, P7 and F1–F5, F10
- [ ] Listed as a consumer in the `github-actions` README
- [ ] GitHub description and topics set (P11); needs review before it's applied

## Open questions (HUMAN)

1. ~~Default branch: rename to `main`, or change the template?~~ Decided 2026-12-01: stay
   on `master`; the template changed to push from the default branch, tagged `:master`.
2. Licence: MIT?
3. Performance: one overall budget, or per-algorithm timing?
4. Where did you overrule the AI in building this, and is it written down anywhere?
5. Keep `historic-code/` visible as the "before"?
6. Origin and rights of the X-ray images in `historic-code/resources/`: can they be published?

## Order of work

1. Prerequisite
2. Hygiene
3. CI adoption
4. Compose
5. Golden images
6. Performance
7. README and records

Do this on a branch. Nothing is pushed or made public without review (E-03 rule 4).
