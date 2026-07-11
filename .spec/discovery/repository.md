# Repository Overview

## Purpose

Bone Edge Analysis is a computer vision project exploring edge detection, contour finding, shape analysis, and geometric measurement on bone X-ray images. The project investigates multiple algorithms for identifying bone structures and measuring spatial relationships between them.

## Directory Structure

```
bone-edge-analysis/
├── .github/workflows/
│   └── ci.yml                      # GitHub Actions CI pipeline
├── .spec/
│   ├── decisions/                  # Architecture Decision Records
│   ├── discovery/                  # Repository discovery documentation
│   └── steering/                   # Project direction and standards
├── historic-code/
│   ├── src/                        # Original experimental scripts (9 files)
│   ├── test/                       # Tests for historic experiments (3 files)
│   └── resources/                  # Input images (bone X-rays, test shapes)
├── initiatives/
│   └── 001-github-actions/         # Initiative tracking
├── prompts/                        # Structured prompts for AI-assisted development
├── test/
│   └── test_placeholder.py        # Placeholder test for CI validation
├── .gitignore
├── README.md
└── requirements.txt
```

## Current Entry Points

There is no unified entry point. The project is currently executed by running individual scripts:

```bash
cd historic-code/src
python bone_distance_measure.py
python sobel_canny_comparison.py
python hough_circle_detection.py
# etc.
```

Each script in `historic-code/src/` has a `if __name__ == "__main__":` block that loads a hardcoded image path and displays results via matplotlib or OpenCV windows.

## How the Project Is Currently Executed

1. User manually selects a script to run
2. Script loads a specific image from `historic-code/resources/`
3. Processing is performed
4. Results are displayed in a GUI window (matplotlib plot or OpenCV imshow)
5. No results are saved programmatically (except `manual_hough_circle.py` which saves to a file)

## Existing Dependencies

From `requirements.txt`:

- numpy
- opencv-python
- matplotlib
- Pillow
- scikit-image
- pytest

No version pinning is applied.

## Current Testing Approach

- Test framework: pytest
- Historic tests in `historic-code/test/` cover:
  - Edge detection algorithms (Sobel, Canny, Laplacian, contours, Hough)
  - Kirsch filter function
  - Manual Hough circle edge detector
- New test directory `test/` contains only a placeholder test (`assert True`)
- Tests use synthetic images (generated via numpy/OpenCV) rather than real image fixtures
- No coverage threshold configured

## Current CI Status

- GitHub Actions workflow configured (`.github/workflows/ci.yml`)
- Triggers on push and pull requests to `master` branch
- Runs on Ubuntu latest with Python 3.12
- Installs `requirements.txt` and runs `pytest -v`
- No linting, type checking, or coverage reporting

---

## Current State vs Desired Future State

### Current State

- Collection of independent experimental scripts in `historic-code/src/`
- No package structure (no `__init__.py`, no `setup.py` or `pyproject.toml`)
- No unified CLI or API
- Hardcoded file paths in scripts
- GUI-dependent output (requires display)
- No `/src` application code yet (directory does not exist at top level)

### Desired Future State

- Maintainable application code in `/src` with reusable components
- Unified entry point (CLI, desktop app, or web interface)
- Configurable inputs (not hardcoded paths)
- Headless-capable processing (no GUI dependency for core logic)
- Package structure with proper imports
- Comprehensive test coverage
- Historic code preserved as reference only
