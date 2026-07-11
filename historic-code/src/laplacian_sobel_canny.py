import numpy as np
import cv2 as cv
from matplotlib import pyplot as plt


def laplacian_edge(gray, ksize=3):
    lap = cv.Laplacian(gray, cv.CV_64F, ksize=ksize)
    return np.uint8(np.absolute(lap))


def sobel_combined(gray):
    sobelX = np.uint8(np.absolute(cv.Sobel(gray, cv.CV_64F, 1, 0)))
    sobelY = np.uint8(np.absolute(cv.Sobel(gray, cv.CV_64F, 0, 1)))
    return sobelX, sobelY, cv.bitwise_or(sobelX, sobelY)


def canny_with_contours(gray, thresh1=40, thresh2=55):
    edges = cv.Canny(gray, thresh1, thresh2)
    contours, hierarchy = cv.findContours(edges, cv.RETR_EXTERNAL, cv.CHAIN_APPROX_NONE)
    return edges, contours, hierarchy


if __name__ == "__main__":
    img = cv.imread('../resources/Bone.png', cv.IMREAD_GRAYSCALE)
    lap = laplacian_edge(img)
    sobelX, sobelY, sobelCombined = sobel_combined(img)
    edges, contours, _ = canny_with_contours(img)

    print("Number of Contours found = " + str(len(contours)))

    titles = ["images", "laplacian", "sobelX", "sobelY", "sobel", "edges"]
    images = [img, lap, sobelX, sobelY, sobelCombined, edges]

    for i in range(6):
        plt.subplot(2, 3, i + 1), plt.imshow(images[i], 'gray')
        plt.title(titles[i])
    plt.show()
