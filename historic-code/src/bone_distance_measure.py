import cv2 as cv
import numpy as np


def point_to_point_distance(pt1, pt2):
    return np.linalg.norm(np.array(pt1) - np.array(pt2))


def point_to_line_distance(point, line_start, line_end):
    """Perpendicular distance from point to line defined by two points."""
    p = np.array(point, dtype=np.float64)
    a = np.array(line_start, dtype=np.float64)
    b = np.array(line_end, dtype=np.float64)
    line_vec = b - a
    line_len = np.linalg.norm(line_vec)
    if line_len == 0:
        return np.linalg.norm(p - a)
    return np.abs(np.cross(line_vec, a - p)) / line_len


if __name__ == "__main__":
    img = cv.imread("../resources/Bone.png")

    guidanceLineA = (220, 100)
    guidanceLineB = (475, 280)
    anchorPoint = (159, 320)

    img = cv.line(img, guidanceLineA, guidanceLineB, (0, 0, 255), 2)
    img = cv.line(img, anchorPoint, anchorPoint, (255, 0, 0), 5)
    img = cv.line(img, anchorPoint, guidanceLineA, (0, 255, 0), 1)
    img = cv.line(img, anchorPoint, guidanceLineB, (0, 255, 0), 1)

    dist = point_to_line_distance(anchorPoint, guidanceLineA, guidanceLineB)
    print(f"Distance from anchor to guidance line: {dist:.2f}")

    cv.imshow("Image", img)
    cv.waitKey(0)
    cv.destroyAllWindows()
