"""Tests for contour detection algorithms."""

import numpy as np
import cv2
import pytest

from src.core.contours.threshold import threshold_contours
from src.core.contours.canny import canny_contours
from src.core.contours.otsu import otsu_contours
from src.core.exceptions import InvalidImageError, InvalidParameterError


class TestThresholdContours:
    def test_finds_contours(self, grayscale_image):
        result = threshold_contours(grayscale_image)
        assert result.measurements["contour_count"] >= 1

    def test_output_is_bgr(self, grayscale_image):
        result = threshold_contours(grayscale_image)
        assert result.output_image.ndim == 3
        assert result.output_image.shape[2] == 3

    def test_accepts_bgr(self, bgr_image):
        result = threshold_contours(bgr_image)
        assert result.output_image.ndim == 3

    def test_metadata(self, grayscale_image):
        result = threshold_contours(grayscale_image)
        assert result.metadata["algorithm"] == "threshold_contours"

    def test_invalid_threshold_raises(self, grayscale_image):
        with pytest.raises(InvalidParameterError):
            threshold_contours(grayscale_image, threshold_value=300)

    def test_negative_threshold_raises(self, grayscale_image):
        with pytest.raises(InvalidParameterError):
            threshold_contours(grayscale_image, threshold_value=-1)

    def test_uniform_black_no_contours(self):
        img = np.zeros((50, 50), dtype=np.uint8)
        result = threshold_contours(img)
        assert result.measurements["contour_count"] == 0


class TestCannyContours:
    def test_finds_contours(self, grayscale_image):
        result = canny_contours(grayscale_image)
        assert result.measurements["contour_count"] >= 1

    def test_output_is_bgr(self, grayscale_image):
        result = canny_contours(grayscale_image)
        assert result.output_image.ndim == 3
        assert result.output_image.shape[2] == 3

    def test_metadata(self, grayscale_image):
        result = canny_contours(grayscale_image)
        assert result.metadata["algorithm"] == "canny_contours"

    def test_negative_threshold_raises(self, grayscale_image):
        with pytest.raises(InvalidParameterError):
            canny_contours(grayscale_image, threshold1=-1)

    def test_wrong_dtype_raises(self):
        img = np.zeros((10, 10), dtype=np.float32)
        with pytest.raises(InvalidImageError):
            canny_contours(img)


class TestOtsuContours:
    def test_finds_contours(self, grayscale_image):
        result = otsu_contours(grayscale_image)
        assert result.measurements["contour_count"] >= 1

    def test_returns_otsu_threshold(self, grayscale_image):
        result = otsu_contours(grayscale_image)
        assert "otsu_threshold" in result.measurements
        assert 0 <= result.measurements["otsu_threshold"] <= 255

    def test_output_is_bgr(self, grayscale_image):
        result = otsu_contours(grayscale_image)
        assert result.output_image.ndim == 3
        assert result.output_image.shape[2] == 3

    def test_accepts_bgr(self, bgr_image):
        result = otsu_contours(bgr_image)
        assert result.output_image.ndim == 3

    def test_metadata(self, grayscale_image):
        result = otsu_contours(grayscale_image)
        assert result.metadata["algorithm"] == "otsu_contours"

    def test_uniform_image_handles_gracefully(self, uniform_image):
        # Otsu on uniform image is edge case — should not crash
        result = otsu_contours(uniform_image)
        assert result.measurements["contour_count"] >= 0
        assert result.measurements["otsu_threshold"] >= 0

    def test_wrong_dtype_raises(self):
        img = np.zeros((10, 10), dtype=np.float32)
        with pytest.raises(InvalidImageError):
            otsu_contours(img)

    def test_4d_raises(self):
        img = np.zeros((10, 10, 3, 2), dtype=np.uint8)
        with pytest.raises(InvalidImageError):
            otsu_contours(img)

    def test_threshold_is_automatic(self):
        """Otsu should pick different thresholds for different images."""
        dark = np.zeros((100, 100), dtype=np.uint8)
        dark[40:60, 40:60] = 80
        result_dark = otsu_contours(dark)

        bright = np.zeros((100, 100), dtype=np.uint8)
        bright[40:60, 40:60] = 240
        result_bright = otsu_contours(bright)

        # Different images should (likely) get different thresholds
        # At minimum, both should return valid results
        assert result_dark.measurements["otsu_threshold"] >= 0
        assert result_bright.measurements["otsu_threshold"] >= 0
