# Discovery: Otsu Adaptive Thresholding

## Relevant Existing Code

- `src/core/contours/threshold.py` — Direct template. Same pattern: threshold → findContours → drawContours → return AnalysisResult. The new algorithm follows the identical structure but replaces fixed threshold with Otsu's method.
- `src/core/preprocessing/image.py` — `to_grayscale()` used for BGR→gray conversion.
- `src/core/types.py` — `AnalysisResult` dataclass for return type.
- `src/core/exceptions.py` — `InvalidImageError` for input validation.

## What Will Be Affected

- **New file**: `src/core/contours/otsu.py` — the algorithm implementation
- **Modified file**: `src/core/algorithms.py` — add registration entry
- **New file**: `tests/test_contours.py` — add test class (file already exists, append)

No other files need changes. Routes, templates, and JS remain untouched.

## New Dependencies

None. OpenCV's `cv2.threshold` with `cv2.THRESH_BINARY + cv2.THRESH_OTSU` flag handles everything. Already available.

## Edge Cases and Constraints

- **Uniform images**: Otsu's method is undefined on images with zero variance (all same value). OpenCV returns threshold=0 in this case, which means all pixels pass — resulting in one large contour or none. Should handle gracefully.
- **Bimodal assumption**: Otsu assumes a bimodal histogram. On images that aren't bimodal, it still returns a threshold but it may not be meaningful. This is acceptable — document it.
- **No user threshold parameter**: The point of Otsu is automatic selection. The only parameter needed is contour retrieval mode (optionally). Keep it simple with no parameters for the initial implementation.

## Historic Code Reference

- `historic-code/src/threshold_contours.py` — uses fixed threshold. Otsu is the natural evolution of this approach.
