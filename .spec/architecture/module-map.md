# Module Map

## Directory Structure

```
src/
├── __init__.py
├── config.py                          # Application configuration
├── core/
│   ├── __init__.py
│   ├── types.py                       # Shared dataclasses and type definitions
│   ├── exceptions.py                  # Custom exception hierarchy
│   ├── registry.py                    # Algorithm registry (discovery + dispatch)
│   ├── preprocessing/
│   │   ├── __init__.py
│   │   └── image.py                   # Image loading, grayscale, resize, blur
│   ├── edge_detection/
│   │   ├── __init__.py
│   │   ├── canny.py                   # Canny edge detection
│   │   ├── sobel.py                   # Sobel gradient edge detection
│   │   ├── laplacian.py              # Laplacian edge detection
│   │   └── kirsch.py                  # Kirsch compass edge detection
│   ├── contours/
│   │   ├── __init__.py
│   │   ├── threshold.py              # Contour detection via binary thresholding
│   │   └── canny.py                   # Contour detection via Canny edges
│   ├── shapes/
│   │   ├── __init__.py
│   │   └── circles.py                # Hough Circle Transform detection
│   ├── segmentation/
│   │   ├── __init__.py
│   │   └── active_contour.py         # Active contour (snake) segmentation
│   └── measurement/
│       ├── __init__.py
│       └── distance.py               # Point-to-point and point-to-line distance
├── service/
│   ├── __init__.py
│   └── processing.py                 # Orchestrates algorithm calls, encodes results
└── web/
    ├── __init__.py
    ├── app.py                         # Flask app factory
    ├── routes/
    │   ├── __init__.py
    │   ├── api.py                     # JSON API endpoints (process, list algorithms)
    │   └── pages.py                   # HTML page routes (homepage)
    ├── templates/
    │   ├── base.html                  # Base layout template
    │   └── index.html                 # Main analysis page
    └── static/
        ├── css/
        │   └── style.css             # Application styles
        └── js/
            └── app.js                 # Frontend logic (AJAX, dynamic controls)
```

---

## Module Definitions

### src/config.py

**Purpose**: Centralised application configuration with environment variable support.

**Public API**:

```python
class Config:
    """Application configuration loaded from environment variables."""
    UPLOAD_MAX_SIZE: int = 10 * 1024 * 1024  # 10 MB
    MAX_IMAGE_DIMENSION: int = 4096
    ALLOWED_EXTENSIONS: set[str] = {"png", "jpg", "jpeg"}
    REQUEST_TIMEOUT: int = 30
    LOG_LEVEL: str = "INFO"
    LOG_FORMAT: str = "json"
```

**Dependencies**: None (standard library only).

---

### src/core/types.py

**Purpose**: Shared dataclasses used across all core modules.

**Public API**:

```python
@dataclass
class AnalysisResult:
    output_image: np.ndarray
    measurements: dict[str, float]
    metadata: dict[str, str]

@dataclass
class AlgorithmParam:
    name: str
    param_type: str  # "int", "float", "bool", "choice"
    default: int | float | bool | str
    min_value: int | float | None = None
    max_value: int | float | None = None
    choices: list[str] | None = None
    description: str = ""

@dataclass
class AlgorithmInfo:
    identifier: str
    display_name: str
    category: str
    description: str
    parameters: list[AlgorithmParam]
    callable: Callable[..., AnalysisResult]
```

**Dependencies**: numpy (for type annotations only).

---

### src/core/exceptions.py

**Purpose**: Custom exceptions for structured error handling across layers.

**Public API**:

```python
class BoneEdgeError(Exception):
    """Base exception for all application errors."""

class InvalidImageError(BoneEdgeError):
    """Raised when input image is invalid (wrong format, size, dtype)."""

class AlgorithmError(BoneEdgeError):
    """Raised when an algorithm fails during processing."""

class AlgorithmNotFoundError(BoneEdgeError):
    """Raised when a requested algorithm identifier is not in the registry."""

class InvalidParameterError(BoneEdgeError):
    """Raised when algorithm parameters fail validation."""
```

