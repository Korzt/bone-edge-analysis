# Implementation Order

## Guiding Principles

- Foundation first (types, exceptions, registry) — everything depends on these
- Preprocessing second — all algorithms need image decoding and conversion
- One algorithm third — enables end-to-end slice validation
- Remaining algorithms in parallel (no inter-dependencies)
- Service layer after core algorithms exist
- Web layer last (depends on everything below)
- Docker wraps the whole thing

---

## Step 1: Project Skeleton + Core Foundation

- **Delivers**: Package structure, `pyproject.toml`, `core/types.py`, `core/exceptions.py`, `config.py`
- **Unblocks**: Every subsequent module (all depend on types and exceptions)
- **Complexity**: Small
- **Done when**:
  - `pyproject.toml` exists with all dependencies pinned
  - `src/` is an importable package (`python -c "from src.core.types import AnalysisResult"`)
  - `tests/` directory exists with `conftest.py` providing synthetic image fixtures
  - `pytest tests/ -v` passes (even if only testing imports)
- **Informed by**: N/A (new infrastructure)

---

## Step 2: Algorithm Registry

- **Delivers**: `core/registry.py` — register, get, list, categories
- **Unblocks**: Service layer (needs registry to dispatch), all algorithm registrations
- **Complexity**: Small
- **Done when**:
  - Can register an algorithm and retrieve it by identifier
  - Duplicate registration raises ValueError
  - Unknown identifier raises AlgorithmNotFoundError
  - `list_algorithms()` returns sorted results
  - All tests pass
- **Informed by**: N/A (new pattern, no historic equivalent)

---

## Step 3: Preprocessing Module

- **Delivers**: `core/preprocessing/image.py` — decode, grayscale, resize, blur, encode
- **Unblocks**: All algorithm modules (all need image conversion)
- **Complexity**: Medium
- **Done when**:
  - `decode_image()` handles PNG and JPEG bytes
  - `decode_image()` raises InvalidImageError for corrupt/empty data
  - `to_grayscale()` handles both BGR and already-grayscale inputs
  - `resize_if_needed()` correctly preserves aspect ratio
  - `encode_image_to_base64()` produces valid base64 that decodes back to the same image
  - All tests pass (using synthetic images)
- **Informed by**: `historic-code/src/sobel_canny_comparison.py` (load_and_grayscale pattern)

---

## Step 4: Canny Edge Detection

- **Delivers**: `core/edge_detection/canny.py` — first working algorithm, registered in registry
- **Unblocks**: End-to-end slice (first algorithm available for web integration)
- **Complexity**: Small
- **Done when**:
  - `canny_edges()` accepts grayscale or BGR, returns AnalysisResult
  - Output image is binary (0 or 255)
  - Measurements include edge_pixel_count
  - Input validation works (raises for non-uint8, invalid thresholds)
  - Algorithm is registered in registry
  - All tests pass
- **Informed by**: `historic-code/src/sobel_canny_comparison.py` (canny_edges function), `historic-code/src/laplacian_sobel_canny.py`

---

## Step 5: Service Layer

- **Delivers**: `service/processing.py` — process_image, get_available_algorithms, validate_parameters
- **Unblocks**: Web layer (routes call service)
- **Complexity**: Medium
- **Done when**:
  - `process_image()` decodes bytes, calls algorithm, returns JSON-serialisable dict
  - `validate_parameters()` coerces types and validates ranges
  - `get_available_algorithms()` returns correctly-shaped dicts
  - Error cases propagate correct exception types
  - All tests pass (using the registered Canny algorithm as test target)
- **Informed by**: N/A (new orchestration layer)

---

## Step 6: Web Layer + Templates

- **Delivers**: Flask app factory, API routes, HTML template, static JS/CSS
- **Unblocks**: Docker (app must exist to containerise); user-facing application
- **Complexity**: Large
- **Done when**:
  - `GET /` serves the analysis page
  - `GET /api/algorithms` returns algorithm list JSON
  - `POST /api/process` accepts image + algorithm + parameters, returns result JSON
  - `GET /health` returns 200
  - Error responses use correct HTTP codes and JSON format
  - Frontend JS renders algorithm controls dynamically from schema
  - Frontend JS submits via AJAX, displays result image and measurements
  - Flask test client tests pass for all endpoints
- **Informed by**: N/A (new web layer)

---

## Step 7: Docker

- **Delivers**: `Dockerfile`, `docker-compose.yml`, `.dockerignore`
- **Unblocks**: Deployment, end-to-end verification in container
- **Complexity**: Medium
- **Done when**:
  - `docker compose build` succeeds
  - `docker compose up` starts the application
  - Application accessible at http://localhost:5000
  - `GET /health` returns 200 from container
  - Image upload and Canny processing works end-to-end in container
  - `docker compose run app pytest tests/ -v` passes all tests
- **Informed by**: N/A (new infrastructure)

---

## Step 8: Sobel Edge Detection

