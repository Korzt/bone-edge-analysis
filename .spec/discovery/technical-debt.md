# Technical Debt

## Structural

### Script-based architecture

- Each experiment is a standalone script with no shared infrastructure
- No package structure (`__init__.py`, `setup.py`, or `pyproject.toml`)
- No importable modules — tests rely on `sys.path.insert` hacks
- No separation between library code and application entry points

### Duplicate logic

- Image loading and grayscale conversion duplicated in at least 4 scripts
- Canny edge detection implemented with slight parameter variations in 3 scripts
- Contour finding duplicated in 3 scripts
- Matplotlib visualisation boilerplate repeated in 3 scripts

### Tight coupling

- Algorithm logic coupled to specific image file paths
- Processing coupled to visualisation (most scripts require GUI display)
- No separation of concerns: load → process → display all in one flow

### Lack of reusable components

- No shared utilities module (image I/O, visualisation, preprocessing)
- No common interfaces or protocols for edge detectors
- One script (active_contour_snake.py) has zero function definitions

---

## User Experience

### Command-line-only execution

- Scripts must be run individually with `python script_name.py`
- No argument parsing — all parameters hardcoded
- No help text or usage documentation per script

### No unified workflow

- No way to run multiple algorithms on the same image for comparison
- No pipeline composition (e.g., edge → contour → measurement)
- No batch processing capability

### Difficult discovery of available functionality

- User must read source code to understand what each script does
- No CLI with `--help`, no menu, no manifest of available operations
- README documents structure but not available analyses

---

## Engineering

### Missing package structure

- No `pyproject.toml` or `setup.py`
- No `src/__init__.py` or module hierarchy
- Cannot `pip install -e .` for development
- Cannot distribute as a package

### Missing interfaces

- No abstract base class or protocol for edge detectors
- No common return types (some return numpy arrays, some tuples, some yield generators)
- No consistent parameter conventions across similar functions

### Missing configuration approach

- All parameters hardcoded in source
- No config files, environment variables, or argument parsing
- Changing parameters requires editing source code

### Missing documentation

- No docstrings on most functions (exception: `point_to_line_distance`)
- No API documentation
- No algorithm documentation (what parameters mean, expected ranges)
- No usage examples beyond `__main__` blocks

### Dependency management

- `requirements.txt` has no version pinning
- No separation between runtime and development dependencies
- No virtual environment tooling (no `pyproject.toml` extras, no `requirements-dev.txt`)

---

## Testing

### Missing automated validation

- Historic tests exist but are not connected to the new project structure
- The new `test/` directory has only a placeholder test
- No tests validate end-to-end workflows
- No tests for the active contour snake (no functions to test)

### Lack of image regression testing

- No reference output images to compare against
- No perceptual or pixel-level comparison tools
- No way to detect if algorithm changes alter output quality

### Lack of algorithm benchmarks

- No performance benchmarks (execution time, memory usage)
- No accuracy benchmarks (comparison against ground truth)
- No quantitative evaluation metrics (precision, recall, F1 for edge detection)

---

## Performance

### No optimisation awareness

- No profiling has been performed
- `manual_hough_circle.py` uses brute-force accumulation (potentially slow on large images)
- No caching of intermediate results
- No consideration of image size limits

### GUI blocking

- All scripts block on `cv2.waitKey(0)` or `plt.show()`
- No headless mode for batch processing or CI
- Cannot be used in server environments without display
