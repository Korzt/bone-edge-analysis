# Issues

## Critical

None found.

## Major

### 11. X-ray images of unknown provenance are published in the repo

- **Status**: Removed from the tree 2026-12-02 (branch `fix/remove-xray-images`). Checked:
  all six are clinical radiographs; no names or IDs visible, but `Bone5.png` carries
  burned-in acquisition text and `Bone4.png` a teaching-site arrow; metadata shows web
  downloads edited in Photoshop/Illustrator; no source recorded anywhere. Nothing in the
  app, tests or CI uses them. **Still in git history** until purged (open decision).
  The shape images (`circle*`, `houghlines5.jpg`) are also unsourced but not medical.

- **File**: `historic-code/resources/Bone.png`–`Bone5.png`, `hand.png` (and the other
  sample images in that folder)
- **Description**: The repo is public and these images are tracked, so they are already
  published. Their source and licence are unknown (showcase-upgrade Q6, 2026-12-02:
  "no / unsure"). Medical images may also carry patient-identifying data or third-party
  copyright.
- **Severity**: Major (legal/privacy risk, not code)
- **Suggested fix**: Establish where each image came from. If cleared, add a credit and
  licence line in `historic-code/README` or `NOTICE`. If not, remove them from the tree
  (`git rm`) and decide whether to also purge them from history (`git filter-repo`;
  rewrites published commits, so coordinate before force-pushing).

### 12. UI sent 0 for fractional float parameters

- **Status**: Fixed 2026-12-02 in `src/web/static/js/app.js` (found while taking the
  README screenshot).
- **File**: `src/web/static/js/app.js` (parameter sliders)
- **Description**: The slider's value was set before its `step`, so the browser snapped it
  to the default step of 1: active contour's `alpha` (0.015) and `gamma` (0.001) were sent
  as 0, and the snake barely moved. The label showed the schema default, hiding it. Only
  defaults below 1 were affected; all other float defaults are whole numbers. No test
  covers the JS, so neither the golden nor the web tests (which call the API directly)
  could catch it.
- **Severity**: Major (wrong results from the UI with default settings)
- **Suggested follow-up**: A browser-level test (e.g. Playwright) that runs each algorithm
  from the UI at defaults and compares with its golden image.

### 1. Docker not verified end-to-end

- **Status**: Closed by showcase-upgrade E3 (`smoke` green on the PR, 2026-12-02). The
  health check called `/health`, but the route is `/api/health`, so the container could never
  turn healthy; fixed in `Dockerfile` and `compose.yaml`. The CI `smoke` job now builds the
  image, waits for health and processes a fixture image.

- **File**: `Dockerfile`, `docker-compose.yml`
- **Description**: Docker build and runtime have not been tested (no Docker daemon available in review environment). The Dockerfile may have issues with the gunicorn entry point syntax or missing system libraries.
- **Severity**: Major
- **Suggested fix**: Run `docker compose build && docker compose up` and verify application starts and processes an image successfully.

### 2. CI workflow not updated for new project structure

- **Status**: Closed by showcase-upgrade E2. CI calls the platform workflow, and
  `pythonpath = ["."]` in `pyproject.toml` removes the need for `PYTHONPATH=.`.

- **File**: `.github/workflows/ci.yml`
- **Description**: The CI workflow runs `pytest -v` from root but doesn't set `PYTHONPATH=.`, meaning tests will fail in CI with `ModuleNotFoundError`.
- **Severity**: Major
- **Suggested fix**: Update `ci.yml` to add `PYTHONPATH=.` environment variable and target `tests/` directory. Also update Python version to 3.12 (matches Dockerfile).

### 3. Distance measurement UI is awkward

- **File**: `src/core/algorithms.py` (registration), `src/web/static/js/app.js`
- **Description**: Distance measurement requires typing coordinates as "x,y" strings. The parameter type is `"choice"` which renders as a text input. Users have no way to click on the image to select points.
- **Severity**: Major (usability, not correctness)
- **Suggested fix**: For initial release, change param_type to a documented text input. Long-term, add click-to-select-point functionality in the frontend JS.

