# Issues

## Critical

None found.

## Major

### 1. Docker not verified end-to-end

- **File**: `Dockerfile`, `docker-compose.yml`
- **Description**: Docker build and runtime have not been tested (no Docker daemon available in review environment). The Dockerfile may have issues with the gunicorn entry point syntax or missing system libraries.
- **Severity**: Major
- **Suggested fix**: Run `docker compose build && docker compose up` and verify application starts and processes an image successfully.

### 2. CI workflow not updated for new project structure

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
