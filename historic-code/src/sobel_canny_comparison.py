import cv2
import numpy as np
import matplotlib.pyplot as plt


def load_and_grayscale(path):
    img = cv2.imread(path)
    gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY).astype(np.float64)
    return img, gray


def sobel_edges(gray, blur_ksize=(9, 9), sobel_ksize=5):
    blurred = cv2.GaussianBlur(gray, blur_ksize, 0)
    sobelX = cv2.Sobel(gray, cv2.CV_64F, 1, 0, ksize=sobel_ksize)
    sobelY = cv2.Sobel(blurred, cv2.CV_64F, 0, 1, ksize=sobel_ksize)
    return sobelX, sobelY, cv2.add(sobelX, sobelY)


def canny_edges(gray, threshold=100, ratio=2.5):
    gray_uint8 = np.uint8(gray)
    return cv2.Canny(gray_uint8, threshold, int(threshold * ratio))


if __name__ == "__main__":
    img, imgGray = load_and_grayscale("../resources/Bone2.png")
    sobelX, sobelY, sobelSum = sobel_edges(imgGray)
    canny = canny_edges(imgGray)

    nrows, ncols = 2, 3
    plt.subplot(nrows, ncols, 1), plt.imshow(cv2.cvtColor(img, cv2.COLOR_BGR2RGB))
    plt.title('Original'), plt.xticks([]), plt.yticks([])
    plt.subplot(nrows, ncols, 2), plt.imshow(imgGray, cmap='gray')
    plt.title('GrayScale'), plt.xticks([]), plt.yticks([])
    plt.subplot(nrows, ncols, 3), plt.imshow(sobelX, cmap='gray')
    plt.title('Sobel X'), plt.xticks([]), plt.yticks([])
    plt.subplot(nrows, ncols, 4), plt.imshow(sobelY, cmap='gray')
    plt.title('Sobel Y'), plt.xticks([]), plt.yticks([])
    plt.subplot(nrows, ncols, 5), plt.imshow(sobelSum, cmap='gray')
    plt.title('Sobel Sum'), plt.xticks([]), plt.yticks([])
    plt.subplot(nrows, ncols, 6), plt.imshow(canny, cmap='gray')
    plt.title('Canny'), plt.xticks([]), plt.yticks([])
    plt.show()
