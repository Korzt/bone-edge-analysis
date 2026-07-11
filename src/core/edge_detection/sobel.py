"""Sobel gradient edge detection algorithm."""

import numpy as np

import cv2

from src.core.exceptions import InvalidImageError, InvalidParameterError
from src.core.preprocessing.image import to_grayscale
from src.core.types import AnalysisResult

_VALID_KERNEL_SIZES = {1, 3, 5, 7}
_VALID_DIRECTIONS = {"x", "y", "both"}


def sobel_edges(
    image: np.ndarray,
    kernel_size: int = 5,
    direction: str = "both",
) -> AnalysisResult:
    """Apply Sobel gradient edge detection.

    Args:
        image: Grayscale input (H x W, uint8, 0-255).
            If BGR is passed, it will be converted to grayscale.
        kernel_size: Sobel kernel size. Must be 1, 3, 5, or 7.
        direction: Gradient direction — "x", "y", or "both".

    Returns:
        AnalysisResult where:
            output_image: Gradient magnitude image (H x W, uint8, 0-255).
            measurements: {"mean_gradient": float}.
            metadata: {"algorithm": "sobel_edge", "direction": direction}.

    Raises:
        InvalidImageError: If image is not uint8 or has invalid dimensions.
        InvalidParameterError: If kernel_size not in [1, 3, 5, 7] or direction not recognised.
    """
    if image.dtype != np.uint8:
        raise InvalidImageError(f"Image dtype must be uint8, got {image.dtype}.")
    if image.ndim not in (2, 3):
        raise InvalidImageError(f"Image must be 2D or 3D, got {image.ndim}D.")
    if kernel_size not in _VALID_KERNEL_SIZES:
        raise InvalidParameterError(
            f"kernel_size must be one of {sorted(_VALID_KERNEL_SIZES)}, got {kernel_size}."
        )
    if direction not in _VALID_DIRECTIONS:
        raise InvalidParameterError(
            f"direction must be one of {sorted(_VALID_DIRECTIONS)}, got '{direction}'."
        )

    gray = to_grayscale(image)
    gray_float = gray.astype(np.float64)

    if direction == "x":
        grad = cv2.Sobel(gray_float, cv2.CV_64F, 1, 0, ksize=kernel_size)
    elif direction == "y":
        grad = cv2.Sobel(gray_float, cv2.CV_64F, 0, 1, ksize=kernel_size)
    else:
        grad_x = cv2.Sobel(gray_float, cv2.CV_64F, 1, 0, ksize=kernel_size)
        grad_y = cv2.Sobel(gray_float, cv2.CV_64F, 0, 1, ksize=kernel_size)
        grad = np.sqrt(grad_x**2 + grad_y**2)

    # Normalise to 0-255 uint8
    grad_abs = np.absolute(grad)
    if grad_abs.max() > 0:
        output = np.uint8(255 * grad_abs / grad_abs.max())
    else:
        output = np.zeros_like(gray)

    mean_gradient = float(output.mean())

    return AnalysisResult(
        output_image=output,
        measurements={"mean_gradient": mean_gradient},
        metadata={"algorithm": "sobel_edge", "direction": direction},
    )
