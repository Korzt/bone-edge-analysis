import numpy as np
import cv2 as cv
from matplotlib import pyplot as plt

img = cv.imread('Bone3.png')

imgray = cv.cvtColor(img, cv.COLOR_BGR2GRAY)
ret, thresh = cv.threshold(imgray, 127, 255, 0)
contours, hierarchy = cv.findContours(thresh, cv.RETR_TREE, cv.CHAIN_APPROX_NONE)
print("Number of contours = " + str(len(contours)))
print(contours[0])
cv.drawContours(img, contours, -1, (0, 255, 0), 3)

cv.imshow("Image", img)
cv.imshow("Image Gray", imgray)
cv.waitKey(0)
cv.destroyAllWindows()