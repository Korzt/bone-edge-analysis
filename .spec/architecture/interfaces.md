# Interfaces

## Shared Data Types

All defined in `src/core/types.py`.

```python
from dataclasses import dataclass, field
from typing import Callable
import numpy as np


@dataclass
class AnalysisResult:
    """Result of running an algorithm on an image.

    Attributes:
        output_image: Annotated result image (H x W or H x W x 3, uint8, 0-255).
            For edge detection: grayscale edge map.
            For contours/circles/measurement: BGR image with annotations drawn.
        measurements: Named numeric measurements produced by the algorithm.
            Keys are descriptive (e.g., "contour_count", "distance_px").
            Empty dict if algorithm produces no measurements.
        metadata: Contextual information about the execution.
            Always includes "algorithm" (identifier) and "duration_ms" (execution time).
    """
    output_image: np.ndarray
    measurements: dict[str, float] = field(default_factory=dict)
    metadata: dict[str, str] = field(default_factory=dict)


@dataclass
class AlgorithmParam:
    """Schema for a single algorithm parameter.

    Attributes:
        name: Parameter identifier (used as key in parameter dict).
        param_type: One of "int", "float", "bool", "choice".
        default: Default value if not specified by user.
        min_value: Minimum allowed value (int/float types only). None if unconstrained.
        max_value: Maximum allowed value (int/float types only). None if unconstrained.
        choices: Allowed values (choice type only). None for other types.
        description: Human-readable description shown in UI.
    """
    name: str
    param_type: str
    default: int | float | bool | str
    min_value: int | float | None = None
    max_value: int | float | None = None
    choices: list[str] | None = None
    description: str = ""


@dataclass
class AlgorithmInfo:
    """Registration entry for an algorithm.

    Attributes:
        identifier: Unique slug (e.g., "canny_edge"). Used in API requests.
        display_name: Human-readable name (e.g., "Canny Edge Detection").
        category: Grouping category (e.g., "edge_detection", "contours", "shapes", "segmentation", "measurement").
        description: One-sentence description of what the algorithm does.
        parameters: List of parameter schemas for this algorithm.
        callable: Function to invoke. Signature: (image: np.ndarray, **params) -> AnalysisResult.
    """
    identifier: str
    display_name: str
    category: str
    description: str
    parameters: list[AlgorithmParam]
    callable: Callable[..., AnalysisResult]
```

---

## Custom Exceptions

All defined in `src/core/exceptions.py`.

```python
class BoneEdgeError(Exception):
    """Base exception for all application errors."""
    pass


class InvalidImageError(BoneEdgeError):
    """Raised when input image is invalid.

    Conditions:
        - Image bytes cannot be decoded (corrupt or unsupported format)
        - Image is not 2D (grayscale) or 3D (colour)
        - Image dtype is not uint8
        - Image dimensions are zero
    """
    pass


class AlgorithmError(BoneEdgeError):
    """Raised when an algorithm fails during processing.

    Conditions:
        - Algorithm produces no output (e.g., no circles detected and algorithm cannot continue)
        - Internal processing error within algorithm logic
    """
    pass


class AlgorithmNotFoundError(BoneEdgeError):
    """Raised when a requested algorithm identifier is not in the registry.

    Conditions:
        - Identifier string does not match any registered algorithm
    """
    pass


class InvalidParameterError(BoneEdgeError):
    """Raised when algorithm parameters fail validation.

    Conditions:
        - Parameter value outside min/max range
        - Parameter type does not match schema
        - Required parameter missing
        - Unknown parameter name provided
    """
    pass
```

---

## Core Module Interfaces

### src/core/preprocessing/image.py

