import numpy as np
import cv2
from matplotlib import pyplot as plt


def kirsch_filter(gray):
    if gray.ndim > 2:
        raise ValueError("Input must be a single channel image (gray)")
    kernels = [
        np.array([[ 5,  5,  5], [-3,  0, -3], [-3, -3, -3]], dtype=np.float32),
        np.array([[ 5,  5, -3], [ 5,  0, -3], [-3, -3, -3]], dtype=np.float32),
        np.array([[ 5, -3, -3], [ 5,  0, -3], [ 5, -3, -3]], dtype=np.float32),
        np.array([[-3, -3, -3], [ 5,  0, -3], [ 5,  5, -3]], dtype=np.float32),
        np.array([[-3, -3, -3], [-3,  0, -3], [ 5,  5,  5]], dtype=np.float32),
        np.array([[-3, -3, -3], [-3,  0,  5], [-3,  5,  5]], dtype=np.float32),
        np.array([[-3, -3,  5], [-3,  0,  5], [-3, -3,  5]], dtype=np.float32),
        np.array([[-3,  5,  5], [-3,  0,  5], [-3, -3, -3]], dtype=np.float32),
    ]
    responses = [
        cv2.normalize(cv2.filter2D(gray, cv2.CV_32F, k), None, 0, 255, cv2.NORM_MINMAX, cv2.CV_8UC1)
        for k in kernels
    ]
    magn = responses[0]
    for r in responses[1:]:
        magn = cv2.max(magn, r)
    return magn


if __name__ == "__main__":
    fg = cv2.imread("../resources/hand.png")
    gray = cv2.cvtColor(fg, cv2.COLOR_BGR2GRAY)
    edges = kirsch_filter(gray)

    kernel = np.ones((5, 5), np.uint8)
    dilated = cv2.dilate(edges, kernel, iterations=1)

    plt.imshow(dilated, interpolation='none', cmap='gray')
    plt.xticks([]), plt.yticks([])
    plt.show()
