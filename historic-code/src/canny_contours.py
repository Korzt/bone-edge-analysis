import cv2 as cv
import numpy as np


def canny_find_contours(img, thresh1=35, thresh2=75):
    gray = cv.cvtColor(img, cv.COLOR_BGR2GRAY)
    edged = cv.Canny(gray, thresh1, thresh2)
    contours, hierarchy = cv.findContours(edged, cv.RETR_EXTERNAL, cv.CHAIN_APPROX_NONE)
    return edged, contours, hierarchy


if __name__ == "__main__":
    image = cv.imread('../resources/Bone.png')
    edged, contours, _ = canny_find_contours(image)
    print("Number of Contours found = " + str(len(contours)))
    cv.drawContours(image, contours, -1, (0, 255, 0), 3)
    cv.imshow('Canny Edges After Contouring', edged)
    cv.imshow('Contours', image)
    cv.waitKey(0)
    cv.destroyAllWindows()
