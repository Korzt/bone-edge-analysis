"""Tests for contour detection algorithms."""

import numpy as np
import cv2
import pytest

from src.core.contours.threshold import threshold_contours
from src.core.contours.canny import canny_contours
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
