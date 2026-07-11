# Historic Code Inventory

All files are located under `/historic-code/src/`.

---

## sobel_canny_comparison.py

- **Purpose**: Compare Sobel and Canny edge detection on bone X-ray images
- **Algorithm/Technique**: Sobel gradient (X and Y), Gaussian blur, Canny edge detection
- **Inputs**: `../resources/Bone2.png` (hardcoded)
- **Outputs**: Matplotlib subplot window showing original, grayscale, Sobel X, Sobel Y, Sobel sum, and Canny edges
- **Dependencies**: cv2, numpy, matplotlib
- **Reusable**: Yes — `load_and_grayscale()`, `sobel_edges()`, and `canny_edges()` are clean, parameterised functions
- **Category**: Edge detection
- **Future destination**: Core edge detection module (e.g., `src/edge_detection/sobel.py`, `src/edge_detection/canny.py`)

---

## laplacian_sobel_canny.py

- **Purpose**: Apply Laplacian, Sobel, and Canny edge detection with contour extraction
- **Algorithm/Technique**: Laplacian of Gaussian, Sobel (X/Y with bitwise OR), Canny + findContours
- **Inputs**: `../resources/Bone.png` (hardcoded)
- **Outputs**: Matplotlib subplot window showing all edge results; prints contour count to console
- **Dependencies**: cv2, numpy, matplotlib
- **Reusable**: Yes — `laplacian_edge()`, `sobel_combined()`, `canny_with_contours()` are clean functions
- **Category**: Edge detection, Contour analysis
- **Future destination**: Core edge detection module and contour analysis module

---

## threshold_contours.py

- **Purpose**: Find contours using simple binary thresholding
- **Algorithm/Technique**: Binary threshold + findContours (RETR_TREE, CHAIN_APPROX_NONE)
- **Inputs**: `../resources/Bone3.png` (hardcoded)
- **Outputs**: OpenCV windows showing contours drawn on original and grayscale image; prints contour count
- **Dependencies**: cv2, numpy
- **Reusable**: Yes — `threshold_and_contours()` is a clean function
- **Category**: Contour analysis
- **Future destination**: Core contour detection module (e.g., `src/contours/threshold.py`)

---

## canny_contours.py

- **Purpose**: Find contours using Canny edge detection
- **Algorithm/Technique**: Canny edge detection + findContours (RETR_EXTERNAL, CHAIN_APPROX_NONE)
- **Inputs**: `../resources/Bone.png` (hardcoded)
- **Outputs**: OpenCV windows showing edges and contours; prints contour count
- **Dependencies**: cv2, numpy
- **Reusable**: Yes — `canny_find_contours()` is a clean function
- **Category**: Edge detection, Contour analysis
- **Future destination**: Core contour detection module (e.g., `src/contours/canny.py`)

---

## bone_distance_measure.py

- **Purpose**: Measure geometric distance between bone features (point-to-point, point-to-line)
- **Algorithm/Technique**: Euclidean distance, perpendicular point-to-line distance (cross product method)
- **Inputs**: `../resources/Bone.png` (hardcoded); hardcoded coordinate points
- **Outputs**: OpenCV window with drawn lines/points; distance printed to console
- **Dependencies**: cv2, numpy
- **Reusable**: Yes — `point_to_point_distance()` and `point_to_line_distance()` are pure utility functions with no I/O
- **Category**: Geometry measurement
- **Future destination**: Core geometry/measurement module (e.g., `src/measurement/distance.py`)

---

## hough_circle_detection.py

- **Purpose**: Detect circles in images using OpenCV's Hough Circle Transform
- **Algorithm/Technique**: Hough Circle Transform (cv2.HoughCircles with HOUGH_GRADIENT)
- **Inputs**: `../resources/circle3.png` (hardcoded)
- **Outputs**: OpenCV window showing detected circles; prints message if none found
- **Dependencies**: cv2, numpy
- **Reusable**: Yes — `detect_circles()` is a parameterised function returning circle data
- **Category**: Circle detection
- **Future destination**: Core shape detection module (e.g., `src/shapes/hough_circles.py`)

---

## manual_hough_circle.py

- **Purpose**: Implement the Hough Circle Transform manually (without OpenCV's built-in)
- **Algorithm/Technique**: Manual accumulator-based Hough Circle Transform using edge pixels, parametric circle equations, and vote thresholding
- **Inputs**: `../resources/circle.png` (hardcoded)
- **Outputs**: Saved result image (`../resources/result.png`); prints circle parameters to console
- **Dependencies**: PIL (Pillow), numpy, collections.defaultdict, math
- **Reusable**: Partially — `canny_edge_detector()` is a reusable function; the accumulator logic is in `__main__` and would need extraction
- **Category**: Circle detection, Experiment/demo code
- **Future destination**: Reference implementation; accumulator logic could be extracted to `src/shapes/manual_hough.py`

---

## kirsch_filter.py

- **Purpose**: Apply Kirsch compass edge detection using 8 directional kernels
- **Algorithm/Technique**: Kirsch operator — 8 compass kernels convolved with the image, taking the maximum response
- **Inputs**: `../resources/hand.png` (hardcoded)
- **Outputs**: Matplotlib window showing dilated edge result
- **Dependencies**: cv2, numpy, matplotlib
- **Reusable**: Yes — `kirsch_filter()` is a clean, well-structured function with input validation
- **Category**: Edge detection
- **Future destination**: Core edge detection module (e.g., `src/edge_detection/kirsch.py`)

---

## active_contour_snake.py

- **Purpose**: Segment bone structures using active contour (snake) model
- **Algorithm/Technique**: Active contour model (scikit-image), Gaussian smoothing, parametric initialisation
- **Inputs**: `../resources/Bone3.png` (hardcoded)
- **Outputs**: Matplotlib window showing initial contour and converged snake overlay
- **Dependencies**: cv2, numpy, matplotlib, scikit-image (rgb2gray, gaussian, active_contour)
- **Reusable**: No — all logic is at module level with no functions; hardcoded snake parameters
- **Category**: Segmentation
- **Future destination**: Needs full rewrite as a function; future `src/segmentation/active_contour.py`

---

## Summary by Category

| Category | Files |
|----------|-------|
| Edge detection | sobel_canny_comparison.py, laplacian_sobel_canny.py, kirsch_filter.py |
| Contour analysis | threshold_contours.py, canny_contours.py, laplacian_sobel_canny.py |
| Circle detection | hough_circle_detection.py, manual_hough_circle.py |
| Segmentation | active_contour_snake.py |
| Geometry measurement | bone_distance_measure.py |
| Visualisation | All scripts (embedded in __main__ blocks) |

## Reusability Assessment

| Reusability | Files |
|-------------|-------|
| Immediately reusable (clean functions) | kirsch_filter.py, bone_distance_measure.py, hough_circle_detection.py, sobel_canny_comparison.py, laplacian_sobel_canny.py, threshold_contours.py, canny_contours.py |
| Partially reusable (needs extraction) | manual_hough_circle.py |
| Not reusable (needs full rewrite) | active_contour_snake.py |
