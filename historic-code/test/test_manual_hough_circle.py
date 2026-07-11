import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'src'))

import numpy as np
from PIL import Image
import pytest
from manual_hough_circle import canny_edge_detector


def test_canny_edge_detector_finds_edges():
    # Create image with a white circle on black background
    img = Image.new("RGB", (100, 100), (0, 0, 0))
    from PIL import ImageDraw
    draw = ImageDraw.Draw(img)
    draw.ellipse((30, 30, 70, 70), fill=(255, 255, 255))
    edges = list(canny_edge_detector(img))
    assert len(edges) > 0


def test_canny_edge_detector_blank_image():
    img = Image.new("RGB", (50, 50), (0, 0, 0))
    edges = list(canny_edge_detector(img))
    assert len(edges) == 0


def test_canny_edge_detector_returns_tuples():
    img = Image.new("RGB", (100, 100), (0, 0, 0))
    from PIL import ImageDraw
    draw = ImageDraw.Draw(img)
    draw.rectangle((20, 20, 80, 80), fill=(255, 255, 255))
    edges = list(canny_edge_detector(img))
    assert all(isinstance(pt, tuple) and len(pt) == 2 for pt in edges)
