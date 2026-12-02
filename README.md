# Bone Edge Analysis

Upload a bone X-ray, pick one of ten computer-vision algorithms, tune its parameters and see the result in the browser. Every algorithm is checked against a stored output image and a time budget on each commit.

[![CI](https://github.com/Korzt/bone-edge-analysis/actions/workflows/ci.yml/badge.svg)](https://github.com/Korzt/bone-edge-analysis/actions/workflows/ci.yml)
[![License: MIT](https://img.shields.io/badge/license-MIT-blue.svg)](LICENSE)

![Results view: active contour on a synthetic bone image, with measurements](docs/screenshot.png)

## What it shows

| | Where to look |
|---|---|
| **Layered architecture with a registry.** Algorithms are pure functions. Registering one generates its UI controls and API, with no route or template changes. | [`src/core/registry.py`](src/core/registry.py), [`src/core/algorithms.py`](src/core/algorithms.py) |
| **CI gates from a shared platform.** Lint, tests and a 70% coverage gate come from a reusable workflow; the image is published to GHCR on every push to `master`. Each gate has been shown failing: [lint](https://github.com/Korzt/bone-edge-analysis/actions/runs/46856312519), [coverage](https://github.com/Korzt/bone-edge-analysis/actions/runs/46856304623). | [`ci.yml`](.github/workflows/ci.yml), [`korzt/github-actions`](https://github.com/Korzt/github-actions) |
| **Golden-image regression tests.** Every registered algorithm is compared against a stored output; a new algorithm without a golden image fails CI. | [`tests/test_golden.py`](tests/test_golden.py) |
| **A container and a deployment contract.** Multi-stage, non-root image with a health check. `compose.yaml` runs the published image and is smoke-tested in CI. | [`Dockerfile`](Dockerfile), [`compose.yaml`](compose.yaml) |
| **A performance budget.** Each algorithm has a time budget on a 1024×1024 image, kept in one reviewed table. | [`tests/perf_budgets.toml`](tests/perf_budgets.toml) |
| **Spec-driven, AI-assisted development.** Discovery, architecture, implementation and review prompts, with the specs they produced. | [`.spec/`](.spec/), [`prompts/`](prompts/) |

## How to run

### With Docker (recommended)

```bash
docker compose up
```

Open http://localhost:5000. This runs the published image (`ghcr.io/korzt/bone-edge-analysis:master`) and builds locally if it can't be pulled. Optional configuration: copy `.env.example` to `.env`.

For development, with live reload from `./src`:

```bash
docker compose -f compose.yaml -f compose.dev.yaml up
```

### With local Python

```bash
pip install -r requirements.txt
python -m flask --app src.web.app run --port 5000
```

### Tests

```bash
pytest                                     # everything, including golden images and budgets
pytest -m perf --durations=0               # performance budgets only, with timings
pytest tests/test_golden.py --update-golden  # regenerate golden images after an intended change
```

A changed golden image must be reviewed as an image diff in its PR. Lint as CI does: `ruff check . && ruff format --check .`

## Algorithms

| Category | Algorithms |
|----------|-----------|
| Edge detection | Canny, Sobel, Laplacian, Kirsch |
| Contours | Threshold, Canny, Otsu (adaptive) |
| Shapes | Hough circles |
| Segmentation | Active contour (snake) |
| Measurement | Point-to-point and point-to-line distance |

### Adding an algorithm

1. Write a function in the right `src/core/` module that returns an `AnalysisResult`
2. Register it, with its parameter schema, in `src/core/algorithms.py`
3. Generate its golden image (`--update-golden`) and add a budget to `tests/perf_budgets.toml`

CI fails until steps 2 and 3 are both done. The UI picks the algorithm up from the registry.

## Architecture

```mermaid
flowchart LR
    B["Browser<br/>HTML + JS"] -->|"POST /api/process"| R["Flask routes<br/>src/web"]
    R --> S["Service layer<br/>decode, validate, encode"]
    S --> REG["Registry<br/>src/core/registry.py"]
    REG --> A["Core algorithms<br/>pure functions"]
    A -->|AnalysisResult| S
    S -->|"base64 PNG + measurements"| R
```

- Core algorithms are pure functions with no web dependency
- The service layer decodes images, validates parameters against the registry schema and encodes results
- Routes only validate HTTP input and shape responses
- The UI is generated from `GET /api/algorithms`, so it never hard-codes an algorithm

## How this was built

The application was built with an AI assistant, in a loop of spec → prompt → review:

1. **Discovery** ([`prompts/001-discovery.md`](prompts/001-discovery.md)) inventoried the original experiments in [`historic-code/`](historic-code/), the "before": standalone scripts with hard-coded paths.
2. **Architecture** ([`002`](prompts/002-architecture.md)) produced the module map, interfaces and data flow in [`.spec/architecture/`](.spec/architecture/).
3. **Implementation** ([`003`](prompts/003-implementation.md)) built against those interfaces, tests included.
4. **Review** ([`004`](prompts/004-review.md)) checked the result against the spec and logged issues in [`.spec/review/issues.md`](.spec/review/issues.md).

New features follow the same template ([`005`](prompts/005-feature-template.md)); Otsu thresholding was the first ([`.spec/features/otsu-thresholding/`](.spec/features/otsu-thresholding/)).

The assistant proposed; I decided. Two examples from the CI and deployment upgrade:

- **Overrode: local Docker and secret-scan runs.** The plan called for running `docker compose` and gitleaks locally before the first push, and the assistant suggested installing gitleaks to do it. I declined: the CI `smoke` job already builds the image, waits for the health check and processes a test image on every PR, so a local run would only duplicate it. The secret scan was deferred and logged as an open item, not silently dropped.
- **Decided: the shared CI platform stays shared.** A public repo can't call a reusable workflow in a private one. Copying the workflow into this repo would have worked immediately. Instead I made [`korzt/github-actions`](https://github.com/Korzt/github-actions) public, which keeps one CI definition for all my projects and makes the platform itself visible.

## What I'd do next

- **Click to select points** for distance measurement, instead of typing coordinates ([issue 3](.spec/review/issues.md))
- **A traceability report** linking each requirement to the tests that cover it
- **Accessibility:** focus styles and ARIA labels in the UI ([issue 9](.spec/review/issues.md))

## Tech stack

Python 3.12, Flask, OpenCV (headless), scikit-image, numpy, gunicorn, Docker, pytest, ruff, GitHub Actions.

## License

[MIT](LICENSE)
