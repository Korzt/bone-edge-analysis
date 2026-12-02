"""Shared test fixtures for bone edge analysis tests."""

import cv2
import numpy as np
import pytest


def pytest_addoption(parser):
    parser.addoption(
        "--update-golden",
        action="store_true",
        default=False,
        help="Rewrite tests/golden/*.png from the current algorithms instead of comparing.",
    )


@pytest.fixture
def update_golden(request):
    """True when the run should regenerate golden images (--update-golden)."""
    return request.config.getoption("--update-golden")


@pytest.fixture
def grayscale_image():
    """100x100 grayscale image with a white square on black background."""
    img = np.zeros((100, 100), dtype=np.uint8)
    img[30:70, 30:70] = 255
    return img


@pytest.fixture
def bgr_image():
    """100x100 BGR colour image with a white square on black background."""
    img = np.zeros((100, 100, 3), dtype=np.uint8)
    img[30:70, 30:70] = (255, 255, 255)
    return img


@pytest.fixture
def circle_image():
    """200x200 grayscale image with a white circle."""
    img = np.zeros((200, 200), dtype=np.uint8)
    cv2.circle(img, (100, 100), 40, 255, 2)
    return img


@pytest.fixture
def uniform_image():
    """50x50 uniform grayscale image (no edges)."""
    return np.full((50, 50), 128, dtype=np.uint8)


@pytest.fixture
def vertical_edge_image():
    """100x100 image with a sharp vertical edge at column 50."""
    img = np.zeros((100, 100), dtype=np.uint8)
    img[:, 50:] = 255
    return img


@pytest.fixture
def horizontal_edge_image():
    """100x100 image with a sharp horizontal edge at row 50."""
    img = np.zeros((100, 100), dtype=np.uint8)
    img[50:, :] = 255
    return img


@pytest.fixture
def png_bytes(grayscale_image):
    """PNG-encoded bytes of the grayscale test image."""
    _, buf = cv2.imencode(".png", grayscale_image)
    return buf.tobytes()


@pytest.fixture
def jpeg_bytes(bgr_image):
    """JPEG-encoded bytes of the BGR test image."""
    _, buf = cv2.imencode(".jpg", bgr_image)
    return buf.tobytes()
