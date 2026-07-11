"""Circle detection using Hough Circle Transform."""

import numpy as np

import cv2

from src.core.exceptions import InvalidImageError, InvalidParameterError
from src.core.preprocessing.image import to_grayscale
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

    Args:
        image: Input image (H x W or H x W x 3, uint8).
        param1: Canny upper threshold used internally by HoughCircles (10-300).
        param2: Accumulator threshold (10-100).
        min_radius: Minimum circle radius in pixels (>= 0).
        max_radius: Maximum circle radius in pixels (> min_radius).
        draw_colour: BGR colour for drawn circles.

    Returns:
        AnalysisResult where:
            output_image: BGR image with circles drawn (H x W x 3, uint8).
            measurements: {"circle_count": float, "circle_N_x": ..., "circle_N_y": ..., "circle_N_radius": ...}.
            metadata: {"algorithm": "hough_circles"}.

    Raises:
        InvalidImageError: If image is not uint8 or has invalid dimensions.
        InvalidParameterError: If min_radius >= max_radius or params are negative.
    """
    if image.dtype != np.uint8:
        raise InvalidImageError(f"Image dtype must be uint8, got {image.dtype}.")
    if image.ndim not in (2, 3):
        raise InvalidImageError(f"Image must be 2D or 3D, got {image.ndim}D.")
    if param1 < 0 or param2 < 0:
        raise InvalidParameterError("param1 and param2 must be non-negative.")
    if min_radius < 0:
        raise InvalidParameterError("min_radius must be >= 0.")
    if max_radius <= min_radius:
        raise InvalidParameterError("max_radius must be > min_radius.")

    gray = to_grayscale(image)
    blurred = cv2.blur(gray, (3, 3))

    circles = cv2.HoughCircles(
        blurred,
        cv2.HOUGH_GRADIENT,
        dp=1,
        minDist=20,
        param1=param1,
        param2=param2,
        minRadius=min_radius,
        maxRadius=max_radius,
    )

    # Draw on colour copy
    if image.ndim == 2:
        output = cv2.cvtColor(image, cv2.COLOR_GRAY2BGR)
    else:
        output = image.copy()

    measurements: dict[str, float] = {"circle_count": 0.0}

    if circles is not None:
        detected = np.uint16(np.around(circles[0]))
        count = min(len(detected), 10)  # Report up to 10 circles
        measurements["circle_count"] = float(count)

        for i, pt in enumerate(detected[:count]):
            x, y, r = int(pt[0]), int(pt[1]), int(pt[2])
            cv2.circle(output, (x, y), r, draw_colour, 2)
            cv2.circle(output, (x, y), 2, (0, 0, 255), 3)
            measurements[f"circle_{i}_x"] = float(x)
            measurements[f"circle_{i}_y"] = float(y)
            measurements[f"circle_{i}_radius"] = float(r)

    return AnalysisResult(
        output_image=output,
        measurements=measurements,
        metadata={"algorithm": "hough_circles"},
    )
