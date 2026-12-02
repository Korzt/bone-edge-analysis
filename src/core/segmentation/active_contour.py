"""Active contour (snake) segmentation."""

import cv2
import numpy as np
from skimage.filters import gaussian
from skimage.segmentation import active_contour

from src.core.exceptions import AlgorithmError, InvalidImageError, InvalidParameterError
from src.core.preprocessing.image import to_grayscale
from src.core.types import AnalysisResult

# Longest side the snake runs at; larger images are downscaled for it (issues.md #10).
_MAX_WORKING_SIDE = 512


def active_contour_segmentation(
    image: np.ndarray,
    alpha: float = 0.015,
    beta: float = 10.0,
    gamma: float = 0.001,
    initial_radius: int = 100,
) -> AnalysisResult:
    """Segment using active contour (snake) model.

    Initialises a circular contour at the image centre and evolves it toward edges.

    Args:
        image: Input image (H x W or H x W x 3, uint8).
        alpha: Snake length shape parameter (continuity).
        beta: Snake smoothness parameter (curvature).
        gamma: Time step for evolution.
        initial_radius: Radius of initial circular contour in pixels (10-500).

    Returns:
        AnalysisResult where:
            output_image: BGR image with initial (red) and final (blue) contours drawn.
            measurements: {"contour_points": float, "perimeter_px": float}.
            metadata: {"algorithm": "active_contour"}.

    Raises:
        InvalidImageError: If image is not uint8 or has invalid dimensions.
        InvalidParameterError: If alpha/beta/gamma are negative or initial_radius < 10.
        AlgorithmError: If snake fails to converge.
    """
    if image.dtype != np.uint8:
        raise InvalidImageError(f"Image dtype must be uint8, got {image.dtype}.")
    if image.ndim not in (2, 3):
        raise InvalidImageError(f"Image must be 2D or 3D, got {image.ndim}D.")
    if alpha < 0:
        raise InvalidParameterError(f"alpha must be non-negative, got {alpha}.")
    if beta < 0:
        raise InvalidParameterError(f"beta must be non-negative, got {beta}.")
    if gamma < 0:
        raise InvalidParameterError(f"gamma must be non-negative, got {gamma}.")
    if initial_radius < 10:
        raise InvalidParameterError(
            f"initial_radius must be >= 10, got {initial_radius}."
        )

    gray = to_grayscale(image)
    h, w = gray.shape[:2]

    # Clamp initial radius to fit within image
    max_possible_radius = min(h, w) // 2 - 5
    radius = min(initial_radius, max(max_possible_radius, 10))

    # Create initial circular contour at image centre
    centre_y, centre_x = h // 2, w // 2
    s = np.linspace(0, 2 * np.pi, 400)
    init_r = centre_y + radius * np.sin(s)
    init_c = centre_x + radius * np.cos(s)
    init = np.array([init_r, init_c]).T

    # The snake's cost grows steeply with image size (~6x per doubling of the side), so
    # it runs on a copy capped at _MAX_WORKING_SIDE and the result is scaled back.
    scale = min(1.0, _MAX_WORKING_SIDE / max(h, w))
    working = gray
    if scale < 1.0:
        working = cv2.resize(
            gray, (round(w * scale), round(h * scale)), interpolation=cv2.INTER_AREA
        )

    # Normalise image to float for skimage
    img_float = working.astype(np.float64) / 255.0
    img_smooth = gaussian(img_float, sigma=3)

    try:
        snake = active_contour(
            img_smooth,
            init * scale,
            alpha=alpha,
            beta=beta,
            gamma=gamma,
        )
    except ValueError as e:
        raise AlgorithmError(f"Active contour failed to converge: {e}") from e
    snake = snake / scale

    # Draw on colour copy
    if image.ndim == 2:
        output = cv2.cvtColor(image, cv2.COLOR_GRAY2BGR)
    else:
        output = image.copy()

    # Draw initial contour (red)
    init_points = np.array(
        [[int(init_c[i]), int(init_r[i])] for i in range(len(init_r))],
        dtype=np.int32,
    )
    cv2.polylines(output, [init_points], isClosed=True, color=(0, 0, 255), thickness=2)

    # Draw final contour (blue)
    snake_points = np.array(
        [[int(snake[i, 1]), int(snake[i, 0])] for i in range(len(snake))],
        dtype=np.int32,
    )
    cv2.polylines(output, [snake_points], isClosed=True, color=(255, 0, 0), thickness=2)

    # Calculate perimeter
    diffs = np.diff(snake, axis=0)
    perimeter = float(np.sum(np.sqrt(diffs[:, 0] ** 2 + diffs[:, 1] ** 2)))

    return AnalysisResult(
        output_image=output,
        measurements={
            "contour_points": float(len(snake)),
            "perimeter_px": perimeter,
        },
        metadata={"algorithm": "active_contour"},
    )
