import cv2 as cv
import numpy as np 
from matplotlib import pyplot as plt
  
# Let's load a simple image with 3 black squares 
image = cv.imread('Bone.png') 
cv.waitKey(0) 
  
# Grayscale 
gray = cv.cvtColor(image, cv.COLOR_BGR2GRAY) 
  
# Find Canny edges 
edged = cv.Canny(gray, 35, 75) 
cv.waitKey(0) 
  
# Finding Contours 
# Use a copy of the image e.g. edged.copy() 
# since findContours alters the image 
contours, hierarchy = cv.findContours(edged,  
    cv.RETR_EXTERNAL, cv.CHAIN_APPROX_NONE) 
  
cv.imshow('Canny Edges After Contouring', edged) 
  
print("Number of Contours found = " + str(len(contours))) 
  
# Draw all contours 
# -1 signifies drawing all contours 
cv.drawContours(image, contours, -1, (0, 255, 0), 3) 
  
cv.imshow('Contours', image) 
cv.waitKey(0) 
cv.destroyAllWindows() 
