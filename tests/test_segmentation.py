"""Tests for active contour (snake) segmentation."""

import numpy as np
import pytest

from src.core.exceptions import InvalidImageError, InvalidParameterError
from src.core.segmentation.active_contour import active_contour_segmentation


class TestActiveContour:
    def test_output_is_bgr_same_size(self, circle_image):
        result = active_contour_segmentation(circle_image, initial_radius=60)
        assert result.output_image.shape == (200, 200, 3)
        assert result.output_image.dtype == np.uint8

    def test_accepts_bgr(self, bgr_image):
        result = active_contour_segmentation(bgr_image, initial_radius=30)
        assert result.output_image.shape == bgr_image.shape

    def test_measurements(self, circle_image):
        result = active_contour_segmentation(circle_image, initial_radius=60)
        assert result.measurements["contour_points"] == 400.0
        assert np.isfinite(result.measurements["perimeter_px"])
        assert result.measurements["perimeter_px"] > 0

    def test_metadata(self, circle_image):
        result = active_contour_segmentation(circle_image, initial_radius=60)
        assert result.metadata["algorithm"] == "active_contour"

    def test_draws_final_contour(self, uniform_image):
        # On a uniform grey image, a pure blue pixel can only come from the final contour.
        result = active_contour_segmentation(uniform_image, initial_radius=10)
        out = result.output_image
        assert np.any((out[:, :, 0] == 255) & (out[:, :, 1] == 0) & (out[:, :, 2] == 0))

    def test_radius_larger_than_image_is_clamped(self, grayscale_image):
        # 100x100 image: radius is clamped to 45, so the initial contour stays inside.
        result = active_contour_segmentation(grayscale_image, initial_radius=500)
        assert result.output_image.shape == (100, 100, 3)

    def test_does_not_modify_input(self, bgr_image):
        original = bgr_image.copy()
        active_contour_segmentation(bgr_image, initial_radius=30)
        assert np.array_equal(bgr_image, original)

    @pytest.mark.parametrize("param", ["alpha", "beta", "gamma"])
    def test_negative_weight_raises(self, circle_image, param):
        with pytest.raises(InvalidParameterError):
            active_contour_segmentation(circle_image, **{param: -0.1})

    def test_small_radius_raises(self, circle_image):
        with pytest.raises(InvalidParameterError):
            active_contour_segmentation(circle_image, initial_radius=9)

    def test_wrong_dtype_raises(self):
        img = np.zeros((50, 50), dtype=np.float32)
        with pytest.raises(InvalidImageError):
            active_contour_segmentation(img)

    def test_4d_raises(self):
        img = np.zeros((10, 10, 3, 2), dtype=np.uint8)
        with pytest.raises(InvalidImageError):
            active_contour_segmentation(img)
