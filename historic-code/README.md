# Bone Edge Analysis

Computer vision experiments exploring edge detection, contour finding, and shape analysis on bone X-ray images. The goal is to measure geometric relationships (distances, alignment) on bone structures.

## Project Structure

```
├── src/
│   ├── sobel_canny_comparison.py   # Sobel vs Canny edge detection comparison
│   ├── laplacian_sobel_canny.py    # Laplacian + Sobel + Canny with contours
│   ├── threshold_contours.py       # Contour detection via thresholding
│   ├── canny_contours.py           # Canny edge detection with contour finding
│   ├── bone_distance_measure.py    # Distance measurement between bone features
│   ├── hough_circle_detection.py   # Hough Circle Transform (OpenCV)
│   ├── manual_hough_circle.py      # Manual Hough Circle implementation
│   ├── kirsch_filter.py            # Kirsch compass edge detection
│   └── active_contour_snake.py     # Active contour (snake) segmentation
├── test/
│   ├── test_kirsch_filter.py       # Tests for Kirsch filter function
│   ├── test_manual_hough_circle.py # Tests for manual Hough circle edge detector
│   └── test_edge_detection.py      # Tests for Sobel, Canny, contours, Hough
├── resources/                      # Test-shape images; the bone X-rays were removed (see below)
├── requirements.txt
└── .gitignore
```

## Setup

```bash
pip install -r requirements.txt
```

## Usage

Run any script from the `src/` directory:

```bash
cd src
python bone_distance_measure.py
```

## Tests

```bash
python -m pytest test -v
```

## Missing X-ray images

The bone and hand X-rays these scripts were written against (`Bone.png`–`Bone5.png`,
`hand.png`) were removed in December 2026: they were clinical radiographs downloaded
from the web, with no recorded source or licence. To run the bone scripts, put your own
images under those names in `resources/`. The test shapes are still included.