- **Delivers**: `core/edge_detection/sobel.py` — registered algorithm
- **Unblocks**: Full edge detection suite
- **Complexity**: Small
- **Done when**:
  - Supports x, y, and both directions
  - Returns gradient magnitude image (0-255)
  - Registered and appears in algorithm list
  - Tests verify directional edge response on synthetic images
- **Informed by**: `historic-code/src/sobel_canny_comparison.py` (sobel_edges function)

---

## Step 9: Laplacian Edge Detection

- **Delivers**: `core/edge_detection/laplacian.py` — registered algorithm
- **Unblocks**: Complete edge detection category
- **Complexity**: Small
- **Done when**:
  - Returns absolute Laplacian response
  - Registered and appears in algorithm list
  - Tests pass
- **Informed by**: `historic-code/src/laplacian_sobel_canny.py` (laplacian_edge function)

---

## Step 10: Kirsch Edge Detection

- **Delivers**: `core/edge_detection/kirsch.py` — registered algorithm
- **Unblocks**: Complete edge detection category
- **Complexity**: Small
- **Done when**:
  - Applies 8 compass kernels, returns max response
  - Rejects colour input (validates grayscale)
  - Registered and appears in algorithm list
  - Tests pass
- **Informed by**: `historic-code/src/kirsch_filter.py` (kirsch_filter function)

---

## Step 11: Threshold Contours

- **Delivers**: `core/contours/threshold.py` — registered algorithm
- **Unblocks**: Contour detection category
- **Complexity**: Small
- **Done when**:
  - Finds contours via binary threshold
  - Draws contours on colour copy of image
  - Measurements include contour_count
  - Registered and appears in algorithm list
  - Tests pass
- **Informed by**: `historic-code/src/threshold_contours.py` (threshold_and_contours function)

---

## Step 12: Canny Contours

- **Delivers**: `core/contours/canny.py` — registered algorithm
- **Unblocks**: Complete contour category
- **Complexity**: Small
- **Done when**:
  - Finds external contours via Canny edges
  - Draws contours on colour copy
  - Measurements include contour_count
  - Registered and appears in algorithm list
  - Tests pass
- **Informed by**: `historic-code/src/canny_contours.py` (canny_find_contours function)

---

## Step 13: Hough Circle Detection

- **Delivers**: `core/shapes/circles.py` — registered algorithm
- **Unblocks**: Shape detection category
- **Complexity**: Medium
- **Done when**:
  - Detects circles and draws them
  - Measurements include circle_count and per-circle coordinates
  - Handles "no circles found" gracefully (returns image unchanged, count=0)
  - Registered and appears in algorithm list
  - Tests pass (synthetic image with known circle)
- **Informed by**: `historic-code/src/hough_circle_detection.py` (detect_circles function)

---

## Step 14: Active Contour Segmentation

- **Delivers**: `core/segmentation/active_contour.py` — registered algorithm
- **Unblocks**: Segmentation category
- **Complexity**: Medium
- **Done when**:
  - Initialises circular snake at image centre
  - Evolves snake toward edges
  - Draws initial and final contours on image
  - Measurements include contour_points and perimeter_px
  - Registered and appears in algorithm list
  - Tests pass
- **Informed by**: `historic-code/src/active_contour_snake.py` (module-level logic, needs full rewrite)

---

## Step 15: Distance Measurement

- **Delivers**: `core/measurement/distance.py` — registered algorithm
- **Unblocks**: Measurement category
- **Complexity**: Medium
- **Done when**:
  - `point_to_point_distance()` and `point_to_line_distance()` are pure functions
  - `measure_distance()` annotates image with points, lines, and distance text
  - Supports both modes (point-to-point, point-to-line)
  - Registered and appears in algorithm list
  - Tests verify exact distances on known coordinates
- **Informed by**: `historic-code/src/bone_distance_measure.py` (point_to_point_distance, point_to_line_distance)

---

## Summary

| Step | Module | Complexity | Milestone |
|------|--------|-----------|-----------|
| 1 | Project skeleton + types + exceptions | Small | Foundation |
| 2 | Registry | Small | Foundation |
| 3 | Preprocessing | Medium | Foundation |
| 4 | Canny edge detection | Small | First algorithm |
| 5 | Service layer | Medium | Orchestration |
| 6 | Web layer + templates | Large | **End-to-end working app** |
| 7 | Docker | Medium | **Deployable container** |
| 8 | Sobel edge detection | Small | Algorithm expansion |
| 9 | Laplacian edge detection | Small | Algorithm expansion |
| 10 | Kirsch edge detection | Small | Algorithm expansion |
| 11 | Threshold contours | Small | Algorithm expansion |
| 12 | Canny contours | Small | Algorithm expansion |
| 13 | Hough circles | Medium | Algorithm expansion |
| 14 | Active contour | Medium | Algorithm expansion |
| 15 | Distance measurement | Medium | Algorithm expansion |

**First usable milestone**: After Step 7 — one algorithm, fully served, in Docker.
**Feature complete**: After Step 15 — all algorithms available.
