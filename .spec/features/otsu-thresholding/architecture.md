# Architecture: Otsu Adaptive Thresholding

## File Location

`src/core/contours/otsu.py`

## Function Signature

```python
def otsu_contours(
    image: np.ndarray,
    draw_colour: tuple[int, int, int] = (0, 255, 0),
) -> AnalysisResult:
    """Find and draw contours using Otsu's adaptive thresholding.

    Automatically determines the optimal binary threshold using Otsu's method,
    then finds and draws all contours.

    Args:
        image: Input image (H x W or H x W x 3, uint8).
            Colour images are converted to grayscale for thresholding.
            Contours are drawn on the colour version.
        draw_colour: BGR colour for drawn contours.

    Returns:
        AnalysisResult where:
            output_image: BGR image with contours drawn (H x W x 3, uint8).
            measurements: {
                "contour_count": float,
                "otsu_threshold": float (the auto-selected threshold value),
            }.
            metadata: {"algorithm": "otsu_contours"}.

    Raises:
        InvalidImageError: If image is not uint8 or has invalid dimensions.
    """
```

## Parameter Schema for Registry

```python
AlgorithmParam(
    # No parameters — Otsu is fully automatic
)
```

Registration with empty parameters list. The algorithm's value is that it needs no tuning.

## Return Value Specifics

- `measurements["contour_count"]` — number of contours found (float)
- `measurements["otsu_threshold"]` — the threshold value Otsu selected (float, 0-255)
- `metadata["algorithm"]` — `"otsu_contours"`

The `otsu_threshold` measurement is informational — tells the user what threshold the algorithm chose.

## Integration

- Imports: `to_grayscale` from preprocessing, `AnalysisResult` from types, `InvalidImageError` from exceptions
- Pattern: identical to `threshold_contours` but uses `cv2.THRESH_BINARY + cv2.THRESH_OTSU`
- Registration: add to `src/core/algorithms.py` after `threshold_contours` entry