```python
import numpy as np


def decode_image(image_bytes: bytes) -> np.ndarray:
    """Decode image bytes to a BGR numpy array.

    Args:
        image_bytes: Raw file bytes (PNG or JPEG format).

    Returns:
        BGR colour image (H x W x 3, uint8, 0-255).

    Raises:
        InvalidImageError: If bytes cannot be decoded to a valid image.
        InvalidImageError: If decoded image has zero dimensions.
    """


def to_grayscale(image: np.ndarray) -> np.ndarray:
    """Convert image to grayscale.

    Args:
        image: Input image. Either BGR (H x W x 3, uint8) or already grayscale (H x W, uint8).

    Returns:
        Grayscale image (H x W, uint8, 0-255).
        If input is already grayscale (2D), returns it unchanged.

    Raises:
        InvalidImageError: If image is not 2D or 3D.
        InvalidImageError: If image dtype is not uint8.
    """


def resize_if_needed(image: np.ndarray, max_dimension: int = 4096) -> np.ndarray:
    """Resize image if any dimension exceeds max_dimension.

    Preserves aspect ratio. Uses area interpolation for downscaling.

    Args:
        image: Input image (any shape, uint8).
        max_dimension: Maximum allowed width or height in pixels.

    Returns:
        Resized image (uint8). Same as input if no resizing needed.

    Raises:
        ValueError: If max_dimension is less than 1.
    """


def gaussian_blur(image: np.ndarray, kernel_size: int = 5) -> np.ndarray:
    """Apply Gaussian blur to an image.

    Args:
        image: Input image (H x W or H x W x 3, uint8).
        kernel_size: Size of the Gaussian kernel. Must be odd and >= 1.

    Returns:
        Blurred image (same shape and dtype as input).

    Raises:
        ValueError: If kernel_size is not odd or is less than 1.
    """


def encode_image_to_png_bytes(image: np.ndarray) -> bytes:
    """Encode numpy image to PNG bytes.

    Args:
        image: Image to encode (H x W or H x W x 3, uint8).

    Returns:
        PNG-encoded bytes.

    Raises:
        InvalidImageError: If image cannot be encoded.
    """


def encode_image_to_base64(image: np.ndarray) -> str:
    """Encode numpy image to base64 string (PNG format).

    Args:
        image: Image to encode (H x W or H x W x 3, uint8).

    Returns:
        Base64-encoded PNG string (no data URI prefix).

    Raises:
        InvalidImageError: If image cannot be encoded.
    """
```

---

### src/core/edge_detection/canny.py

```python
import numpy as np
from src.core.types import AnalysisResult


def canny_edges(image: np.ndarray, threshold1: float = 100.0, threshold2: float = 200.0) -> AnalysisResult:
    """Apply Canny edge detection to a grayscale image.

    Uses OpenCV Canny with double threshold hysteresis.

    Args:
        image: Grayscale input (H x W, uint8, 0-255).
            If BGR (H x W x 3) is passed, it will be converted to grayscale.
        threshold1: Lower threshold for hysteresis (0-500).
        threshold2: Upper threshold for hysteresis (0-500). Should be > threshold1.

    Returns:
        AnalysisResult where:
            output_image: Binary edge map (H x W, uint8, values 0 or 255).
            measurements: {"edge_pixel_count": float} — number of edge pixels detected.
            metadata: {"algorithm": "canny_edge"}.

    Raises:
        InvalidImageError: If image is not uint8 or has invalid dimensions.
        InvalidParameterError: If thresholds are negative or threshold2 < threshold1.
    """
```

---

### src/core/edge_detection/sobel.py

```python
import numpy as np
from src.core.types import AnalysisResult


def sobel_edges(image: np.ndarray, kernel_size: int = 5, direction: str = "both") -> AnalysisResult:
    """Apply Sobel gradient edge detection.

    Computes gradient magnitude. For "both" direction, combines X and Y gradients.

    Args:
        image: Grayscale input (H x W, uint8, 0-255).
            If BGR is passed, it will be converted to grayscale.
        kernel_size: Sobel kernel size. Must be 1, 3, 5, or 7.
        direction: Gradient direction — "x" (horizontal edges), "y" (vertical edges), or "both".

    Returns:
        AnalysisResult where:
            output_image: Gradient magnitude image (H x W, uint8, 0-255).
            measurements: {"mean_gradient": float} — mean gradient intensity.
            metadata: {"algorithm": "sobel_edge", "direction": direction}.

    Raises:
        InvalidImageError: If image is not uint8 or has invalid dimensions.
        InvalidParameterError: If kernel_size not in [1, 3, 5, 7] or direction not recognised.
    """
```

---

### src/core/edge_detection/laplacian.py