## Minor

### 4. Active contour test not included

- **Status**: Closed by showcase-upgrade E4 (`tests/test_segmentation.py`).

- **File**: `tests/`
- **Description**: No test file exists for `src/core/segmentation/active_contour.py`. The algorithm is tested indirectly via `test_service.py` (process_image can call it), but there are no unit tests for the function directly.
- **Severity**: Minor
- **Suggested fix**: Add `tests/test_segmentation.py` with tests for happy path, invalid parameters, and edge cases.

### 5. No test for the `_distance_wrapper` function

- **File**: `src/core/algorithms.py`
- **Description**: The `_distance_wrapper` that parses "x,y" strings to tuples is untested. Invalid coordinate strings (e.g., "abc,def") will raise unhandled exceptions.
- **Severity**: Minor
- **Suggested fix**: Add error handling in `_distance_wrapper` and a test that verifies graceful failure.

### 6. `register_all()` uses module-private `_registry` check

- **File**: `src/core/algorithms.py` line 19
- **Description**: `register_all()` checks `from src.core.registry import _registry` directly, accessing a private variable. This works but breaks encapsulation.
- **Severity**: Minor
- **Suggested fix**: Add a public `is_registered(identifier)` or `count()` function to the registry module and use that instead.

### 7. Missing `__init__.py` exports

- **File**: Various `__init__.py` files
- **Description**: Most `__init__.py` files only contain a docstring. They don't re-export public APIs, meaning users must import from the full path (e.g., `from src.core.edge_detection.canny import canny_edges` instead of `from src.core.edge_detection import canny_edges`).
- **Severity**: Minor
- **Suggested fix**: Add explicit exports to `__init__.py` files for public functions.

### 8. No request logging for algorithm identity

- **File**: `src/web/routes/api.py`
- **Description**: The process endpoint doesn't log which algorithm was requested before calling the service layer. If a request times out, there's no log entry showing what was attempted.
- **Severity**: Minor
- **Suggested fix**: Add `logger.info(f"Processing {algorithm_id}", extra={"algorithm": algorithm_id, "request_id": ...})` before calling `process_image`.

### 9. CSS style.css missing focus/accessibility styles

- **File**: `src/web/static/css/style.css`
- **Description**: No `:focus` styles for keyboard navigation. No `aria-label` attributes on interactive elements in the HTML template.
- **Severity**: Minor (accessibility)
- **Suggested fix**: Add `:focus-visible` outlines and ARIA labels to the template.

### 10. Active contour is slow enough to approach the request timeout

- **Status**: Fixed 2026-12-02 (branch `perf/active-contour-downscale`): the snake runs on
  a copy capped at 512 px and the contour is scaled back. Locally 1024 px 0.4s, 4096 px
  1.3s (was ~9s at 1024 px); perf test ~2.6s/run (was 8.9s); suite 33s to 14s. Images up
  to 512 px are unchanged (golden test passes). On CI ~3.6s/run (was ~19.4s),
  suite 77s to 30s; budget lowered from 60s to 12s.

- **File**: `src/core/segmentation/active_contour.py`, `Dockerfile` (gunicorn `--timeout 30`)
- **Description**: One run on a 1024×1024 image takes ~8.9s locally and ~19.4s on the CI
  runner (2026-12-02), already two-thirds of the 30s timeout. Larger
  X-rays (up to `MAX_IMAGE_DIMENSION` 4096) or a slower host could exceed gunicorn's 30s
  worker timeout, and the request fails. It also takes ~27s of the ~31s test run (3 timed
  runs in `tests/test_performance.py`).
- **Severity**: Minor
- **Suggested fix**: Downscale before the snake runs (it doesn't need full resolution),
  or cap `max_num_iter`; then time the perf test with a single run for slow algorithms.
