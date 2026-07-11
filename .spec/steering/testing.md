# Testing Strategy

## Unit Tests

### Scope

- Test individual functions in isolation
- Use synthetic images (generated programmatically) to avoid fixture file dependencies
- Verify correct output shape, dtype, and value ranges
- Verify edge cases (empty images, uniform images, single-pixel images)
- Verify input validation (wrong dtype, wrong dimensions)

### Approach

- One test file per source module
- Use pytest as the test framework
- Use descriptive test names: `test_kirsch_filter_rejects_color_image`
- Keep tests fast (no file I/O, no GUI, no network)
- Parametrise tests where the same assertion applies to multiple inputs

### Example patterns

```python
def test_function_returns_correct_shape():
    input_image = np.zeros((100, 100), dtype=np.uint8)
    result = some_function(input_image)
    assert result.shape == input_image.shape

def test_function_detects_known_feature():
    # Create synthetic image with known properties
    image = create_test_image_with_circle(radius=30)
    result = detect_circles(image)
    assert len(result) == 1
    assert abs(result[0].radius - 30) < 3
```

---

## Integration Tests

### Scope

- Test combinations of processing steps (e.g., preprocess → detect → measure)
- Verify that module outputs are compatible with downstream module inputs
- Test pipeline composition

### Approach

- Use realistic synthetic images or small test fixtures
- Verify end-to-end data flow without GUI
- Test that results are consistent across runs (deterministic)

---

## Image Regression Testing

### Scope

- Verify that algorithm outputs do not change unexpectedly
- Detect visual regressions after refactoring

### Approach

- Store reference output images (small, synthetic) in a test fixtures directory
- Compare current output against reference using pixel difference or structural similarity (SSIM)
- Set tolerance thresholds appropriate for the algorithm (exact match for deterministic, SSIM > 0.99 for others)
- Update reference images explicitly when intentional changes are made

### Considerations

- Keep reference images small to avoid bloating the repository
- Use generated synthetic images where possible (reproducible without storing files)
- Document the conditions under which reference images were generated

---

## Expected Behaviour Validation

### Scope

- Verify that algorithms produce correct results on known inputs
- "Known inputs" = synthetic images with mathematically defined properties

### Examples

- A white circle on black background → Hough circle detection should find centre and radius within tolerance
- A vertical edge → Sobel X should produce strong response; Sobel Y should produce weak response
- A uniform image → any edge detector should return near-zero output
- Two known points → distance function should return exact Euclidean distance

---

## Algorithm Comparison Testing

### Scope

- Compare multiple algorithms on the same input to characterise relative performance
- Not pass/fail tests; informational benchmarks

### Metrics

- Execution time
- Number of features detected
- Spatial accuracy (distance from ground truth)
- False positive / false negative rates (where ground truth is available)

### Approach

- Run comparison tests separately from CI (they may be slow)
- Output results to a report file (not GUI)
- Use consistent test images across comparisons

---

## CI Integration

- All unit tests run on every push and pull request
- Integration tests run on every push and pull request
- Regression tests run on every push and pull request
- Comparison benchmarks run on-demand or on tagged releases
- No GUI dependencies in CI (headless operation only)
- Test execution: `pytest -v`
- Future: add coverage threshold (target 80%+)
- Future: add linting (ruff or flake8)
- Future: add type checking (mypy)