```python
import numpy as np
from src.core.types import AnalysisResult


def laplacian_edges(image: np.ndarray, kernel_size: int = 3) -> AnalysisResult:
    """Apply Laplacian edge detection.

    Computes second-order derivative to detect regions of rapid intensity change.

    Args:
        image: Grayscale input (H x W, uint8, 0-255).
            If BGR is passed, it will be converted to grayscale.
        kernel_size: Laplacian kernel size. Must be 1, 3, 5, or 7.

    Returns:
        AnalysisResult where:
            output_image: Absolute Laplacian response (H x W, uint8, 0-255).
            measurements: {"edge_pixel_count": float} — pixels above half-max intensity.
            metadata: {"algorithm": "laplacian_edge"}.

    Raises:
        InvalidImageError: If image is not uint8 or has invalid dimensions.
        InvalidParameterError: If kernel_size not in [1, 3, 5, 7].
    """
```

---

### src/core/edge_detection/kirsch.py

```python
import numpy as np
from src.core.types import AnalysisResult


def kirsch_edges(image: np.ndarray) -> AnalysisResult:
    """Apply Kirsch compass edge detection using 8 directional kernels.

    Convolves image with 8 Kirsch kernels and takes the maximum response at each pixel.

    Args:
        image: Grayscale input (H x W, uint8, 0-255).
            If BGR is passed, it will be converted to grayscale.

    Returns:
        AnalysisResult where:
            output_image: Maximum Kirsch response (H x W, uint8, 0-255).
            measurements: {"edge_pixel_count": float} — pixels above threshold (128).
            metadata: {"algorithm": "kirsch_edge"}.

    Raises:
        InvalidImageError: If image is not uint8 or has invalid dimensions.
    """
```

---

### src/core/contours/threshold.py

```python
import numpy as np
from src.core.types import AnalysisResult


def threshold_contours(
    image: np.ndarray,
    threshold_value: int = 127,
    draw_colour: tuple[int, int, int] = (0, 255, 0),
) -> AnalysisResult:
    """Find and draw contours using binary thresholding.

    Applies global binary threshold, then finds all contours (full hierarchy).

    Args:
        image: Input image (H x W or H x W x 3, uint8).
            Colour images are converted to grayscale for thresholding.
            Contours are drawn on the colour version (or a BGR conversion of grayscale).
        threshold_value: Binary threshold value (0-255).
        draw_colour: BGR colour for drawn contours.

    Returns:
        AnalysisResult where:
            output_image: BGR image with contours drawn (H x W x 3, uint8).
            measurements: {"contour_count": float} — number of contours found.
            metadata: {"algorithm": "threshold_contours"}.

    Raises:
        InvalidImageError: If image is not uint8 or has invalid dimensions.
        InvalidParameterError: If threshold_value not in range 0-255.
    """
```

---

### src/core/contours/canny.py

```python
import numpy as np
from src.core.types import AnalysisResult


def canny_contours(
    image: np.ndarray,
    threshold1: float = 35.0,
    threshold2: float = 75.0,
    draw_colour: tuple[int, int, int] = (0, 255, 0),
) -> AnalysisResult:
    """Find and draw external contours using Canny edge detection.

    Applies Canny edge detection then finds external contours only.

    Args:
        image: Input image (H x W or H x W x 3, uint8).
            Colour images are converted to grayscale for edge detection.
            Contours are drawn on the colour version.
        threshold1: Canny lower threshold (0-500).
        threshold2: Canny upper threshold (0-500).
        draw_colour: BGR colour for drawn contours.

    Returns:
        AnalysisResult where:
            output_image: BGR image with contours drawn (H x W x 3, uint8).
            measurements: {"contour_count": float} — number of external contours found.
            metadata: {"algorithm": "canny_contours"}.

    Raises:
        InvalidImageError: If image is not uint8 or has invalid dimensions.
        InvalidParameterError: If thresholds are negative.
    """
```

---

### src/core/shapes/circles.py

```python
import numpy as np
from src.core.types import AnalysisResult


def detect_circles(
    image: np.ndarray,
    param1: float = 50.0,
    param2: float = 30.0,
    min_radius: int = 1,
    max_radius: int = 100,
    draw_colour: tuple[int, int, int] = (0, 255, 0),
) -> AnalysisResult:
    """Detect circles using Hough Circle Transform.

    Uses OpenCV HoughCircles with HOUGH_GRADIENT method.
    Draws detected circles and their centres on the image.

    Args:
        image: Input image (H x W or H x W x 3, uint8).
            Converted to grayscale for detection; circles drawn on colour copy.
        param1: Canny upper threshold used internally by HoughCircles (10-300).
        param2: Accumulator threshold — smaller = more circles detected (10-100).
        min_radius: Minimum circle radius in pixels (>= 0).
        max_radius: Maximum circle radius in pixels (> min_radius).
        draw_colour: BGR colour for drawn circles.

    Returns:
        AnalysisResult where:
            output_image: BGR image with circles drawn (H x W x 3, uint8).
            measurements: {
                "circle_count": float,
                "circle_0_x": float, "circle_0_y": float, "circle_0_radius": float,
                ... (for each detected circle, up to 10)
            }.
            metadata: {"algorithm": "hough_circles"}.

    Raises:
        InvalidImageError: If image is not uint8 or has invalid dimensions.
        InvalidParameterError: If min_radius >= max_radius or params are negative.
    """
```

