# Architecture Design Task

You are working on the Bone Edge Analysis repository.

Your task is to design the application architecture based on the completed discovery in `.spec/discovery/`.

Do not modify application code.
Do not implement features.
Do not write source code in `/src`.
Do not modify historic code.

The purpose of this task is to produce a concrete, actionable architecture that guides implementation.

---

# Inputs

Read and incorporate the following before making decisions:

- `.spec/discovery/repository.md`
- `.spec/discovery/current-architecture.md`
- `.spec/discovery/historic-code-inventory.md`
- `.spec/discovery/experiments.md`
- `.spec/discovery/technical-debt.md`
- `.spec/steering/product.md`
- `.spec/steering/architecture.md`
- `.spec/steering/coding.md`
- `.spec/steering/testing.md`

---

# Repository Context

The project is transitioning from experimental scripts in `/historic-code` to a maintainable web application in `/src`.

Key constraints:

- Do not import from `/historic-code`
- Historic code is a knowledge source only
- New code must be independently testable
- Core algorithm code must work without a web server (headless, importable)
- Algorithms must be separated from I/O and visualisation
- The application will be served via Flask and deployed in Docker

---

# Application Model

The application is a Flask web application running in Docker.

## User Workflow

```
User opens browser → navigates to application
    ↓
User uploads an X-ray image
    ↓
Application shows available algorithms with parameter controls
    ↓
User selects an algorithm and adjusts parameters (sliders, dropdowns)
    ↓
User submits analysis request (AJAX, no page reload)
    ↓
Server processes image with selected algorithm and parameters
    ↓
Results returned: annotated image + numeric measurements (JSON + image)
    ↓
Browser displays results inline (original vs processed side-by-side)
    ↓
User can adjust parameters and re-run, or try a different algorithm
    ↓
User can download annotated image or measurement data
```

## Technology Stack

- **Backend**: Flask (Python), serving both API endpoints and HTML templates
- **Frontend**: Server-rendered HTML templates + JavaScript for AJAX interactions
- **Image processing**: OpenCV (headless), numpy, scikit-image
- **Deployment**: Docker (single container), gunicorn as WSGI server
- **Image transfer**: Upload via multipart form; results returned as base64-encoded PNG in JSON response

## Architecture Layers

```
┌─────────────────────────────────┐
│  Browser (HTML/JS)              │  ← User interface, AJAX calls
├─────────────────────────────────┤
│  Flask routes + templates       │  ← Web layer (thin, validation only)
├─────────────────────────────────┤
│  Processing service layer       │  ← Orchestrates algorithm calls, encodes results
├─────────────────────────────────┤
│  Algorithm registry             │  ← Discovers and dispatches to algorithms
├─────────────────────────────────┤
│  Core algorithm modules         │  ← Pure functions, no Flask dependency
└─────────────────────────────────┘
```

Rules:

- Core algorithm modules must NOT import Flask or any web framework
- Flask routes must be thin — validate input, delegate to service layer, format response
- The service layer bridges web requests to algorithm calls
- Core modules must be usable without the web server (importable, testable standalone)
- The algorithm registry provides discoverability (list of algorithms, their parameter schemas)

## Algorithm Registry Pattern

Each algorithm must be registered with:

- A unique identifier (slug): e.g., `"canny_edge"`, `"hough_circle"`, `"kirsch_filter"`
- A display name: e.g., `"Canny Edge Detection"`
- A category: e.g., `"edge_detection"`, `"contours"`, `"circles"`, `"segmentation"`, `"measurement"`
- A parameter schema: describes each parameter's name, type, default, min, max, and description
- A callable: the function to execute

The frontend uses the registry to dynamically render algorithm options and parameter controls.
Adding a new algorithm should require only: implementing the function + registering it. No route changes.

## Parameter Schema

Each algorithm declares its parameters as a list of descriptors:

```
Parameter:
  - name: str (e.g., "threshold")
  - type: "int" | "float" | "bool" | "choice"
  - default: value
  - min: value (for int/float)
  - max: value (for int/float)
  - choices: list (for choice type)
  - description: str (shown as tooltip/label)
```

This schema is served to the frontend via an API endpoint, enabling auto-generated UI controls.

## Image Constraints

- Accepted formats: PNG, JPEG
- Maximum upload size: 10 MB
- Maximum dimensions: 4096 x 4096 pixels
- Images exceeding max dimensions are resized (preserving aspect ratio) before processing
- Colour images are accepted; conversion to grayscale happens in preprocessing where needed
- DICOM is a non-goal for the initial version

## Error Model

Define a consistent error approach across layers:

