# Architecture

## Current Direction

The project is transitioning from standalone experimental scripts to a structured, maintainable application with reusable components.

## Code Separation

### Historic research code

```
/historic-code
```

- Preserved as reference only
- Not modified
- Not imported from
- Knowledge source for future implementations

### Application code

```
/src
```

- New maintainable implementation
- Reusable computer vision components
- Stable APIs
- User-facing workflows

### Tests

```
/tests
```

- Validates application behaviour
- Protects future refactoring
- Verifies computer vision algorithms

## Design Principles

### Separation of concerns

- Algorithms should be independent of user interfaces
- Image processing functions should be independently testable
- File loading should be separated from processing logic
- Visualisation should be separate from computation
- Configuration should be separate from implementation

### Independence from experiments

- Experiments should not become production dependencies
- Historic code informs design but does not dictate architecture
- New features should be built around reusable components

### Composability

- Processing steps should be composable into pipelines
- Each function should do one thing well
- Functions should accept and return standard types (numpy arrays, dataclasses)

### Testability

- Core functions should be pure (deterministic, no side effects)
- I/O should happen at boundaries, not in algorithm code
- Functions should work on any image, not just specific files

### Configurability

- Parameters should be explicit function arguments with sensible defaults
- No hardcoded file paths in library code
- Support for configuration files or CLI arguments at the application layer

## Module Boundaries

Proposed future structure (not yet implemented):

```
src/
├── edge_detection/       # Sobel, Canny, Laplacian, Kirsch
├── contours/             # Contour extraction and analysis
├── shapes/               # Circle detection (Hough)
├── segmentation/         # Active contour, region growing
├── measurement/          # Distance, angle, alignment calculations
├── preprocessing/        # Image loading, grayscale, blur, normalisation
├── visualisation/        # Drawing, plotting, annotation (optional dependency)
└── pipeline/             # Composing processing steps
```

Each module should:

- Have a clear public API
- Be independently importable
- Have corresponding tests
- Not depend on visualisation for core functionality
