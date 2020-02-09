# Imports PIL module  
import cv2
  
# open method used to open different extension image file 
im = cv2.imread("Bone.png")  
  
# This method will show image in any image viewer  
cv2.imshow(im)  
cv2.waitKey()