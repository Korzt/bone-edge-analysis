"""Canny edge detection algorithm."""

import numpy as np

import cv2

from src.core.exceptions import InvalidImageError, InvalidParameterError
from src.core.preprocessing.image import to_grayscale
from src.core.types import AnalysisResult


def canny_edges(
    image: np.ndarray,
    threshold1: float = 100.0,
    threshold2: float = 200.0,
) -> AnalysisResult:
    """Apply Canny edge detection to a grayscale image.

    Args:
        image: Grayscale input (H x W, uint8, 0-255).
            If BGR (H x W x 3) is passed, it will be converted to grayscale.
        threshold1: Lower threshold for hysteresis (0-500).
        threshold2: Upper threshold for hysteresis (0-500). Should be > threshold1.

    Returns:
        AnalysisResult where:
            output_image: Binary edge map (H x W, uint8, values 0 or 255).
            measurements: {"edge_pixel_count": float}.
            metadata: {"algorithm": "canny_edge"}.

    Raises:
        InvalidImageError: If image is not uint8 or has invalid dimensions.
        InvalidParameterError: If thresholds are negative or threshold2 < threshold1.
    """
    if image.dtype != np.uint8:
        raise InvalidImageError(f"Image dtype must be uint8, got {image.dtype}.")
    if image.ndim not in (2, 3):
        raise InvalidImageError(f"Image must be 2D or 3D, got {image.ndim}D.")
    if threshold1 < 0 or threshold2 < 0:
        raise InvalidParameterError("Thresholds must be non-negative.")
    if threshold2 < threshold1:
        raise InvalidParameterError("threshold2 must be >= threshold1.")

    gray = to_grayscale(image)
    edges = cv2.Canny(gray, threshold1, threshold2)

    edge_pixel_count = float(np.count_nonzero(edges))

    return AnalysisResult(
        output_image=edges,
        measurements={"edge_pixel_count": edge_pixel_count},
        metadata={"algorithm": "canny_edge"},
    )
