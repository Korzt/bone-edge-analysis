import numpy as np
import cv2
import pytest


class TestSobelCannyComparison:
    """Tests for operations in sobel_canny_comparison.py"""

    def test_grayscale_conversion(self):
        img = np.zeros((100, 100, 3), dtype=np.uint8)
        img[40:60, 40:60] = (255, 128, 64)
        gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY).astype(np.float64)
        assert gray.shape == (100, 100)
        assert gray.dtype == np.float64

    def test_gaussian_blur(self):
        gray = np.random.randint(0, 255, (100, 100), dtype=np.uint8).astype(np.float64)
        blurred = cv2.GaussianBlur(gray, (9, 9), 0)
        assert blurred.shape == gray.shape
        # Blurred image should have less variance
        assert blurred.std() <= gray.std()

    def test_sobel_x_detects_vertical_edge(self):
        gray = np.zeros((100, 100), dtype=np.float64)
        gray[:, 50:] = 255
        sobelX = cv2.Sobel(gray, cv2.CV_64F, 1, 0, ksize=5)
        # Max response should be at the vertical edge (col 50)
        assert np.abs(sobelX[:, 50]).mean() > np.abs(sobelX[:, 25]).mean()

    def test_sobel_y_detects_horizontal_edge(self):
        gray = np.zeros((100, 100), dtype=np.float64)
        gray[50:, :] = 255
        sobelY = cv2.Sobel(gray, cv2.CV_64F, 0, 1, ksize=5)
        assert np.abs(sobelY[50, :]).mean() > np.abs(sobelY[25, :]).mean()

    def test_canny_output_is_binary(self):
        gray = np.zeros((100, 100), dtype=np.uint8)
        cv2.rectangle(gray, (30, 30), (70, 70), 255, -1)
        canny = cv2.Canny(gray, 100, 250)
        unique_vals = set(np.unique(canny))
        assert unique_vals.issubset({0, 255})


class TestLaplacianSobelCanny:
    """Tests for operations in laplacian_sobel_canny.py"""

    def test_laplacian_detects_edges(self):
        gray = np.zeros((100, 100), dtype=np.uint8)
        cv2.rectangle(gray, (30, 30), (70, 70), 255, -1)
        lap = cv2.Laplacian(gray, cv2.CV_64F, ksize=3)
        lap = np.uint8(np.absolute(lap))
        assert lap.max() > 0

    def test_sobel_combined_bitwise_or(self):
        gray = np.zeros((100, 100), dtype=np.uint8)
        cv2.rectangle(gray, (30, 30), (70, 70), 255, -1)
        sobelX = np.uint8(np.absolute(cv2.Sobel(gray, cv2.CV_64F, 1, 0)))
        sobelY = np.uint8(np.absolute(cv2.Sobel(gray, cv2.CV_64F, 0, 1)))
        combined = cv2.bitwise_or(sobelX, sobelY)
        # Combined should have at least as many edge pixels as either alone
        assert combined.sum() >= sobelX.sum()
        assert combined.sum() >= sobelY.sum()

    def test_canny_then_contours(self):
        gray = np.zeros((100, 100), dtype=np.uint8)
        cv2.rectangle(gray, (30, 30), (70, 70), 255, -1)
        edges = cv2.Canny(gray, 40, 55)
        contours, hierarchy = cv2.findContours(edges, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE)
        assert len(contours) >= 1
        assert hierarchy is not None


class TestThresholdContours:
    """Tests for operations in threshold_contours.py"""

    def test_threshold_binary(self):
        gray = np.zeros((100, 100), dtype=np.uint8)
        gray[40:60, 40:60] = 200
        _, thresh = cv2.threshold(gray, 127, 255, 0)
        assert thresh[50, 50] == 255
        assert thresh[0, 0] == 0

    def test_find_contours_retr_tree(self):
        gray = np.zeros((100, 100), dtype=np.uint8)
        cv2.circle(gray, (50, 50), 20, 255, -1)
        _, thresh = cv2.threshold(gray, 127, 255, 0)
        contours, hierarchy = cv2.findContours(thresh, cv2.RETR_TREE, cv2.CHAIN_APPROX_NONE)
        assert len(contours) >= 1

    def test_draw_contours_modifies_image(self):
        img = np.zeros((100, 100, 3), dtype=np.uint8)
        gray = np.zeros((100, 100), dtype=np.uint8)
        cv2.circle(gray, (50, 50), 20, 255, -1)
        _, thresh = cv2.threshold(gray, 127, 255, 0)
        contours, _ = cv2.findContours(thresh, cv2.RETR_TREE, cv2.CHAIN_APPROX_NONE)
        cv2.drawContours(img, contours, -1, (0, 255, 0), 3)
        # Green channel should have non-zero pixels where contours were drawn
        assert img[:, :, 1].max() == 255


class TestCannyContours:
    """Tests for operations in canny_contours.py"""

    def test_canny_finds_external_contours(self):
        gray = np.zeros((100, 100), dtype=np.uint8)
        cv2.rectangle(gray, (20, 20), (40, 40), 255, -1)
        cv2.rectangle(gray, (60, 60), (80, 80), 255, -1)
        edged = cv2.Canny(gray, 35, 75)
        contours, _ = cv2.findContours(edged, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE)
        assert len(contours) >= 2


class TestBoneDistanceMeasure:
    """Tests for operations in bone_distance_measure.py"""

    def test_draw_line_modifies_image(self):
        img = np.zeros((400, 500, 3), dtype=np.uint8)
        ptA = (220, 100)
        ptB = (475, 280)
        cv2.line(img, ptA, ptB, (0, 0, 255), 2)
        # Red channel should have drawn pixels
        assert img[:, :, 2].max() == 255

    def test_point_to_line_distance(self):
        # Verify distance math that bone_distance_measure relies on
        ptA = np.array([220, 100])
        ptB = np.array([475, 280])
        anchor = np.array([159, 320])
        dist_a = np.linalg.norm(anchor - ptA)
        dist_b = np.linalg.norm(anchor - ptB)
        assert dist_a > 0
        assert dist_b > 0
        # Anchor is closer to A than B
        assert dist_a < dist_b


class TestHoughCircleDetection:
    """Tests for operations in hough_circle_detection.py"""

    def test_hough_circles_detects_circle(self):
        gray = np.zeros((200, 200), dtype=np.uint8)
        cv2.circle(gray, (100, 100), 40, 255, 2)
        blurred = cv2.blur(gray, (3, 3))
        circles = cv2.HoughCircles(blurred, cv2.HOUGH_GRADIENT, 1, 20,
                                   param1=50, param2=20, minRadius=30, maxRadius=50)
        assert circles is not None
        assert len(circles[0]) >= 1
        # Detected center should be near (100, 100)
        x, y, r = circles[0][0]
        assert abs(x - 100) < 5
        assert abs(y - 100) < 5

    def test_hough_circles_no_circle(self):
        gray = np.zeros((200, 200), dtype=np.uint8)
        blurred = cv2.blur(gray, (3, 3))
        circles = cv2.HoughCircles(blurred, cv2.HOUGH_GRADIENT, 1, 20,
                                   param1=50, param2=30, minRadius=1, maxRadius=40)
        assert circles is None