- **Core modules**: Raise `ValueError` for invalid inputs (wrong shape, dtype, out-of-range parameters)
- **Service layer**: Catches core exceptions, translates to structured error responses
- **Flask routes**: Return JSON error responses with `{"error": "message", "code": "ERROR_CODE"}`
- **Frontend**: Displays user-friendly error messages (not stack traces)

HTTP error codes:
- 400: Invalid request (bad parameters, unsupported format)
- 413: Image too large
- 422: Image valid but algorithm failed (e.g., no features detected)
- 500: Unexpected server error

---

# Objectives

Produce the following files.

## Architecture Design

Populate:

```
.spec/architecture/
```

Files:

- module-map.md
- interfaces.md
- data-flow.md
- dependencies.md
- implementation-order.md
- docker.md

---

# Requirements

## module-map.md

Define the complete module structure for `/src`.

For each module:

- Name
- Purpose (one sentence)
- Public API (function signatures with type hints)
- Internal structure (files within the module)
- Dependencies on other modules

Present as a tree:

```
src/
├── core/
│   ├── module_name/
│   │   ├── __init__.py
│   │   └── implementation_files.py
│   ├── registry.py            ← Algorithm registry
│   ├── types.py               ← Shared dataclasses and type definitions
│   └── exceptions.py          ← Custom exception hierarchy
├── service/
│   └── processing.py          ← Service layer orchestrating algorithms
├── web/
│   ├── app.py                 ← Flask app factory
│   ├── routes/
│   │   ├── api.py             ← JSON API endpoints (upload, process, list algorithms)
│   │   └── pages.py           ← HTML page routes
│   ├── templates/
│   └── static/
│       ├── css/
│       └── js/
├── config.py                  ← Application configuration
└── __init__.py
```

Rules:

- Each module must have a single clear responsibility
- Modules must not have circular dependencies
- Keep the structure flat where possible (avoid deep nesting)
- Prefer fewer modules with clear boundaries over many small ones
- Core modules must not import from web or service modules
- Service modules import from core only
- Web modules import from service only (not directly from core)

---

## interfaces.md

Define the contracts between modules.

For each public function:

- Full signature with type hints
- Docstring describing behaviour
- Input constraints (shape, dtype, value range)
- Output guarantees (shape, dtype, value range)
- Error conditions (what exceptions are raised and when)

Define shared data types:

- Use dataclasses for structured results
- Define them in `core/types.py`
- Document each field

Must include:

- Algorithm result dataclass (processed image + measurements + metadata)
- Parameter schema dataclass
- Algorithm registration dataclass
- Error response dataclass

Example format:

```python
@dataclass
class AnalysisResult:
    """Result of running an algorithm on an image."""
    output_image: np.ndarray       # Annotated result image (H x W x C, uint8)
    measurements: dict[str, float] # Named numeric measurements
    metadata: dict[str, str]       # Algorithm name, execution time, etc.
```

```python
@dataclass
class AlgorithmParam:
    """Schema for a single algorithm parameter."""
    name: str
    param_type: str                # "int", "float", "bool", "choice"
    default: int | float | bool | str
    min_value: int | float | None = None
    max_value: int | float | None = None
    choices: list[str] | None = None
    description: str = ""
```

```python
def detect_edges(image: np.ndarray, method: str = "canny", **params) -> np.ndarray:
    """Detect edges in a grayscale image.

    Args:
        image: Grayscale input (H x W, uint8, 0-255).
        method: Algorithm name ("canny", "sobel", "kirsch", "laplacian").
        **params: Algorithm-specific parameters.

    Returns:
        Edge map (H x W, uint8, 0 or 255 for binary methods, 0-255 for gradient methods).

    Raises:
        ValueError: If image is not 2D or not uint8.
        ValueError: If method is not recognised.
    """
```

---

## data-flow.md

Document how data moves through the system.

Define the processing pipeline from HTTP request to response:

```
Browser: User uploads image (multipart POST)
    ↓
Flask route (api.py): Validates file type and size, returns 400/413 on failure
    ↓
Service layer: Decodes uploaded bytes to numpy array (cv2.imdecode)
    ↓
Service layer: Validates dimensions, resizes if exceeding limits
    ↓
Service layer: Looks up algorithm in registry, validates parameters against schema
    ↓
Core module: Processes image, returns AnalysisResult
    ↓
Service layer: Encodes output_image to base64 PNG, serialises measurements
    ↓
Flask route: Returns JSON response {image_base64, measurements, metadata}
    ↓
Browser (JS): Renders result image and measurement table without page reload
```

For each stage:

- Input type and format
- Output type and format
- Which modules are responsible
- How stages connect

Document:

- How uploaded images are handled (in-memory, not written to disk)
- How result images are encoded and returned (base64 PNG in JSON)
- How algorithm parameters are passed from frontend to backend (JSON body in POST)
- What intermediate representations look like (numpy arrays)
- Error handling at each stage (validation failures, algorithm exceptions)
- How the algorithm list and parameter schemas are served (GET endpoint)

