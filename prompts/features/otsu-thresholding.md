# Feature: Otsu Adaptive Thresholding

---

# Feature Description

> **Name**: Otsu Adaptive Thresholding
> **Slug**: otsu-thresholding
> **Category**: contours
> **Summary**: Automatically find the optimal binary threshold using Otsu's method, then extract and draw contours.
> **Motivation**: The existing `threshold_contours` algorithm uses a fixed threshold (default 127) which performs poorly on images with varying contrast. Otsu's method calculates the optimal threshold per-image, producing much better contour detection on real bone X-rays without manual parameter tuning.

---

# Stage 1: Discovery

Read the following before making decisions:

- `src/core/contours/threshold.py` — existing threshold contour implementation
- `src/core/algorithms.py` — current registrations
- `src/core/types.py` — shared data types
- `.spec/architecture/interfaces.md` — interface contracts

Produce `.spec/features/otsu-thresholding/discovery.md` containing:

- What existing code is relevant
- What will be affected
- Any new dependencies required
- Edge cases or constraints
- Which historic-code files inform this implementation

---

# Stage 2: Architecture

Produce `.spec/features/otsu-thresholding/architecture.md` containing:

- File location
- Function signature with full type hints
- Parameter schema for registry
- Return value specifics
- Integration with existing code

---

# Stage 3: Implementation

Using the architecture from Stage 2:

1. Implement the algorithm function
2. Register it in `src/core/algorithms.py`
3. Write tests in `tests/`
4. Run `PYTHONPATH=. pytest tests/ -v` — all tests must pass

---

# Stage 4: Review

Produce `.spec/features/otsu-thresholding/review.md` containing:

- Implementation vs architecture compliance
- Test coverage assessment
- Any issues found
- Integration verification

---

# Rules

- Follow coding standards from `.spec/steering/coding.md`
- Follow testing strategy from `.spec/steering/testing.md`
- Do not modify existing algorithms
- Do not modify Flask routes
- Keep implementation in `src/core/contours/`
