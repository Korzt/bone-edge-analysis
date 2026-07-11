"""Contour detection via Canny edge maps."""

import numpy as np

import cv2

from src.core.exceptions import InvalidImageError, InvalidParameterError
from src.core.preprocessing.image import to_grayscale
from src.core.types import AnalysisResult


def canny_contours(
    image: np.ndarray,
    threshold1: float = 35.0,
    threshold2: float = 75.0,
    draw_colour: tuple[int, int, int] = (0, 255, 0),
) -> AnalysisResult:
    """Find and draw external contours using Canny edge detection.

    Args:
        image: Input image (H x W or H x W x 3, uint8).
        threshold1: Canny lower threshold (0-500).
        threshold2: Canny upper threshold (0-500).
        draw_colour: BGR colour for drawn contours.

    Returns:
        AnalysisResult where:
            output_image: BGR image with contours drawn (H x W x 3, uint8).
            measurements: {"contour_count": float}.
            metadata: {"algorithm": "canny_contours"}.

    Raises:
        InvalidImageError: If image is not uint8 or has invalid dimensions.
        InvalidParameterError: If thresholds are negative.
    """
    if image.dtype != np.uint8:
        raise InvalidImageError(f"Image dtype must be uint8, got {image.dtype}.")
    if image.ndim not in (2, 3):
        raise InvalidImageError(f"Image must be 2D or 3D, got {image.ndim}D.")
    if threshold1 < 0 or threshold2 < 0:
        raise InvalidParameterError("Thresholds must be non-negative.")

    gray = to_grayscale(image)
    edges = cv2.Canny(gray, threshold1, threshold2)
    contours, _ = cv2.findContours(edges, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE)

    # Draw on colour copy
    if image.ndim == 2:
        output = cv2.cvtColor(image, cv2.COLOR_GRAY2BGR)
    else:
        output = image.copy()

    cv2.drawContours(output, contours, -1, draw_colour, 2)

    return AnalysisResult(
        output_image=output,
        measurements={"contour_count": float(len(contours))},
        metadata={"algorithm": "canny_contours"},
    )
