#! /usr/bin/env python3

# Eoin Wilkie
# Calculate the square root of a number

def sqrt(x):
	"""
	Calculate the square root of argument x.
	"""
	
	#Check that X is positive
	if x < 0:
		print("Error: negative value supplied")
		return -1
		
	#Initiial guess for the square root.
	z = x / 2.0
	
	#Continuously improve the guess.
	#Adapted from https://tour.golang.org/flowcontrol/8
	while abs(x - (z*z)) > 0.000001:
		z = z - (((z * z) - x) / (2 * z))
	
	return z

myval = 63.0
print("The square root of", myval, "is", sqrt(myval))


if(x < 0){
	System.out.println("Error: negative value supplied");
	return -1;
}
z = x / 2.0;

while(Math.abs(x - (z*z)) > 0.000001){
	z = z - (((z * z) - x) / (2 * z))
}