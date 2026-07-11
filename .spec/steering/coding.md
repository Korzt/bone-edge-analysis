# Coding Standards

## Python Style

- Follow PEP 8 for code formatting
- Use 4 spaces for indentation
- Maximum line length: 100 characters
- Use snake_case for functions, methods, and variables
- Use PascalCase for classes
- Use UPPER_SNAKE_CASE for constants
- Prefer explicit imports over wildcard imports
- Group imports: standard library, third-party, local (separated by blank lines)

## Naming Conventions

- Functions should describe what they do: `detect_circles()`, `compute_distance()`
- Boolean functions should read as questions: `is_grayscale()`, `has_contours()`
- Private implementation details prefixed with underscore: `_accumulate_votes()`
- Module names should be descriptive and concise: `edge_detection`, `measurement`
- Avoid abbreviations except well-known ones (img, params, config)

## Type Hints

- All public functions must have type annotations for parameters and return values
- Use `numpy.ndarray` for image and array parameters (with shape/dtype documented in docstring)
- Use `Optional[]` for parameters that may be None
- Use `tuple[]` for structured return values; prefer dataclasses for complex returns
- Internal/private functions should have type hints where they aid clarity

## Documentation

- All public functions must have docstrings (Google style)
- Docstrings should describe: purpose, parameters, return value, and any exceptions raised
- For image parameters, document expected format (grayscale/colour, dtype, value range)
- Include brief algorithm description for non-obvious implementations
- Module-level docstring for each module describing its purpose

Example:

```python
def detect_edges(image: np.ndarray, threshold: float = 100.0) -> np.ndarray:
    """Detect edges using Canny algorithm.

    Args:
        image: Grayscale input image (H x W, uint8, values 0-255).
        threshold: Lower threshold for hysteresis. Upper is threshold * 2.5.

    Returns:
        Binary edge map (H x W, uint8, values 0 or 255).

    Raises:
        ValueError: If image is not single-channel.
    """
```

## Error Handling

- Validate inputs at public function boundaries
- Raise `ValueError` for invalid parameters (wrong shape, wrong dtype, out-of-range values)
- Raise `TypeError` for wrong argument types only when type hints are insufficient
- Raise `FileNotFoundError` for missing image files (at I/O boundaries)
- Do not catch and silence exceptions in library code
- Use specific exception types, not bare `except:`

## Dependency Management

- Pin exact versions in `requirements.txt` for reproducibility
- Separate runtime dependencies from development dependencies
- Prefer well-established libraries (OpenCV, numpy, scikit-image) over niche alternatives
- Avoid adding new dependencies for functionality that can be implemented in a few lines
- Document why each dependency is needed