---

## dependencies.md

Define the dependency graph between modules.

Present as:

- A dependency table showing which modules import which
- A layered diagram (text-based) showing dependency direction
- Rules for dependency direction (what is allowed, what is forbidden)

Include external dependency mapping:

- Which modules depend on OpenCV
- Which modules depend on scikit-image
- Which modules depend on numpy only
- Which modules depend on Flask
- Which modules have no external dependencies beyond the standard library

Forbidden dependencies:

- Core modules must not import Flask, gunicorn, or any web library
- Service modules must not import Flask
- No module may import from `/historic-code`
- No circular dependencies at any level

Goal: identify which modules can be tested with minimal dependencies.

---

## implementation-order.md

Define the order in which modules should be built.

Criteria for ordering:

- Modules with no internal dependencies first
- Modules that enable the most downstream work next
- Modules that address the highest-value technical debt early
- Each step should produce a testable, usable increment
- Aim for a working end-to-end slice (one algorithm, served via Flask in Docker) as early as possible

For each implementation step:

- Module name
- What it delivers
- What it unblocks
- Estimated complexity (small / medium / large)
- Acceptance criteria (how to know it's done)
- Which historic code files inform this implementation

Format:

```
Step 1: module_name
- Delivers: ...
- Unblocks: ...
- Complexity: small
- Done when: ...
- Informed by: historic-code/src/file.py
```

The first end-to-end milestone should be:

- One working algorithm (suggest: Canny edge detection — simple, well-understood, fast)
- Served via Flask API
- Running in Docker
- Accessible in browser with image upload and result display

---

## docker.md

Define the Docker deployment strategy.

Document:

### Dockerfile

- Base image selection (consider OpenCV dependencies — python:3.12-slim + system deps vs larger base)
- Multi-stage build if appropriate (build stage for deps, runtime stage for app)
- Python dependency installation (pip install from requirements.txt)
- Application file copying
- Exposed port (5000)
- Entry point command: gunicorn with appropriate worker count
- Non-root user for security
- .dockerignore contents

### Docker Compose

- Service definition for the application
- Port mapping (host:container)
- Volume mounts for development (source code mount for hot reload)
- Environment variables (FLASK_ENV, UPLOAD_MAX_SIZE, etc.)
- Health check configuration

### Image Size Considerations

- Use opencv-python-headless (not opencv-python) — avoids GUI library dependencies
- Install only required system packages (libglib2.0-0, libsm6, libxext6, libxrender-dev)
- Remove apt cache after install
- Use .dockerignore to exclude historic-code, resources, .git, __pycache__

### Development Workflow

- `docker compose up` for local development
- Source code mounted as volume (changes reflected without rebuild)
- gunicorn with --reload flag in development
- `docker compose run app pytest` for running tests

### Production Considerations

- gunicorn with 2-4 workers (CPU-bound image processing, not I/O-bound)
- Request timeout: 30 seconds (algorithms should complete within this)
- Max upload size enforced at both nginx (if fronted) and Flask level
- No persistent storage required (stateless processing)
- Health check: GET /health returns 200
- Logging: JSON structured logs to stdout (Docker collects them)

### Logging and Observability

- Use Python `logging` module, configured at app startup
- Log format: JSON (timestamp, level, message, request_id)
- Log events: request received, algorithm started, algorithm completed (with duration), errors
- Logs written to stdout (Docker/container orchestrator handles collection)
- Request ID generated per request for tracing

---

# Design Constraints

Apply these constraints to all decisions:

- Python 3.12+
- Flask for the web layer
- Docker for deployment (single container)
- gunicorn as WSGI server in production
- numpy arrays as the primary image representation
- opencv-python-headless (no GUI dependencies)
- No GUI calls (cv2.imshow, plt.show) in any module — headless only
- All core functions must be callable programmatically (not just via web routes)
- Core modules must not depend on Flask
- Prefer composition over inheritance
- Prefer functions over classes unless state management is genuinely needed
- Keep the public API surface small — fewer functions with clear purposes
- Uploaded images processed in-memory (no disk writes for processing)
- Results must be JSON-serialisable (measurements) + base64-encodable (images)
- Algorithm execution must complete within 30 seconds (timeout at gunicorn level)
- Adding a new algorithm must not require changes to Flask routes

---

# Output Rules

- Be specific and concrete (function names, parameter names, types)
- Every interface must be implementable directly from the specification
- Do not leave TODOs in the architecture — make decisions
- If a decision requires more information, state the assumption made
- Separate "must have" from "nice to have" where relevant
- Align with the coding standards in `.spec/steering/coding.md`
- Align with the testing strategy in `.spec/steering/testing.md`
