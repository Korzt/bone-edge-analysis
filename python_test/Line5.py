import cv2 as cv

  
img = cv.imread("Bone.png")

guidanceLineA = (220, 100)
guidanceLineB = (475, 280)
anchorPoint = (159, 320)


#this is the guidance line.
#unsure how this will be doscovered exactly.
img = cv.line(img, guidanceLineA, guidanceLineB, (0, 0, 255), 2)

#this point should represent the anchor point
#unsure how this will be discovered exactly,
#the goal would be to identify the overall anchor point
#and pinpointing one location to base distance math on.
img = cv.line(img, anchorPoint, anchorPoint, (255, 0, 0), 5)

#the following 2 lines should be used to measure the disance
#	of the red line from the anchor point
#the distance will need to be set to correct scale
img = cv.line(img, anchorPoint, guidanceLineA, (0, 255, 0), 1)
img = cv.line(img, anchorPoint, guidanceLineB, (0, 255, 0), 1)

cv.imshow("Image", img)

cv.waitKey(0)
cv.destroyAllWindows()