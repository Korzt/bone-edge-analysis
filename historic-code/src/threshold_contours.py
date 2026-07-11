import numpy as np
import cv2 as cv


def threshold_and_contours(img, thresh_val=127):
    gray = cv.cvtColor(img, cv.COLOR_BGR2GRAY)
    _, thresh = cv.threshold(gray, thresh_val, 255, 0)
    contours, hierarchy = cv.findContours(thresh, cv.RETR_TREE, cv.CHAIN_APPROX_NONE)
    return gray, thresh, contours, hierarchy


if __name__ == "__main__":
    img = cv.imread('../resources/Bone3.png')
    gray, thresh, contours, hierarchy = threshold_and_contours(img)
    print("Number of contours = " + str(len(contours)))
    cv.drawContours(img, contours, -1, (0, 255, 0), 3)
    cv.imshow("Image", img)
    cv.imshow("Image Gray", gray)
    cv.waitKey(0)
    cv.destroyAllWindows()
