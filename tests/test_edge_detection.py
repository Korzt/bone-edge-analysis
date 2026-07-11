"""Tests for edge detection algorithms."""

import numpy as np
import cv2
import pytest

from src.core.edge_detection.canny import canny_edges
from src.core.edge_detection.sobel import sobel_edges
from src.core.edge_detection.laplacian import laplacian_edges
from src.core.edge_detection.kirsch import kirsch_edges
from src.core.exceptions import InvalidImageError, InvalidParameterError


class TestCannyEdges:
    def test_returns_binary_edge_map(self, grayscale_image):
        result = canny_edges(grayscale_image)
        unique = set(np.unique(result.output_image))
        assert unique.issubset({0, 255})

    def test_correct_shape(self, grayscale_image):
        result = canny_edges(grayscale_image)
        assert result.output_image.shape == grayscale_image.shape

    def test_accepts_bgr(self, bgr_image):
        result = canny_edges(bgr_image)
        assert result.output_image.ndim == 2

    def test_detects_edges_on_square(self, grayscale_image):
        result = canny_edges(grayscale_image, threshold1=50, threshold2=150)
        assert result.measurements["edge_pixel_count"] > 0

    def test_uniform_image_no_edges(self, uniform_image):
        result = canny_edges(uniform_image)
        assert result.measurements["edge_pixel_count"] == 0

    def test_metadata_contains_algorithm(self, grayscale_image):
        result = canny_edges(grayscale_image)
        assert result.metadata["algorithm"] == "canny_edge"

    def test_wrong_dtype_raises(self):
        img = np.zeros((10, 10), dtype=np.float32)
        with pytest.raises(InvalidImageError):
            canny_edges(img)

    def test_negative_threshold_raises(self, grayscale_image):
        with pytest.raises(InvalidParameterError):
            canny_edges(grayscale_image, threshold1=-1)

    def test_threshold2_less_than_threshold1_raises(self, grayscale_image):
        with pytest.raises(InvalidParameterError):
            canny_edges(grayscale_image, threshold1=200, threshold2=100)


class TestSobelEdges:
    def test_returns_correct_shape(self, grayscale_image):
        result = sobel_edges(grayscale_image)
        assert result.output_image.shape == grayscale_image.shape
        assert result.output_image.dtype == np.uint8

    def test_detects_vertical_edge_with_x(self, vertical_edge_image):
        result = sobel_edges(vertical_edge_image, direction="x")
        assert result.measurements["mean_gradient"] > 0

    def test_detects_horizontal_edge_with_y(self, horizontal_edge_image):
        result = sobel_edges(horizontal_edge_image, direction="y")
        assert result.measurements["mean_gradient"] > 0

    def test_uniform_image_no_gradient(self, uniform_image):
        result = sobel_edges(uniform_image)
        assert result.measurements["mean_gradient"] == 0

    def test_metadata_includes_direction(self, grayscale_image):
        result = sobel_edges(grayscale_image, direction="x")
        assert result.metadata["direction"] == "x"

    def test_invalid_kernel_size_raises(self, grayscale_image):
        with pytest.raises(InvalidParameterError):
            sobel_edges(grayscale_image, kernel_size=4)

    def test_invalid_direction_raises(self, grayscale_image):
        with pytest.raises(InvalidParameterError):
            sobel_edges(grayscale_image, direction="z")


class TestLaplacianEdges:
    def test_returns_correct_shape(self, grayscale_image):
        result = laplacian_edges(grayscale_image)
        assert result.output_image.shape == grayscale_image.shape
        assert result.output_image.dtype == np.uint8

    def test_detects_edges(self, grayscale_image):
        result = laplacian_edges(grayscale_image)
        assert result.measurements["edge_pixel_count"] > 0

    def test_uniform_image(self, uniform_image):
        result = laplacian_edges(uniform_image)
        # Uniform image should have minimal edge response
        assert result.output_image.max() == 0

    def test_invalid_kernel_size_raises(self, grayscale_image):
        with pytest.raises(InvalidParameterError):
            laplacian_edges(grayscale_image, kernel_size=4)


class TestKirschEdges:
    def test_returns_correct_shape(self, grayscale_image):
        result = kirsch_edges(grayscale_image)
        assert result.output_image.shape == grayscale_image.shape
        assert result.output_image.dtype == np.uint8

    def test_detects_edges(self, grayscale_image):
        result = kirsch_edges(grayscale_image)
        assert result.output_image.max() > 0
        assert result.measurements["edge_pixel_count"] > 0

    def test_uniform_image_minimal_response(self, uniform_image):
        result = kirsch_edges(uniform_image)
        assert result.output_image.mean() < 10

    def test_accepts_bgr(self, bgr_image):
        result = kirsch_edges(bgr_image)
        assert result.output_image.ndim == 2

    def test_wrong_dtype_raises(self):
        img = np.zeros((10, 10), dtype=np.float64)
        with pytest.raises(InvalidImageError):
            kirsch_edges(img)
