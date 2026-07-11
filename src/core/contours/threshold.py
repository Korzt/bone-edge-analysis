"""Contour detection via binary thresholding."""

import numpy as np

import cv2

from src.core.exceptions import InvalidImageError, InvalidParameterError
from src.core.preprocessing.image import to_grayscale
from src.core.types import AnalysisResult


def threshold_contours(
    image: np.ndarray,
    threshold_value: int = 127,
    draw_colour: tuple[int, int, int] = (0, 255, 0),
) -> AnalysisResult:
    """Find and draw contours using binary thresholding.

    Args:
        image: Input image (H x W or H x W x 3, uint8).
        threshold_value: Binary threshold value (0-255).
        draw_colour: BGR colour for drawn contours.

    Returns:
        AnalysisResult where:
            output_image: BGR image with contours drawn (H x W x 3, uint8).
            measurements: {"contour_count": float}.
            metadata: {"algorithm": "threshold_contours"}.

    Raises:
        InvalidImageError: If image is not uint8 or has invalid dimensions.
        InvalidParameterError: If threshold_value not in range 0-255.
    """
    if image.dtype != np.uint8:
        raise InvalidImageError(f"Image dtype must be uint8, got {image.dtype}.")
    if image.ndim not in (2, 3):
        raise InvalidImageError(f"Image must be 2D or 3D, got {image.ndim}D.")
    if not 0 <= threshold_value <= 255:
        raise InvalidParameterError(
            f"threshold_value must be 0-255, got {threshold_value}."
        )

    gray = to_grayscale(image)
    _, thresh = cv2.threshold(gray, threshold_value, 255, cv2.THRESH_BINARY)
    contours, _ = cv2.findContours(thresh, cv2.RETR_TREE, cv2.CHAIN_APPROX_NONE)

    # Draw on colour copy
    if image.ndim == 2:
        output = cv2.cvtColor(image, cv2.COLOR_GRAY2BGR)
    else:
        output = image.copy()

    cv2.drawContours(output, contours, -1, draw_colour, 2)

    return AnalysisResult(
        output_image=output,
        measurements={"contour_count": float(len(contours))},
        metadata={"algorithm": "threshold_contours"},
    )
