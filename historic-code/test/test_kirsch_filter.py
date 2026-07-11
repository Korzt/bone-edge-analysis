import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'src'))

import numpy as np
import cv2
import pytest
from kirsch_filter import kirsch_filter


def test_kirsch_filter_returns_correct_shape():
    gray = np.zeros((100, 100), dtype=np.uint8)
    cv2.rectangle(gray, (25, 25), (75, 75), 255, -1)
    result = kirsch_filter(gray)
    assert result.shape == gray.shape


def test_kirsch_filter_detects_edges():
    gray = np.zeros((100, 100), dtype=np.uint8)
    cv2.rectangle(gray, (25, 25), (75, 75), 255, -1)
    result = kirsch_filter(gray)
    # Edges should have non-zero values
    assert result.max() > 0
    # Center of the white square should have lower edge response than border
    center_val = result[50, 50]
    border_val = result[25, 50]
    assert border_val > center_val


def test_kirsch_filter_uniform_image_no_edges():
    gray = np.full((50, 50), 128, dtype=np.uint8)
    result = kirsch_filter(gray)
    # Uniform image should produce minimal edge response
    assert result.mean() < 10


def test_kirsch_filter_rejects_color_image():
    color = np.zeros((50, 50, 3), dtype=np.uint8)
    with pytest.raises(ValueError):
        kirsch_filter(color)
