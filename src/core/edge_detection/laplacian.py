"""Laplacian edge detection algorithm."""

import numpy as np

import cv2

from src.core.exceptions import InvalidImageError, InvalidParameterError
from src.core.preprocessing.image import to_grayscale
from src.core.types import AnalysisResult

_VALID_KERNEL_SIZES = {1, 3, 5, 7}


def laplacian_edges(image: np.ndarray, kernel_size: int = 3) -> AnalysisResult:
    """Apply Laplacian edge detection.

    Args:
        image: Grayscale input (H x W, uint8, 0-255).
            If BGR is passed, it will be converted to grayscale.
        kernel_size: Laplacian kernel size. Must be 1, 3, 5, or 7.

    Returns:
        AnalysisResult where:
            output_image: Absolute Laplacian response (H x W, uint8, 0-255).
            measurements: {"edge_pixel_count": float}.
            metadata: {"algorithm": "laplacian_edge"}.

    Raises:
        InvalidImageError: If image is not uint8 or has invalid dimensions.
        InvalidParameterError: If kernel_size not in [1, 3, 5, 7].
    """
    if image.dtype != np.uint8:
        raise InvalidImageError(f"Image dtype must be uint8, got {image.dtype}.")
    if image.ndim not in (2, 3):
        raise InvalidImageError(f"Image must be 2D or 3D, got {image.ndim}D.")
    if kernel_size not in _VALID_KERNEL_SIZES:
        raise InvalidParameterError(
            f"kernel_size must be one of {sorted(_VALID_KERNEL_SIZES)}, got {kernel_size}."
        )

    gray = to_grayscale(image)
    lap = cv2.Laplacian(gray, cv2.CV_64F, ksize=kernel_size)
    output = np.uint8(np.absolute(lap))

    # Normalise to full range
    max_val = output.max()
    if max_val > 0:
        output = np.uint8(255 * output.astype(np.float64) / max_val)

    # Count edge pixels (above half-max intensity)
    edge_pixel_count = float(np.count_nonzero(output > 127))

    return AnalysisResult(
        output_image=output,
        measurements={"edge_pixel_count": edge_pixel_count},
        metadata={"algorithm": "laplacian_edge"},
    )
