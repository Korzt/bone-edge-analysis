"""Tests for the service processing layer."""

import cv2
import numpy as np
import pytest

from src.core.algorithms import register_all
from src.core.exceptions import (
    AlgorithmNotFoundError,
    InvalidImageError,
    InvalidParameterError,
)
from src.core.registry import clear
from src.service.processing import (
    get_available_algorithms,
    process_image,
    validate_parameters,
)


@pytest.fixture(autouse=True)
def setup_registry():
    """Ensure algorithms are registered."""
    clear()
    register_all()
    yield
    clear()


@pytest.fixture
def png_image_bytes():
    """PNG bytes of a simple test image."""
    img = np.zeros((100, 100), dtype=np.uint8)
    img[30:70, 30:70] = 255
    _, buf = cv2.imencode(".png", img)
    return buf.tobytes()


class TestProcessImage:
    def test_process_canny(self, png_image_bytes):
        result = process_image(
            png_image_bytes, "canny_edge", {"threshold1": 50, "threshold2": 150}
        )
        assert "image_base64" in result
        assert "measurements" in result
        assert "metadata" in result
        assert result["metadata"]["algorithm"] == "canny_edge"
        assert "duration_ms" in result["metadata"]

    def test_process_sobel(self, png_image_bytes):
        result = process_image(png_image_bytes, "sobel_edge", {"direction": "both"})
        assert result["metadata"]["algorithm"] == "sobel_edge"

    def test_invalid_image_raises(self):
        with pytest.raises(InvalidImageError):
            process_image(b"garbage data", "canny_edge", {})

    def test_unknown_algorithm_raises(self, png_image_bytes):
        with pytest.raises(AlgorithmNotFoundError):
            process_image(png_image_bytes, "fake_algo", {})


class TestGetAvailableAlgorithms:
    def test_returns_list(self):
        algorithms = get_available_algorithms()
        assert isinstance(algorithms, list)
        assert len(algorithms) >= 8  # We registered 9 algorithms

    def test_each_has_required_fields(self):
        algorithms = get_available_algorithms()
        for algo in algorithms:
            assert "identifier" in algo
            assert "display_name" in algo
            assert "category" in algo
            assert "parameters" in algo


class TestValidateParameters:
    def test_applies_defaults(self):
        params = validate_parameters("canny_edge", {})
        assert params["threshold1"] == 100.0
        assert params["threshold2"] == 200.0

    def test_coerces_string_to_int(self):
        params = validate_parameters("threshold_contours", {"threshold_value": "200"})
        assert params["threshold_value"] == 200
        assert isinstance(params["threshold_value"], int)

    def test_rejects_out_of_range(self):
        with pytest.raises(InvalidParameterError):
            validate_parameters("canny_edge", {"threshold1": 600})

    def test_rejects_unknown_parameter(self):
        with pytest.raises(InvalidParameterError):
            validate_parameters("canny_edge", {"nonexistent": 5})
