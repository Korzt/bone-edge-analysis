"""Geometric distance calculations between points and lines."""

import numpy as np

import cv2

from src.core.exceptions import InvalidImageError, InvalidParameterError
from src.core.types import AnalysisResult


def point_to_point_distance(
    pt1: tuple[float, float], pt2: tuple[float, float]
) -> float:
    """Calculate Euclidean distance between two 2D points.

    Args:
        pt1: First point (x, y).
        pt2: Second point (x, y).

    Returns:
        Euclidean distance as float. Always >= 0.
    """
    return float(np.linalg.norm(np.array(pt1) - np.array(pt2)))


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
    p = np.array(point, dtype=np.float64)
    a = np.array(line_start, dtype=np.float64)
    b = np.array(line_end, dtype=np.float64)

    line_vec = b - a
    line_len = np.linalg.norm(line_vec)

    if line_len == 0:
        return float(np.linalg.norm(p - a))

    return float(np.abs(np.cross(line_vec, a - p)) / line_len)


def measure_distance(
    image: np.ndarray,
    point1: tuple[int, int],
    point2: tuple[int, int],
    mode: str = "point_to_point",
    line_end: tuple[int, int] | None = None,
) -> AnalysisResult:
    """Measure distance and annotate on image.

    Args:
        image: Input image (H x W or H x W x 3, uint8).
        point1: First point (x, y) in pixel coordinates.
        point2: Second point (x, y) in pixel coordinates.
        mode: "point_to_point" or "point_to_line".
        line_end: Required for "point_to_line" mode.

    Returns:
        AnalysisResult where:
            output_image: BGR image with annotations (H x W x 3, uint8).
            measurements: {"distance_px": float}.
            metadata: {"algorithm": "distance_measurement", "mode": mode}.

    Raises:
        InvalidImageError: If image is not uint8 or has invalid dimensions.
        InvalidParameterError: If mode is "point_to_line" and line_end is None.
        InvalidParameterError: If points are outside image bounds.
        InvalidParameterError: If mode is not recognised.
    """
    if image.dtype != np.uint8:
        raise InvalidImageError(f"Image dtype must be uint8, got {image.dtype}.")
    if image.ndim not in (2, 3):
        raise InvalidImageError(f"Image must be 2D or 3D, got {image.ndim}D.")
    if mode not in ("point_to_point", "point_to_line"):
        raise InvalidParameterError(
            f"mode must be 'point_to_point' or 'point_to_line', got '{mode}'."
        )
    if mode == "point_to_line" and line_end is None:
        raise InvalidParameterError("line_end is required for 'point_to_line' mode.")

    h, w = image.shape[:2]

    def _validate_point(pt: tuple[int, int], name: str) -> None:
        if pt[0] < 0 or pt[0] >= w or pt[1] < 0 or pt[1] >= h:
            raise InvalidParameterError(
                f"{name} ({pt}) is outside image bounds ({w}x{h})."
            )

    _validate_point(point1, "point1")
    _validate_point(point2, "point2")
    if line_end is not None:
        _validate_point(line_end, "line_end")

    # Draw on colour copy
    if image.ndim == 2:
        output = cv2.cvtColor(image, cv2.COLOR_GRAY2BGR)
    else:
        output = image.copy()

    if mode == "point_to_point":
        dist = point_to_point_distance(
            (float(point1[0]), float(point1[1])),
            (float(point2[0]), float(point2[1])),
        )
        # Draw points and connecting line
        cv2.circle(output, point1, 5, (0, 0, 255), -1)
        cv2.circle(output, point2, 5, (0, 0, 255), -1)
        cv2.line(output, point1, point2, (0, 255, 0), 2)
        # Label
        mid = ((point1[0] + point2[0]) // 2, (point1[1] + point2[1]) // 2)
        cv2.putText(
            output,
            f"{dist:.1f}px",
            (mid[0] + 5, mid[1] - 5),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.6,
            (255, 255, 255),
            2,
        )
    else:
        assert line_end is not None
        dist = point_to_line_distance(
            (float(point1[0]), float(point1[1])),
            (float(point2[0]), float(point2[1])),
            (float(line_end[0]), float(line_end[1])),
        )
        # Draw point and line
        cv2.circle(output, point1, 5, (255, 0, 0), -1)
        cv2.line(output, point2, line_end, (0, 0, 255), 2)
        # Draw perpendicular indicator
        cv2.putText(
            output,
            f"{dist:.1f}px",
            (point1[0] + 5, point1[1] - 5),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.6,
            (255, 255, 255),
            2,
        )

    return AnalysisResult(
        output_image=output,
        measurements={"distance_px": dist},
        metadata={"algorithm": "distance_measurement", "mode": mode},
    )
