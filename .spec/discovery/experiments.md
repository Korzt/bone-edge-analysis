# Existing Experiments

## Edge Detection

### Experiment: Sobel vs Canny Comparison

- **Research goal**: Compare gradient-based (Sobel) and non-maximum suppression (Canny) edge detection on bone X-rays
- **Technique**: Sobel X/Y gradients with Gaussian blur, Canny with configurable threshold and ratio
- **Implementation**: `sobel_canny_comparison.py` — separate functions for each method, matplotlib visualisation
- **Strengths**: Clean function separation; parameterised (blur kernel size, Sobel kernel size, Canny threshold)
- **Limitations**: No quantitative comparison metric; visual-only evaluation
- **Potential future role**: Foundation for an edge detection comparison tool; functions directly reusable

### Experiment: Laplacian + Sobel + Canny Combined

- **Research goal**: Compare second-order (Laplacian) and first-order (Sobel, Canny) edge operators on the same image
- **Technique**: Laplacian of Gaussian, Sobel X/Y with bitwise OR combination, Canny with contour extraction
- **Implementation**: `laplacian_sobel_canny.py` — three separate functions, matplotlib grid display
- **Strengths**: Demonstrates relationship between edge detection and contour extraction; good function design
- **Limitations**: Parameters not exposed to user; no way to compare algorithms quantitatively
- **Potential future role**: Multi-algorithm edge detection pipeline; contour extraction component

### Experiment: Kirsch Compass Edge Detection

- **Research goal**: Apply directional edge detection using all 8 compass orientations
- **Technique**: 8 Kirsch convolution kernels, maximum response selection, morphological dilation
- **Implementation**: `kirsch_filter.py` — single well-structured function with input validation
- **Strengths**: Best-structured code in the repository; validates input; independent of visualisation
- **Limitations**: Dilation in __main__ block is not part of the core function; no direction output (only magnitude)
- **Potential future role**: Directional edge detection module; could be extended to output dominant edge direction

---

## Contour Detection

### Experiment: Threshold-Based Contour Detection

- **Research goal**: Extract contours using simple binary thresholding
- **Technique**: Global threshold (127), RETR_TREE hierarchy, CHAIN_APPROX_NONE full contours
- **Implementation**: `threshold_contours.py` — single function returning gray, threshold, contours, hierarchy
- **Strengths**: Simple and fast; returns hierarchy information for nested contour analysis
- **Limitations**: Fixed threshold not suitable for varied bone X-ray contrast; no adaptive thresholding
- **Potential future role**: Baseline contour method; could be extended with Otsu or adaptive thresholding

### Experiment: Canny-Based Contour Detection

- **Research goal**: Extract external contours from Canny edge maps
- **Technique**: Canny (thresh1=35, thresh2=75), RETR_EXTERNAL, CHAIN_APPROX_NONE
- **Implementation**: `canny_contours.py` — single function returning edges, contours, hierarchy
- **Strengths**: External-only contours reduce noise; good for isolating bone outlines
- **Limitations**: Parameters hardcoded; no post-processing of contours (filtering by area, smoothing)
- **Potential future role**: Primary contour extraction method for bone outline detection

---

## Circle Detection

### Experiment: Hough Circle Transform (OpenCV)

- **Research goal**: Detect circular structures in images using standard Hough method
- **Technique**: cv2.HoughCircles with HOUGH_GRADIENT, blur preprocessing
- **Implementation**: `hough_circle_detection.py` — `detect_circles()` function with configurable parameters
- **Strengths**: Uses proven OpenCV implementation; parameterised (param1, param2, min/max radius)
- **Limitations**: Sensitive to parameter tuning; may not generalise well across different bone images
- **Potential future role**: Circle/arc detection for joint head analysis (femoral head, humeral head)

### Experiment: Manual Hough Circle Implementation

- **Research goal**: Understand and implement the Hough Circle Transform from scratch
- **Technique**: Edge detection → parametric circle voting → accumulator thresholding → non-maximum suppression
- **Implementation**: `manual_hough_circle.py` — uses PIL for edge detection; accumulator logic in __main__
- **Strengths**: Educational value; demonstrates the algorithm's inner workings; adjustable radius range
- **Limitations**: Slow (brute force); edge detector uses PIL's basic FIND_EDGES filter; main logic not in a function
- **Potential future role**: Reference implementation only; OpenCV version preferred for production use

---

## Distance Measurement

### Experiment: Bone Distance Measurement

- **Research goal**: Measure geometric distances between bone features (guidance lines and anchor points)
- **Technique**: Point-to-point (Euclidean) and point-to-line (perpendicular) distance calculations
- **Implementation**: `bone_distance_measure.py` — pure math utility functions + visualisation demo
- **Strengths**: Clean pure functions with no side effects; numerically robust (handles zero-length lines)
- **Limitations**: Feature points are hardcoded; no automatic feature detection; no angle measurement
- **Potential future role**: Core measurement module; combine with edge/contour detection for automated measurement

---

## Segmentation

### Experiment: Active Contour Snake

- **Research goal**: Segment bone boundaries using energy-minimising active contour models
- **Technique**: scikit-image active_contour with Gaussian smoothing; parametric circle initialisation
- **Implementation**: `active_contour_snake.py` — all logic at module level (no functions)
- **Strengths**: Demonstrates advanced segmentation; scikit-image provides robust implementation
- **Limitations**: No function encapsulation; hardcoded snake parameters (alpha, beta, gamma); circular initialisation may not suit all bone shapes
- **Potential future role**: Semi-automatic segmentation tool; needs function extraction and parameter exposure
