# Current Architecture

## Overview

The project has no formal architecture. It consists of standalone Python scripts, each implementing a specific computer vision technique. Scripts are independent; they do not import from each other (with the exception of test files importing from source).

The codebase follows a "research notebook" pattern: each script is a self-contained experiment that loads data, processes it, and displays results.

## Data Flow

```
Image file on disk (hardcoded path)
    ↓
cv2.imread() / PIL Image.open()
    ↓
Preprocessing (grayscale, blur)
    ↓
Algorithm application (edge detection, contours, circles, etc.)
    ↓
Visualisation (matplotlib/OpenCV GUI window)
```

There is no data pipeline, no intermediate storage, and no result export (except one script saving an image file).

## Code Organisation

All source files live in `historic-code/src/`. Each file contains:

1. Import statements
2. One or more utility functions (the algorithm logic)
3. A `__main__` block that runs a hardcoded demo

Functions are generally well-separated from the demo code, which makes them partially reusable. However, they are not importable as a package (no `__init__.py`).

## Script Relationships

| Script | Technique | Shares Logic With |
|--------|-----------|-------------------|
| sobel_canny_comparison.py | Sobel + Canny | laplacian_sobel_canny.py (overlapping Sobel/Canny) |
| laplacian_sobel_canny.py | Laplacian + Sobel + Canny + Contours | sobel_canny_comparison.py, canny_contours.py |
| threshold_contours.py | Threshold + Contours | canny_contours.py (contour finding) |
| canny_contours.py | Canny + Contours | laplacian_sobel_canny.py |
| bone_distance_measure.py | Geometry (distance) | None (unique) |
| hough_circle_detection.py | Hough Circle (OpenCV) | manual_hough_circle.py (same problem, different approach) |
| manual_hough_circle.py | Hough Circle (manual) | hough_circle_detection.py |
| kirsch_filter.py | Kirsch compass filter | None (unique) |
| active_contour_snake.py | Active contour (snake) | None (unique) |

## Shared Functionality

Several patterns are duplicated across scripts:

- Image loading and grayscale conversion (at least 4 scripts)
- Canny edge detection (3 scripts with slightly different parameters)
- Contour finding (3 scripts)
- Visualisation with matplotlib subplots (3 scripts)

## Dependencies Between Experiments

There are no runtime dependencies between scripts. Each is fully independent. However, conceptually:

- Edge detection outputs (Sobel, Canny, Kirsch) feed into contour detection
- Contour detection feeds into shape analysis
- Circle detection is a specialised shape detection
- Distance measurement operates on detected features

These logical dependencies are not encoded in the code.

## Limitations of Current Structure

### Prevents Reuse

- No package structure means functions cannot be imported cleanly
- Duplicate implementations of the same operations across files
- No shared utilities module

### Prevents Testing

- `__main__` blocks mix logic with I/O (image loading, GUI display)
- Some scripts (active_contour_snake.py) have all logic at module level with no functions
- Tests must use `sys.path.insert` hacks to import functions

### Prevents User-Friendly Operation

- Hardcoded file paths (e.g., `"../resources/Bone.png"`)
- No command-line argument parsing
- No configuration system
- Requires GUI display (matplotlib/OpenCV windows)
- No batch processing capability

### Prevents Extension

- No interfaces or abstractions (e.g., no common "EdgeDetector" protocol)
- No separation between algorithm logic, I/O, and presentation
- Adding a new technique requires creating an entirely new script
- No pipeline composition (cannot chain operations)
