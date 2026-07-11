"""Contour detection via Otsu's adaptive thresholding."""

import numpy as np

import cv2

from src.core.exceptions import InvalidImageError
from src.core.preprocessing.image import to_grayscale
from src.core.types import AnalysisResult


def otsu_contours(
    image: np.ndarray,
    draw_colour: tuple[int, int, int] = (0, 255, 0),
) -> AnalysisResult:
    """Find and draw contours using Otsu's adaptive thresholding.

    Automatically determines the optimal binary threshold using Otsu's method,
    then finds and draws all contours.

    Args:
        image: Input image (H x W or H x W x 3, uint8).
            Colour images are converted to grayscale for thresholding.
            Contours are drawn on the colour version.
        draw_colour: BGR colour for drawn contours.

    Returns:
        AnalysisResult where:
            output_image: BGR image with contours drawn (H x W x 3, uint8).
            measurements: {"contour_count": float, "otsu_threshold": float}.
            metadata: {"algorithm": "otsu_contours"}.

    Raises:
        InvalidImageError: If image is not uint8 or has invalid dimensions.
    """
    if image.dtype != np.uint8:
        raise InvalidImageError(f"Image dtype must be uint8, got {image.dtype}.")
    if image.ndim not in (2, 3):
        raise InvalidImageError(f"Image must be 2D or 3D, got {image.ndim}D.")

    gray = to_grayscale(image)
    otsu_thresh, thresh = cv2.threshold(
        gray, 0, 255, cv2.THRESH_BINARY + cv2.THRESH_OTSU
    )
    contours, _ = cv2.findContours(thresh, cv2.RETR_TREE, cv2.CHAIN_APPROX_NONE)

    # Draw on colour copy
    if image.ndim == 2:
        output = cv2.cvtColor(image, cv2.COLOR_GRAY2BGR)
    else:
        output = image.copy()

    cv2.drawContours(output, contours, -1, draw_colour, 2)

    return AnalysisResult(
        output_image=output,
        measurements={
            "contour_count": float(len(contours)),
            "otsu_threshold": float(otsu_thresh),
        },
        metadata={"algorithm": "otsu_contours"},
    )
