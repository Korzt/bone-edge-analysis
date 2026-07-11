"""Tests for circle detection."""

import numpy as np
import cv2
import pytest

from src.core.shapes.circles import detect_circles
from src.core.exceptions import InvalidImageError, InvalidParameterError


class TestDetectCircles:
    def test_detects_circle(self, circle_image):
        result = detect_circles(circle_image, param2=20, min_radius=30, max_radius=50)
        assert result.measurements["circle_count"] >= 1

    def test_detected_circle_near_center(self, circle_image):
        result = detect_circles(circle_image, param2=20, min_radius=30, max_radius=50)
        if result.measurements["circle_count"] > 0:
            x = result.measurements["circle_0_x"]
            y = result.measurements["circle_0_y"]
            assert abs(x - 100) < 10
            assert abs(y - 100) < 10

    def test_output_is_bgr(self, circle_image):
        result = detect_circles(circle_image)
        assert result.output_image.ndim == 3
        assert result.output_image.shape[2] == 3

    def test_no_circles_on_blank(self):
        img = np.zeros((100, 100), dtype=np.uint8)
        result = detect_circles(img)
        assert result.measurements["circle_count"] == 0

    def test_metadata(self, circle_image):
        result = detect_circles(circle_image)
        assert result.metadata["algorithm"] == "hough_circles"

    def test_min_radius_gte_max_raises(self, circle_image):
        with pytest.raises(InvalidParameterError):
            detect_circles(circle_image, min_radius=50, max_radius=50)

    def test_negative_param_raises(self, circle_image):
        with pytest.raises(InvalidParameterError):
            detect_circles(circle_image, param1=-1)

    def test_wrong_dtype_raises(self):
        img = np.zeros((10, 10), dtype=np.float32)
        with pytest.raises(InvalidImageError):
            detect_circles(img)
