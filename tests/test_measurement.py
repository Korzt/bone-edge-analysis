"""Tests for distance measurement module."""

import numpy as np
import pytest

from src.core.exceptions import InvalidImageError, InvalidParameterError
from src.core.measurement.distance import (
    measure_distance,
    point_to_line_distance,
    point_to_point_distance,
)


class TestPointToPointDistance:
    def test_same_point(self):
        assert point_to_point_distance((5, 5), (5, 5)) == 0.0

    def test_horizontal_distance(self):
        assert point_to_point_distance((0, 0), (3, 0)) == 3.0

    def test_vertical_distance(self):
        assert point_to_point_distance((0, 0), (0, 4)) == 4.0

    def test_diagonal_distance(self):
        dist = point_to_point_distance((0, 0), (3, 4))
        assert abs(dist - 5.0) < 1e-10

    def test_negative_coordinates(self):
        dist = point_to_point_distance((-1, -1), (2, 3))
        assert abs(dist - 5.0) < 1e-10


class TestPointToLineDistance:
    def test_point_on_line(self):
        dist = point_to_line_distance((1, 1), (0, 0), (2, 2))
        assert abs(dist) < 1e-10

    def test_perpendicular_distance(self):
        # Point (0, 1) to horizontal line y=0 from (0,0) to (10,0)
        dist = point_to_line_distance((5, 1), (0, 0), (10, 0))
        assert abs(dist - 1.0) < 1e-10

    def test_zero_length_line(self):
        dist = point_to_line_distance((3, 4), (0, 0), (0, 0))
        assert abs(dist - 5.0) < 1e-10

    def test_always_positive(self):
        dist = point_to_line_distance((0, -5), (0, 0), (10, 0))
        assert dist >= 0


class TestMeasureDistance:
    def test_point_to_point_mode(self, grayscale_image):
        result = measure_distance(grayscale_image, (10, 10), (20, 10))
        assert abs(result.measurements["distance_px"] - 10.0) < 1e-5

    def test_output_is_bgr(self, grayscale_image):
        result = measure_distance(grayscale_image, (10, 10), (20, 20))
        assert result.output_image.ndim == 3
        assert result.output_image.shape[2] == 3

    def test_metadata_mode(self, grayscale_image):
        result = measure_distance(
            grayscale_image, (10, 10), (20, 20), mode="point_to_point"
        )
        assert result.metadata["mode"] == "point_to_point"

    def test_point_to_line_mode(self, grayscale_image):
        result = measure_distance(
            grayscale_image,
            (50, 0),  # point above line
            (0, 50),  # line start
            mode="point_to_line",
            line_end=(99, 50),
        )
        assert result.measurements["distance_px"] > 0

    def test_point_to_line_no_line_end_raises(self, grayscale_image):
        with pytest.raises(InvalidParameterError):
            measure_distance(grayscale_image, (10, 10), (20, 20), mode="point_to_line")

    def test_invalid_mode_raises(self, grayscale_image):
        with pytest.raises(InvalidParameterError):
            measure_distance(grayscale_image, (10, 10), (20, 20), mode="invalid")

    def test_point_outside_bounds_raises(self, grayscale_image):
        with pytest.raises(InvalidParameterError):
            measure_distance(grayscale_image, (200, 200), (10, 10))

    def test_wrong_dtype_raises(self):
        img = np.zeros((10, 10), dtype=np.float32)
        with pytest.raises(InvalidImageError):
            measure_distance(img, (1, 1), (5, 5))
