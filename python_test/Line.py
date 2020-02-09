import cv2
import numpy as np
from matplotlib import pyplot as plt
import matplotlib.pyplot as plt
from PIL import Image


nrows = 2
ncols = 3




def rgb2gray(rgb):
    return np.dot(rgb[...,:3], [0.2989, 0.5870, 0.1140])

# Reading color image as grayscale
img = cv2.imread("Bone2.png",)

# Showing grayscale image
#imgGray = cv2.imshow("Grayscale Image", img)
imgGray = rgb2gray(img) 
imgBlur = cv2.GaussianBlur(imgGray, (9, 9), 0)
#can be done with cvt colour





plt.subplot(nrows,ncols,1),plt.imshow(cv2.cvtColor(img, cv2.COLOR_BGR2RGB),cmap = 'gray')
plt.title('Original'), plt.xticks([]), plt.yticks([])
plt.subplot(nrows, ncols,2),plt.imshow(imgGray,cmap = 'gray')
plt.title('GrayScale'), plt.xticks([]), plt.yticks([])

#blur
'''
plt.subplot(nrows, ncols,3),plt.imshow(imgBlur,cmap = 'gray')
plt.title('GrayScale'), plt.xticks([]), plt.yticks([])
plt.subplot(nrows, ncols,4),plt.imshow(cv2.GaussianBlur(imgGray, (13, 13), 0),cmap = 'gray')
plt.title('GrayScale'), plt.xticks([]), plt.yticks([])
'''

#edge detection
#edge
sobelHorizontal= cv2.Sobel(imgGray,cv2.CV_64F,1,0,ksize=5)  # x
dirsobelVertical  = cv2.Sobel(imgBlur,cv2.CV_64F,0,1,ksize=5)  # ydir



plt.subplot(nrows, ncols,3),plt.imshow(sobelHorizontal,cmap = 'gray')
plt.title('Sobel X'), plt.xticks([]), plt.yticks([])
plt.subplot(nrows, ncols,4),plt.imshow(dirsobelVertical,cmap = 'gray')
plt.title('Sobel Y'), plt.xticks([]), plt.yticks([])

sobelSum = cv2.add(sobelHorizontal, dirsobelVertical)

#custom threshhold
'''
im = np.array(sobelSum)
threshhold = 128
for row in im:
    for col in im:
        if img[row, col] > threshhold:
            img[row, col] = 1
        else:
            img[row, col] = 0
'''
'''
height, width = img.shape[:2]
for x in range (0, width):
    for y in range(0, height):
        if(pixels[x, y] > (threshhold, threshhold, threshhold)):  
            pixels[x, y] = (255, 255, 255)
        else:
            pixels[x, y] = (0, 0, 0)
'''


plt.subplot(nrows, ncols, 5),plt.imshow(sobelSum,cmap = 'gray')
plt.title('Sobel Sum'), plt.xticks([]), plt.yticks([])


#canny edge detection
cannyThreshold = 100
cannyParam2 = (cannyThreshold*2.5)
imgGrayCopy = np.uint8(imgGray)
canny = cv2.Canny(imgGrayCopy,cannyThreshold,cannyParam2)
plt.subplot(nrows, ncols,6),plt.imshow(canny,cmap = 'gray')
plt.title('Canny'), plt.xticks([]), plt.yticks([])






#show
plt.show()

# waiting for key event
cv2.waitKey(0)

# destroying all windows
cv2.destroyAllWindows()