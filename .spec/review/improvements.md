# Improvements

## Performance

- **Image caching**: For repeated algorithm runs on the same image, cache the decoded/resized numpy array in the service layer (per-request, in-memory) to avoid re-decoding.
- **Lazy algorithm import**: Algorithm modules are all imported at startup. For large deployments, lazy registration could reduce startup time.
- **Thumbnail generation**: Return a smaller preview image alongside the full result to speed up initial display.

## Additional Algorithms

- **Adaptive thresholding**: Otsu or adaptive Gaussian thresholding for contours (better than fixed threshold on varied images).
- **Watershed segmentation**: Useful for separating overlapping bone structures.
- **Template matching**: For detecting specific bone landmarks.
- **Angle measurement**: Extend measurement module to compute angles between lines (common in orthopaedic analysis).
- **Region properties**: After segmentation, compute area, perimeter, circularity, eccentricity.

## UX Improvements

- **Click-to-select points**: For distance measurement, allow clicking on the image to set points rather than typing coordinates.
- **Image zoom and pan**: Large X-ray images need zoom capability for detail inspection.
- **Algorithm comparison mode**: Run 2-4 algorithms simultaneously and show results side-by-side.
- **Parameter presets**: Save and load parameter sets for common analysis workflows.
- **Sample images**: Bundle 2-3 small bone X-ray images with the app so users can try it immediately without uploading.
- **Processing indicator**: Show a spinner or progress bar during algorithm execution.
- **Result history**: Keep previous results in the session so users can compare without re-running.

## Test Coverage

- **Active contour unit tests**: Dedicated test file for the segmentation module.
- **Integration tests**: Test full request lifecycle including large images and edge case parameters.
- **Image regression tests**: Store reference outputs for deterministic algorithms (Canny, Sobel, Kirsch) and compare.
- **Load testing**: Verify behaviour under concurrent requests (gunicorn with multiple workers).
- **Coverage reporting**: Add pytest-cov and set threshold at 80%.

## Documentation

- **API documentation**: Generate OpenAPI/Swagger spec from the Flask routes.
- **README update**: Document the new web application, how to run, and Docker instructions.
- **Algorithm guide**: Per-algorithm documentation explaining what it does, when to use it, and parameter guidance.
- **Contributing guide**: How to add a new algorithm (implement function + register).

## Infrastructure

- **CI/CD pipeline**: Update GitHub Actions for the new structure, add Docker build step.
- **Linting**: Add ruff for fast Python linting.
- **Type checking**: Add mypy for static type verification.
- **Pre-commit hooks**: Automate formatting and linting before commits.
- **Multi-architecture Docker**: Build for both amd64 and arm64.