**Dependencies**: None (standard library only).

---

### src/core/registry.py

**Purpose**: Algorithm registry enabling discovery and dispatch without coupling to web layer.

**Public API**:

```python
def register(
    identifier: str,
    display_name: str,
    category: str,
    description: str,
    parameters: list[AlgorithmParam],
    callable: Callable[..., AnalysisResult],
) -> None:
    """Register an algorithm with the global registry."""

def get_algorithm(identifier: str) -> AlgorithmInfo:
    """Retrieve a registered algorithm by identifier. Raises AlgorithmNotFoundError."""

def list_algorithms() -> list[AlgorithmInfo]:
    """Return all registered algorithms."""

def list_categories() -> list[str]:
    """Return unique category names."""
```

**Dependencies**: core/types, core/exceptions.

---

### src/core/preprocessing/image.py

**Purpose**: Image loading, format conversion, and normalisation utilities.

**Public API**:

```python
def decode_image(image_bytes: bytes) -> np.ndarray:
    """Decode image bytes (PNG/JPEG) to BGR numpy array. Raises InvalidImageError."""

def to_grayscale(image: np.ndarray) -> np.ndarray:
    """Convert BGR image to grayscale. Returns unchanged if already grayscale."""

def resize_if_needed(image: np.ndarray, max_dimension: int = 4096) -> np.ndarray:
    """Resize image if any dimension exceeds max_dimension. Preserves aspect ratio."""

def gaussian_blur(image: np.ndarray, kernel_size: int = 5) -> np.ndarray:
    """Apply Gaussian blur. kernel_size must be odd and positive."""

def encode_image_to_png_bytes(image: np.ndarray) -> bytes:
    """Encode numpy image to PNG bytes."""

def encode_image_to_base64(image: np.ndarray) -> str:
    """Encode numpy image to base64 string (PNG format)."""
```

**Dependencies**: numpy, opencv-python-headless. No other core modules.

---

### src/core/edge_detection/canny.py

**Purpose**: Canny edge detection with configurable thresholds.

**Public API**:

```python
def canny_edges(image: np.ndarray, threshold1: float = 100.0, threshold2: float = 200.0) -> AnalysisResult:
    """Apply Canny edge detection to a grayscale image."""
```

**Dependencies**: numpy, opencv-python-headless, core/types, core/preprocessing.

---

### src/core/edge_detection/sobel.py

**Purpose**: Sobel gradient edge detection (X, Y, and combined).

**Public API**:

```python
def sobel_edges(image: np.ndarray, kernel_size: int = 5, direction: str = "both") -> AnalysisResult:
    """Apply Sobel edge detection. Direction: 'x', 'y', or 'both'."""
```

**Dependencies**: numpy, opencv-python-headless, core/types, core/preprocessing.

---

### src/core/edge_detection/laplacian.py

**Purpose**: Laplacian of Gaussian edge detection.

**Public API**:

```python
def laplacian_edges(image: np.ndarray, kernel_size: int = 3) -> AnalysisResult:
    """Apply Laplacian edge detection to a grayscale image."""
```

**Dependencies**: numpy, opencv-python-headless, core/types, core/preprocessing.

---

### src/core/edge_detection/kirsch.py

**Purpose**: Kirsch compass edge detection using 8 directional kernels.

**Public API**:

```python
def kirsch_edges(image: np.ndarray) -> AnalysisResult:
    """Apply Kirsch compass edge detection (max of 8 directional responses)."""
```

**Dependencies**: numpy, opencv-python-headless, core/types, core/preprocessing.

---

### src/core/contours/threshold.py

**Purpose**: Contour extraction via binary thresholding.

**Public API**:

```python
def threshold_contours(image: np.ndarray, threshold_value: int = 127, draw_colour: tuple[int, int, int] = (0, 255, 0)) -> AnalysisResult:
    """Find and draw contours using binary thresholding."""
```

