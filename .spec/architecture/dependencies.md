# Dependencies

## Internal Dependency Graph

### Dependency Table

| Module | Imports From |
|--------|-------------|
| `core/types.py` | (none) |
| `core/exceptions.py` | (none) |
| `core/registry.py` | core/types, core/exceptions |
| `core/preprocessing/image.py` | core/exceptions |
| `core/edge_detection/canny.py` | core/types, core/exceptions, core/preprocessing |
| `core/edge_detection/sobel.py` | core/types, core/exceptions, core/preprocessing |
| `core/edge_detection/laplacian.py` | core/types, core/exceptions, core/preprocessing |
| `core/edge_detection/kirsch.py` | core/types, core/exceptions, core/preprocessing |
| `core/contours/threshold.py` | core/types, core/exceptions, core/preprocessing |
| `core/contours/canny.py` | core/types, core/exceptions, core/preprocessing |
| `core/shapes/circles.py` | core/types, core/exceptions, core/preprocessing |
| `core/segmentation/active_contour.py` | core/types, core/exceptions, core/preprocessing |
| `core/measurement/distance.py` | core/types, core/exceptions, core/preprocessing |
| `service/processing.py` | core/registry, core/types, core/exceptions, core/preprocessing |
| `web/app.py` | web/routes, config |
| `web/routes/api.py` | service/processing, core/exceptions, config |
| `web/routes/pages.py` | (none — serves templates only) |

---

## Layered Architecture Diagram

```
┌────────────────────────────────────────────────┐
│  Layer 4: WEB                                  │
│  web/app.py, web/routes/api.py, web/routes/    │
│  Depends on: service, config                   │
├────────────────────────────────────────────────┤
│  Layer 3: SERVICE                              │
│  service/processing.py                         │
│  Depends on: core                              │
├────────────────────────────────────────────────┤
│  Layer 2: CORE ALGORITHMS                      │
│  edge_detection/, contours/, shapes/,          │
│  segmentation/, measurement/                   │
│  Depends on: core foundation                   │
├────────────────────────────────────────────────┤
│  Layer 1: CORE FOUNDATION                      │
│  types.py, exceptions.py, registry.py,         │
│  preprocessing/                                │
│  Depends on: (nothing internal)                │
└────────────────────────────────────────────────┘
```

---

## Dependency Direction Rules

### Allowed

- Higher layers may import from lower layers
- Same-layer modules may import from shared foundation (Layer 1)
- Algorithm modules (Layer 2) may import from preprocessing, types, exceptions

### Forbidden

- **Core must NOT import from service or web** (Layers 1-2 cannot import Layers 3-4)
- **Service must NOT import from web** (Layer 3 cannot import Layer 4)
- **No circular dependencies** at any level
- **No imports from `/historic-code`**
- **Algorithm modules must NOT import from each other** (e.g., edge_detection cannot import from contours)

---

## External Dependency Mapping

### numpy only (no OpenCV, no scikit-image)

| Module | Notes |
|--------|-------|
| `core/types.py` | numpy for type annotations only |
| `core/exceptions.py` | No external deps (stdlib only) |
| `core/measurement/distance.py` | numpy for vector math (point_to_point, point_to_line functions) |
| `config.py` | No external deps (stdlib only) |

### numpy + OpenCV (opencv-python-headless)

| Module | Notes |
|--------|-------|
| `core/preprocessing/image.py` | cv2.imdecode, cv2.cvtColor, cv2.resize, cv2.GaussianBlur, cv2.imencode |
| `core/edge_detection/canny.py` | cv2.Canny |
| `core/edge_detection/sobel.py` | cv2.Sobel, cv2.GaussianBlur |
| `core/edge_detection/laplacian.py` | cv2.Laplacian |
| `core/edge_detection/kirsch.py` | cv2.filter2D, cv2.normalize |
| `core/contours/threshold.py` | cv2.threshold, cv2.findContours, cv2.drawContours |
| `core/contours/canny.py` | cv2.Canny, cv2.findContours, cv2.drawContours |
| `core/shapes/circles.py` | cv2.HoughCircles, cv2.circle |
| `core/measurement/distance.py` | cv2.line, cv2.circle, cv2.putText (for annotation only) |

### numpy + OpenCV + scikit-image

| Module | Notes |
|--------|-------|
| `core/segmentation/active_contour.py` | skimage.segmentation.active_contour, skimage.filters.gaussian |

### Flask

| Module | Notes |
|--------|-------|
| `web/app.py` | Flask app factory |
| `web/routes/api.py` | Flask Blueprint, request, jsonify |
| `web/routes/pages.py` | Flask Blueprint, render_template |

### gunicorn (runtime only, not imported in code)

Used as the WSGI server entry point. Not imported by any module.

---

## Testability by Dependency

Modules that can be tested with **minimal dependencies** (numpy only, fast):

- `core/types.py`
- `core/exceptions.py`
- `core/registry.py`
- `core/measurement/distance.py` (point_to_point, point_to_line functions)
- `config.py`

Modules that require **numpy + OpenCV** (still fast, no network/disk):

- `core/preprocessing/image.py`
- All `core/edge_detection/` modules
- All `core/contours/` modules
- `core/shapes/circles.py`
- `core/measurement/distance.py` (measure_distance function with annotation)

Modules that require **numpy + OpenCV + scikit-image** (slightly slower):

- `core/segmentation/active_contour.py`

Modules that require **Flask test client** (integration tests):

- `service/processing.py`
- `web/routes/api.py`
- `web/routes/pages.py`
- `web/app.py`

---

## External Dependency Summary

| Package | Version (pin) | Purpose | Used By |
|---------|---------------|---------|---------|
| numpy | >=1.26,<2.0 | Array operations, image representation | All core modules |
| opencv-python-headless | >=4.9,<5.0 | Image I/O, edge detection, contours, circles | Core algorithms, preprocessing |
| scikit-image | >=0.22,<1.0 | Active contour segmentation | core/segmentation only |
| Flask | >=3.0,<4.0 | Web framework | web/ layer only |
| gunicorn | >=22.0,<23.0 | WSGI server | Docker entrypoint only |
| pytest | >=8.0,<9.0 | Testing framework | Dev dependency only |