---

### src/core/segmentation/active_contour.py

```python
import numpy as np
from src.core.types import AnalysisResult


def active_contour_segmentation(
    image: np.ndarray,
    alpha: float = 0.015,
    beta: float = 10.0,
    gamma: float = 0.001,
    initial_radius: int = 100,
) -> AnalysisResult:
    """Segment using active contour (snake) model.

    Initialises a circular contour at the image centre and evolves it toward edges.
    Uses scikit-image active_contour with Gaussian smoothing.

    Args:
        image: Input image (H x W or H x W x 3, uint8).
            Converted to grayscale for segmentation.
            Snake contour drawn on colour copy.
        alpha: Snake length shape parameter (continuity). Higher = smoother.
        beta: Snake smoothness parameter (curvature). Higher = fewer corners.
        gamma: Time step for evolution. Higher = faster but less stable.
        initial_radius: Radius of initial circular contour in pixels (10-500).

    Returns:
        AnalysisResult where:
            output_image: BGR image with initial (red) and final (blue) contours drawn (H x W x 3, uint8).
            measurements: {
                "contour_points": float (number of snake points),
                "perimeter_px": float (approximate perimeter in pixels),
            }.
            metadata: {"algorithm": "active_contour"}.

    Raises:
        InvalidImageError: If image is not uint8 or has invalid dimensions.
        InvalidParameterError: If alpha/beta/gamma are negative or initial_radius < 10.
        AlgorithmError: If snake fails to converge.
    """
```

---

### src/core/measurement/distance.py

```python
import numpy as np
from src.core.types import AnalysisResult


def point_to_point_distance(pt1: tuple[float, float], pt2: tuple[float, float]) -> float:
    """Calculate Euclidean distance between two 2D points.

    Args:
        pt1: First point (x, y).
        pt2: Second point (x, y).

    Returns:
        Euclidean distance as float. Always >= 0.
    """


def point_to_line_distance(
    point: tuple[float, float],
    line_start: tuple[float, float],
    line_end: tuple[float, float],
) -> float:
    """Calculate perpendicular distance from a point to a line.

    Uses the cross product method for numerical stability.

    Args:
        point: The point (x, y).
        line_start: Start of the line segment (x, y).
        line_end: End of the line segment (x, y).

    Returns:
        Perpendicular distance as float. Always >= 0.
        If line_start == line_end, returns distance from point to that single point.
    """


def measure_distance(
    image: np.ndarray,
    point1: tuple[int, int],
    point2: tuple[int, int],
    mode: str = "point_to_point",
    line_end: tuple[int, int] | None = None,
) -> AnalysisResult:
    """Measure distance and annotate on image.

    Args:
        image: Input image (H x W or H x W x 3, uint8). Annotations drawn on colour copy.
        point1: First point (x, y) in pixel coordinates.
        point2: Second point (x, y) in pixel coordinates.
            For "point_to_point": the second point.
            For "point_to_line": the line start point.
        mode: "point_to_point" or "point_to_line".
        line_end: Required for "point_to_line" mode. End of the reference line (x, y).

    Returns:
        AnalysisResult where:
            output_image: BGR image with points, lines, and distance annotated (H x W x 3, uint8).
            measurements: {"distance_px": float} — measured distance in pixels.
            metadata: {"algorithm": "distance_measurement", "mode": mode}.

    Raises:
        InvalidImageError: If image is not uint8 or has invalid dimensions.
        InvalidParameterError: If mode is "point_to_line" and line_end is None.
        InvalidParameterError: If points are outside image bounds.
        InvalidParameterError: If mode is not recognised.
    """
```

---

### src/core/registry.py

