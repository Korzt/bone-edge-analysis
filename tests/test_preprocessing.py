"""Tests for preprocessing module."""

import numpy as np
import cv2
import pytest

from src.core.preprocessing.image import (
    decode_image,
    to_grayscale,
    resize_if_needed,
    gaussian_blur,
    encode_image_to_png_bytes,
    encode_image_to_base64,
)
from src.core.exceptions import InvalidImageError


class TestDecodeImage:
    def test_decodes_png(self, png_bytes):
        img = decode_image(png_bytes)
        assert img.ndim == 3
        assert img.dtype == np.uint8
        assert img.shape[2] == 3

    def test_decodes_jpeg(self, jpeg_bytes):
        img = decode_image(jpeg_bytes)
        assert img.ndim == 3
        assert img.dtype == np.uint8

    def test_empty_bytes_raises(self):
        with pytest.raises(InvalidImageError, match="Empty"):
            decode_image(b"")

    def test_invalid_bytes_raises(self):
        with pytest.raises(InvalidImageError, match="Could not decode"):
            decode_image(b"not an image at all")


class TestToGrayscale:
    def test_bgr_to_gray(self, bgr_image):
        gray = to_grayscale(bgr_image)
        assert gray.ndim == 2
        assert gray.dtype == np.uint8

    def test_already_gray(self, grayscale_image):
        result = to_grayscale(grayscale_image)
        assert np.array_equal(result, grayscale_image)

    def test_wrong_dtype_raises(self):
        img = np.zeros((10, 10), dtype=np.float32)
        with pytest.raises(InvalidImageError, match="uint8"):
            to_grayscale(img)

    def test_4d_raises(self):
        img = np.zeros((10, 10, 3, 2), dtype=np.uint8)
        with pytest.raises(InvalidImageError, match="2D or 3D"):
            to_grayscale(img)


class TestResizeIfNeeded:
    def test_no_resize_needed(self):
        img = np.zeros((100, 100), dtype=np.uint8)
        result = resize_if_needed(img, max_dimension=200)
        assert result.shape == (100, 100)

    def test_resizes_large_image(self):
        img = np.zeros((1000, 2000), dtype=np.uint8)
        result = resize_if_needed(img, max_dimension=500)
        assert result.shape[1] == 500
        assert result.shape[0] == 250

    def test_preserves_aspect_ratio(self):
        img = np.zeros((400, 800, 3), dtype=np.uint8)
        result = resize_if_needed(img, max_dimension=200)
        assert result.shape == (100, 200, 3)

    def test_invalid_max_dimension_raises(self):
        img = np.zeros((10, 10), dtype=np.uint8)
        with pytest.raises(ValueError, match="max_dimension"):
            resize_if_needed(img, max_dimension=0)


class TestGaussianBlur:
    def test_blurs_image(self, grayscale_image):
        blurred = gaussian_blur(grayscale_image, kernel_size=5)
        assert blurred.shape == grayscale_image.shape
        assert blurred.dtype == grayscale_image.dtype

    def test_reduces_variance(self):
        img = np.random.randint(0, 255, (100, 100), dtype=np.uint8)
        blurred = gaussian_blur(img, kernel_size=9)
        assert blurred.std() <= img.std()

    def test_even_kernel_raises(self):
        img = np.zeros((10, 10), dtype=np.uint8)
        with pytest.raises(ValueError, match="odd"):
            gaussian_blur(img, kernel_size=4)

    def test_zero_kernel_raises(self):
        img = np.zeros((10, 10), dtype=np.uint8)
        with pytest.raises(ValueError, match="odd"):
            gaussian_blur(img, kernel_size=0)


class TestEncodeImage:
    def test_encode_to_png_bytes(self, grayscale_image):
        png_bytes = encode_image_to_png_bytes(grayscale_image)
        assert isinstance(png_bytes, bytes)
        assert len(png_bytes) > 0
        # Verify it starts with PNG magic bytes
        assert png_bytes[:4] == b"\x89PNG"

    def test_encode_to_base64(self, grayscale_image):
        b64 = encode_image_to_base64(grayscale_image)
        assert isinstance(b64, str)
        assert len(b64) > 0

    def test_roundtrip(self, grayscale_image):
        png_bytes = encode_image_to_png_bytes(grayscale_image)
        decoded = cv2.imdecode(
            np.frombuffer(png_bytes, dtype=np.uint8), cv2.IMREAD_GRAYSCALE
        )
        assert np.array_equal(decoded, grayscale_image)
