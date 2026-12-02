# Showcase upgrade: epics

Source: `spec.md` in this folder. Status: **Merged to `master` 2026-12-02** (PR from
`showcase-upgrade`, CI green on `9d78d9e`). E0, E3, E4, E5 done; E1, E2, E6 have small
follow-ups below. All open questions (Q1–Q6) decided. Local Docker and gitleaks were
skipped by choice; the CI `smoke` job covers Docker.

Found and fixed along the way: `active_contour` failed on every call with scikit-image
0.22, and the UI sent 0 for fractional slider defaults (issues.md #12).

### Resume here (next session)

1. ~~Confirm the GHCR image~~ Done: public, tags `:master` and `:sha-94525bc`.
2. Merge the `github-actions` consumer-table PR (branch `docs/consumer-bone-edge-analysis`).
3. Apply the GitHub description and topics (drafted under E6).
4. gitleaks full-history scan (skipped locally): container or CI.
5. Optional: add `ruff` and `pytest-cov` to the `dev` extras for local setup, matching
   the pins in `github-actions` `python.yml` (CI already pins its own).
6. ~~#10 active contour speed~~ Fixed (PR #7, budget 12s). ~~#11 X-rays~~ Removed from
   the tree (PR #6); still in git history, purge undecided. #12 browser-level UI test
   needs Playwright (not installed by choice).

Each epic lists what it delivers, what it depends on, the open questions that block it, its
stories, and when it's done. Spec section numbers are given as `§n`. Acceptance criteria
from the spec are assigned to exactly one epic.

## Overview

| Epic | Title | Spec | Depends on | Blocked by (Open questions) | Complexity |
|---|---|---|---|---|---|
| E0 | Platform prerequisite and default branch | §1 | — | `v1` tag in `github-actions` | Small (here), external work |
| E1 | Repo hygiene | §2 | — | Q2 | Small |
| E2 | CI platform adoption | §3 | E0, E1 | — | Medium |
| E3 | Compose deployment contract | §4 | E2 | — | Medium |
| E4 | Golden-image regression tests | §5 | E1 | (Q6, constraint only) | Medium |
| E5 | Performance budget gate | §6 | E2 | Q3 | Small |
| E6 | README, records and repo metadata | §7, §8 | E2–E5 | Q4, Q5 | Medium |

```mermaid
graph LR
  E0 --> E2
  E1 --> E2
  E1 --> E4
  E2 --> E3
  E2 --> E5
  E3 --> E6
  E4 --> E6
  E5 --> E6
  E2 --> E6
```

E1 and E4 can start now. E4 can run in parallel with E2/E3.

---

## E0: Platform prerequisite and default branch

- **Delivers:** `github-actions` v1 tagged with a green self-test. A branch setup where the
  template publishes this repo's image.
- **Depends on:** nothing in this repo
- **Blocked by:** the `v1` tag in `github-actions` (its E5). Q1 is decided: this repo
  stays on `master`.
- **Stories:**
  - [x] Q1 decided and recorded: stay on `master`, change the template
  - [x] `github-actions` push rule changed so a `master` default branch pushes (its epic
        E1; on its `main` at `23e1574`)
  - [x] Image tag decided: named after the branch, so `:master`; spec updated
  - [x] `github-actions` self-test green on `main` (`23e1574`, per its epics)
  - [x] `github-actions` tagged `v1.0.0` and `v1`; `release-smoke` green
- **Done when:** a caller workflow on this repo's default branch would push the image.

---

## E1: Repo hygiene

- **Delivers:** `.gitignore`, `LICENSE`, `.env.example`, no tracked build junk, clean secret scan
- **Depends on:** —
- **Blocked by:** Q2 (licence) for `LICENSE` only; everything else can start now
- **Stories:**
  - [x] Replace `.gitignore` with a Python one (`__pycache__/`, `*.pyc`, `.venv/`,
        `.pytest_cache/`, `.coverage`, `coverage.json`, `.ruff_cache/`, `.env`, IDE folders,
        plus `tmp/`)
  - [x] `git rm -r --cached` any tracked `__pycache__` folders (28 index entries found)
  - [x] Add `LICENSE` (MIT; Q2 confirmed 2026-12-02)
  - [x] Add `.env.example` with all 6 variables from `src/config.py` and their defaults
        (the spec said 7; `ALLOWED_EXTENSIONS` isn't read from the environment)
  - [ ] Run `gitleaks detect` over the full history; fix anything it finds. Skipped
        locally 2026-12-02 (no local install); run it in CI or a container later
- **Done when** (acceptance criteria):
  - [ ] `LICENSE`, `.env.example`, a real `.gitignore`, no tracked `__pycache__`
  - [ ] gitleaks full-history scan is clean

---

## E2: CI platform adoption

- **Delivers:** `ci.yml` as a thin caller to `korzt/github-actions/.github/workflows/python.yml@v1`,
  with lint, tests, a coverage gate and image publishing
- **Depends on:** E0 (tag and branch), E1 (`.gitignore` covers the new cache files)
- **Blocked by:** —
- **Stories:**
  - [x] Replace `ci.yml` with the caller from spec §3.1 (`publish-image: true`,
        `packages: write`, `coverage-threshold: 70`)
  - [x] `pyproject.toml`: `[tool.ruff]` excluding `historic-code`; `[tool.coverage.run]`
        omitting `historic-code/*` and `tests/*`
  - [x] Fix `ruff check` and `ruff format --check` findings in `src/` and `tests/`
        (run `ruff check --fix .` and `ruff format .`). 46 findings: 37 auto-fixed, 9 by
        hand; rule set pinned in `pyproject.toml`; Markdown excluded from formatting
  - [x] Measure coverage; set the gate at 70%, or at the current level rounded down plus a
        written plan to raise it (F6). Measured 93% (2026-12-02, local, 162 tests); gate
        stays at 70%
  - [x] `pythonpath = ["."]` set under `[tool.pytest.ini_options]` (no template change), so
        `PYTHONPATH=.` is never needed
  - [x] Throwaway PR showing the lint gate failing; save the run link (run 46856312519)
  - [x] Throwaway PR showing the coverage gate failing; save the run link (run 46856304623)
  - [x] Add this repo to the consumers table in the `github-actions` README
- **Done when** (acceptance criteria):
  - [x] CI calls `github-actions@v1`: lint, tests, coverage gate and image all green on the
        default branch
  - [x] Lint and coverage gates each shown failing once; runs linked (links go into the
        README in E6)
  - [x] Image pushed to GHCR at `:master` and `:sha-<short>` on a push to `master` (verified 2026-12-02: `master`, `sha-94525bc`, public)
  - [x] Listed as a consumer in the `github-actions` README (github-actions branch `docs/consumer-bone-edge-analysis`, pending PR)

---

## E3: Compose deployment contract

- **Delivers:** a production-shaped `compose.yaml`, a dev override, and a CI smoke job.
  Closes issues.md #1.
- **Depends on:** E2 (the GHCR `:master` image and `ci.yml` to attach the smoke job to)
- **Blocked by:** —
- **Stories:**
  - [x] `compose.yaml`: `image: ghcr.io/korzt/bone-edge-analysis:master` with `build: .`
        fallback, no reload, no source mount, optional `env_file: .env`, port 5000,
        existing health check (fixed: it called `/health`, a 404; now `/api/health`, in the
        `Dockerfile` too)
  - [x] Move the dev setup (reload, `./src` mount, debug logging) to `compose.dev.yaml`
  - [x] `git rm docker-compose.yml`
  - [x] Smoke job in `ci.yml`, `needs:` the template job: `docker compose up -d --build --wait`
        (`--build`, so a PR tests its own code, not the last `:master` image),
        `GET /api/health` → 200, POST `tests/golden/input.png` to `/api/process` and check
        the response
  - [x] Update any docs that reference `docker-compose.yml` (`.spec/architecture/docker.md`)
  - [x] Mark issues.md #1 closed (pending the first green `smoke` run)
- **Done when** (acceptance criteria):
  - [x] `docker compose up` on a clean clone starts the app; CI smoke job is green
        (PR run on `88fe860`, 2026-12-02)

---

## E4: Golden-image regression tests

- **Delivers:** `tests/golden/`, `tests/test_golden.py`, a regenerate path, and a direct
  active contour test. Closes issues.md #4.
- **Depends on:** E1 (only so test artefacts are ignored correctly); can run in parallel
  with E2/E3
- **Blocked by:** — (Q6 only limits inputs: synthetic or self-made images until
  `historic-code/resources/Bone*.png` provenance is confirmed)
- **Stories:**
  - [x] Synthetic input image generator (`make_input_image`, seeded long-bone phantom)
  - [x] Generate `tests/golden/input.png` and one expected output per registered algorithm:
        `pytest tests/test_golden.py --update-golden`. This exposed a production bug:
        `active_contour` passed `coordinates="rc"`, which scikit-image 0.22 no longer
        accepts, so the algorithm failed on every call. Fixed in
        `src/core/segmentation/active_contour.py`.
  - [x] `tests/test_golden.py` parametrised over the registry, comparing with a pixel
        tolerance (≤ 1% of pixels may differ by more than 32 grey levels)
  - [x] A registered algorithm without a golden file fails the test; an orphan golden file
        fails too
  - [x] Regenerate path (`pytest --update-golden`), documented in the README and 0002,
        with the rule that golden changes need a reviewed diff
  - [x] `tests/test_segmentation.py` for active contour
- **Done when** (acceptance criteria):
  - [x] Golden-image test covers every registered algorithm; a missing golden file fails
        (green on Windows and on the CI Linux runner)

---

## E5: Performance budget gate

- **Delivers:** a performance test that runs in CI, in the form Q3 decides
- **Depends on:** E2 (runs in the CI pipeline; budgets are calibrated on CI timings)
- **Blocked by:** Q3 (one overall budget or per-algorithm timing?)
- **Stories** (default proposal, pending Q3):
  - [x] `tests/test_performance.py` with marker `perf`
  - [x] Run each algorithm on a 1024×1024 synthetic image (best of 3)
  - [x] Measure CI times; set each budget at about 3× the measurement, 1s floor
        (calibrated 2026-12-02: active_contour 60s, hough_circles 18s)
  - [x] Keep budgets in `tests/perf_budgets.toml`; a missing budget fails
  - [x] Included in the default run (no marker filter), so the template runs it
- **Done when** (acceptance criteria):
  - [ ] Performance gate in CI, in whichever form is agreed

---

## E6: README, records and repo metadata

- **Delivers:** a flagship-tier README, decision record 0002, GitHub description and topics
- **Depends on:** E2 (badge, run links), E3 (`compose.yaml`), E4 (`test_golden.py`),
  E5 (performance budget); all must exist before "What it shows" can link to them
- **Blocked by:** Q4 (where the human overrode the AI), Q5 (keep `historic-code/` visible)
- **Stories:**
  - [x] One-sentence pitch as the first paragraph (P1)
  - [x] UI screenshot of a processed X-ray before the first heading (F1):
        `docs/screenshot.png`, active contour on the synthetic input (Q6: no real X-rays)
  - [x] CI badge (P7)
  - [x] "What it shows" (P2, F4, F5), each item linking to its proof file: registry,
        `ci.yml`, `tests/test_golden.py`, `Dockerfile` + `compose.yaml`, performance
        budget, `.spec/` + `prompts/`
  - [x] Mermaid architecture diagram replacing the ASCII one (F2)
  - [x] "How this was built": loop, `historic-code/` (kept visible, Q5), and two examples
        of the human deciding (Q4, 2026-12-02)
  - [x] "How to run": `docker compose up` first (F3), then local Python
  - [x] Remove the hard-coded "117 tests"
  - [x] Link the failing gate runs from E2 (two `TODO-run-link` placeholders)
  - [x] "What I'd do next": issues.md #3, traceability report, issues.md #9
  - [x] `.spec/decisions/0002-quality-gates.md` superseding 0001: lint gate, coverage
        threshold, golden-image policy, platform workflow
  - [x] Draft GitHub description and topics (P11) for review; apply only after approval
        - Description: "Web app for bone X-ray analysis: ten OpenCV and scikit-image
          algorithms behind a registry, with golden-image tests, performance budgets and
          CI from a shared Actions platform."
        - Topics: `computer-vision`, `medical-imaging`, `opencv`, `scikit-image`, `flask`,
          `python`, `image-processing`, `docker`, `github-actions`, `pytest`
  - [ ] Apply the description and topics (after review)
- **Done when** (acceptance criteria):
  - [ ] README meets P1–P4, P7 and F1–F5, F10
  - [ ] GitHub description and topics set (P11), after review

---

## Open questions → epics

| # | Question | Blocks |
|---|---|---|
| Q1 | ~~Default branch~~ Decided: stay on `master`; image tagged `:master` | — (E0 now waits only on the `v1` tag) |
| Q2 | ~~Licence~~ Decided 2026-12-02: MIT | — |
| Q3 | ~~Performance form~~ Decided 2026-12-02: per-algorithm budgets | — |
| Q4 | ~~Where did you overrule the AI?~~ Decided 2026-12-02: local Docker/gitleaks skipped for CI; platform repo made public | — |
| Q5 | ~~Keep `historic-code/`?~~ Decided 2026-12-02: keep visible | — |
| Q6 | ~~Publish the X-rays?~~ Decided 2026-12-02: no / provenance unknown; synthetic images only | — |

## Out of scope

Same as the spec: issues.md #3 and #5–#9, the traceability report and IEC 62304-style risk
notes, cloud deployment or IaC. Log them as follow-ups.

All work happens on a branch. Nothing is pushed or made public without review (E-03 rule 4).
