import numpy as np
import cv2 as cv
from matplotlib import pyplot as plt

img = cv.imread('Bone.png', cv.IMREAD_GRAYSCALE)

lap = cv.Laplacian(img, cv.CV_64F, ksize=3)
lap = np.uint8(np.absolute(lap))
sobelX = cv.Sobel(img, cv.CV_64F, 1, 0)
sobelY = cv.Sobel(img, cv.CV_64F, 0, 1)

sobelX = np.uint8(np.absolute(sobelX))
sobelY = np.uint8(np.absolute(sobelY))

sobelCombined = cv.bitwise_or(sobelX, sobelY)




edges = cv.Canny(img,40,55)






edged = cv.Canny(edges, 35, 75) 
cv.waitKey(0) 

contours, hierarchy = cv.findContours(edged,  
    cv.RETR_EXTERNAL, cv.CHAIN_APPROX_NONE) 
  
cv.imshow('Canny Edges After Contouring', edged) 
  
print("Number of Contours found = " + str(len(contours))) 
  
# Draw all contours 
# -1 signifies drawing all contours 
cv.drawContours(img, contours, -1, (0, 255, 0), 3) 
  
cv.imshow('Contours', img) 
cv.waitKey(0) 
cv.destroyAllWindows() 




titles = ["images", "lapiacian", "sobelX", "sobelY", "sobel", "edges"]
images = [img, lap, sobelX, sobelY, sobelCombined, edges]


for i in range(6):
	plt.subplot(2, 3, i+1), plt.imshow(images[i], 'gray')
	plt.title(titles[i])
	
plt.show()