**Dependencies**: numpy, opencv-python-headless, core/types, core/preprocessing.

---

### src/core/contours/canny.py

**Purpose**: Contour extraction via Canny edge maps.

**Public API**:

```python
def canny_contours(image: np.ndarray, threshold1: float = 35.0, threshold2: float = 75.0, draw_colour: tuple[int, int, int] = (0, 255, 0)) -> AnalysisResult:
    """Find and draw external contours using Canny edge detection."""
```

**Dependencies**: numpy, opencv-python-headless, core/types, core/preprocessing.

---

### src/core/shapes/circles.py

**Purpose**: Circle detection using Hough Circle Transform.

**Public API**:

```python
def detect_circles(image: np.ndarray, param1: float = 50.0, param2: float = 30.0, min_radius: int = 1, max_radius: int = 100, draw_colour: tuple[int, int, int] = (0, 255, 0)) -> AnalysisResult:
    """Detect circles using Hough Circle Transform and draw them on the image."""
```

**Dependencies**: numpy, opencv-python-headless, core/types, core/preprocessing.

---

### src/core/segmentation/active_contour.py

**Purpose**: Active contour (snake) segmentation for boundary extraction.

**Public API**:

```python
def active_contour_segmentation(image: np.ndarray, alpha: float = 0.015, beta: float = 10.0, gamma: float = 0.001, initial_radius: int = 100) -> AnalysisResult:
    """Segment using active contour (snake) model with circular initialisation."""
```

**Dependencies**: numpy, opencv-python-headless, scikit-image, core/types, core/preprocessing.

---

### src/core/measurement/distance.py

**Purpose**: Geometric distance calculations between points and lines.

**Public API**:

```python
def measure_distance(image: np.ndarray, point1: tuple[int, int], point2: tuple[int, int], mode: str = "point_to_point") -> AnalysisResult:
    """Measure distance between geometric features and annotate on image.
    Modes: 'point_to_point', 'point_to_line' (point1=point, point2=line_start, requires line_end param)."""

def point_to_point_distance(pt1: tuple[float, float], pt2: tuple[float, float]) -> float:
    """Calculate Euclidean distance between two points."""

def point_to_line_distance(point: tuple[float, float], line_start: tuple[float, float], line_end: tuple[float, float]) -> float:
    """Calculate perpendicular distance from a point to a line."""
```

**Dependencies**: numpy, opencv-python-headless, core/types.

---

### src/service/processing.py

**Purpose**: Orchestrates algorithm execution — bridges web requests to core modules.

**Public API**:

```python
def process_image(image_bytes: bytes, algorithm_id: str, parameters: dict) -> dict:
    """Process uploaded image with specified algorithm. Returns JSON-serialisable result dict."""

def get_available_algorithms() -> list[dict]:
    """Return list of algorithms with their parameter schemas (JSON-serialisable)."""

def validate_parameters(algorithm_id: str, parameters: dict) -> dict:
    """Validate and coerce parameters against algorithm schema. Raises InvalidParameterError."""
```

**Dependencies**: core/registry, core/types, core/exceptions, core/preprocessing.

---

### src/web/app.py

**Purpose**: Flask application factory.

**Public API**:

```python
def create_app(config: Config | None = None) -> Flask:
    """Create and configure the Flask application."""
```

**Dependencies**: Flask, src/config, src/web/routes.

---

### src/web/routes/api.py

**Purpose**: JSON API endpoints for image processing and algorithm discovery.

**Endpoints**:

- `GET /api/algorithms` — Returns list of algorithms with parameter schemas
- `POST /api/process` — Accepts image upload + algorithm ID + parameters, returns result JSON
- `GET /health` — Health check endpoint

**Dependencies**: Flask, src/service/processing.

---

### src/web/routes/pages.py

**Purpose**: HTML page routes.

**Endpoints**:

- `GET /` — Main analysis page (serves index.html template)

**Dependencies**: Flask.