```python
from src.core.types import AlgorithmInfo, AlgorithmParam, AnalysisResult
from src.core.exceptions import AlgorithmNotFoundError
from typing import Callable


def register(
    identifier: str,
    display_name: str,
    category: str,
    description: str,
    parameters: list[AlgorithmParam],
    callable: Callable[..., AnalysisResult],
) -> None:
    """Register an algorithm with the global registry.

    Args:
        identifier: Unique slug (lowercase, underscores). Must not already exist.
        display_name: Human-readable name.
        category: Grouping category.
        description: One-sentence description.
        parameters: Parameter schema list.
        callable: Function to execute. Must accept (image: np.ndarray, **params) -> AnalysisResult.

    Raises:
        ValueError: If identifier is already registered.
        ValueError: If identifier is empty or contains invalid characters.
    """


def get_algorithm(identifier: str) -> AlgorithmInfo:
    """Retrieve a registered algorithm by identifier.

    Args:
        identifier: The algorithm slug.

    Returns:
        AlgorithmInfo for the requested algorithm.

    Raises:
        AlgorithmNotFoundError: If identifier is not registered.
    """


def list_algorithms() -> list[AlgorithmInfo]:
    """Return all registered algorithms, ordered by category then display_name.

    Returns:
        List of AlgorithmInfo. Empty list if no algorithms registered.
    """


def list_categories() -> list[str]:
    """Return sorted unique category names from all registered algorithms.

    Returns:
        List of category strings. Empty list if no algorithms registered.
    """
```

---

### src/service/processing.py

```python
def process_image(image_bytes: bytes, algorithm_id: str, parameters: dict) -> dict:
    """Process uploaded image with specified algorithm.

    Orchestrates: decode → validate → preprocess → execute → encode result.

    Args:
        image_bytes: Raw uploaded file bytes.
        algorithm_id: Registered algorithm identifier.
        parameters: Dict of parameter name → value (from frontend).

    Returns:
        JSON-serialisable dict:
        {
            "image_base64": str,           # Base64-encoded PNG of result image
            "measurements": dict[str, float],
            "metadata": dict[str, str],
        }

    Raises:
        InvalidImageError: If image cannot be decoded.
        AlgorithmNotFoundError: If algorithm_id not registered.
        InvalidParameterError: If parameters fail validation.
        AlgorithmError: If algorithm execution fails.
    """


def get_available_algorithms() -> list[dict]:
    """Return algorithm list with parameter schemas, JSON-serialisable.

    Returns:
        List of dicts, each containing:
        {
            "identifier": str,
            "display_name": str,
            "category": str,
            "description": str,
            "parameters": [
                {"name": str, "param_type": str, "default": ..., "min_value": ..., "max_value": ..., "choices": ..., "description": str},
                ...
            ]
        }
    """


def validate_parameters(algorithm_id: str, parameters: dict) -> dict:
    """Validate and coerce parameters against algorithm schema.

    Coerces string values to correct types where possible.
    Applies defaults for missing parameters.

    Args:
        algorithm_id: Registered algorithm identifier.
        parameters: Raw parameter dict (may contain strings from form submission).

    Returns:
        Validated and coerced parameter dict ready for algorithm execution.

    Raises:
        AlgorithmNotFoundError: If algorithm_id not registered.
        InvalidParameterError: If any parameter fails validation.
    """
```

---

### src/web/routes/api.py

```python
# Flask route definitions — thin handlers only

# GET /api/algorithms
# Returns: JSON list of algorithms with parameter schemas
# Status: 200

# POST /api/process
# Accepts: multipart/form-data with fields:
#   - image: file upload (PNG/JPEG)
#   - algorithm: string (algorithm identifier)
#   - parameters: JSON string (parameter dict)
# Returns: JSON {image_base64, measurements, metadata}
# Status: 200 on success, 400/413/422/500 on error

# GET /health
# Returns: JSON {"status": "ok"}
# Status: 200
```

Error response format (all error endpoints):

```json
{
    "error": "Human-readable error message",
    "code": "ERROR_CODE"
}
```

Error codes:

- `INVALID_IMAGE` — 400
- `IMAGE_TOO_LARGE` — 413
- `ALGORITHM_NOT_FOUND` — 400
- `INVALID_PARAMETERS` — 400
- `ALGORITHM_FAILED` — 422
- `INTERNAL_ERROR` — 500
