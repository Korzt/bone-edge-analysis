"""Kirsch compass edge detection using 8 directional kernels."""

import numpy as np

import cv2

from src.core.exceptions import InvalidImageError
from src.core.preprocessing.image import to_grayscale
from src.core.types import AnalysisResult

_KIRSCH_KERNELS = [
    np.array([[5, 5, 5], [-3, 0, -3], [-3, -3, -3]], dtype=np.float32),
    np.array([[5, 5, -3], [5, 0, -3], [-3, -3, -3]], dtype=np.float32),
    np.array([[5, -3, -3], [5, 0, -3], [5, -3, -3]], dtype=np.float32),
    np.array([[-3, -3, -3], [5, 0, -3], [5, 5, -3]], dtype=np.float32),
    np.array([[-3, -3, -3], [-3, 0, -3], [5, 5, 5]], dtype=np.float32),
    np.array([[-3, -3, -3], [-3, 0, 5], [-3, 5, 5]], dtype=np.float32),
    np.array([[-3, -3, 5], [-3, 0, 5], [-3, -3, 5]], dtype=np.float32),
    np.array([[-3, 5, 5], [-3, 0, 5], [-3, -3, -3]], dtype=np.float32),
]


def kirsch_edges(image: np.ndarray) -> AnalysisResult:
    """Apply Kirsch compass edge detection using 8 directional kernels.

    Convolves image with 8 Kirsch kernels and takes the maximum response at each pixel.

    Args:
        image: Grayscale input (H x W, uint8, 0-255).
            If BGR is passed, it will be converted to grayscale.

    Returns:
        AnalysisResult where:
            output_image: Maximum Kirsch response (H x W, uint8, 0-255).
            measurements: {"edge_pixel_count": float}.
            metadata: {"algorithm": "kirsch_edge"}.

    Raises:
        InvalidImageError: If image is not uint8 or has invalid dimensions.
    """
    if image.dtype != np.uint8:
        raise InvalidImageError(f"Image dtype must be uint8, got {image.dtype}.")
    if image.ndim not in (2, 3):
        raise InvalidImageError(f"Image must be 2D or 3D, got {image.ndim}D.")

    gray = to_grayscale(image)

    responses = [
        cv2.normalize(
            cv2.filter2D(gray, cv2.CV_32F, k),
            None,
            0,
            255,
            cv2.NORM_MINMAX,
            cv2.CV_8UC1,
        )
        for k in _KIRSCH_KERNELS
    ]

    output = responses[0]
    for r in responses[1:]:
        output = cv2.max(output, r)

    edge_pixel_count = float(np.count_nonzero(output > 128))

    return AnalysisResult(
        output_image=output,
        measurements={"edge_pixel_count": edge_pixel_count},
        metadata={"algorithm": "kirsch_edge"},
    )
