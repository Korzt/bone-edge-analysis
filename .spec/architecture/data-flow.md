# Data Flow

## End-to-End Request Flow

### 1. Algorithm Discovery (Page Load)

```
Browser: GET /
    ↓
Flask (pages.py): Serves index.html template
    ↓
Browser: Page loads, JS executes GET /api/algorithms
    ↓
Flask (api.py): Calls service.processing.get_available_algorithms()
    ↓
Service: Reads registry, serialises AlgorithmInfo → list[dict]
    ↓
Flask: Returns JSON response (200)
    ↓
Browser (JS): Renders algorithm selector grouped by category
    ↓
Browser (JS): When algorithm selected, renders parameter controls from schema
```

**Input**: None
**Output**: JSON array of algorithm descriptors with parameter schemas
**Responsible modules**: web/routes/api.py → service/processing.py → core/registry.py

---

### 2. Image Analysis (User Submits)

```
Browser: User has uploaded image + selected algorithm + set parameters
    ↓
Browser (JS): POST /api/process (multipart/form-data)
    Fields: image (file), algorithm (string), parameters (JSON string)
    ↓
Flask (api.py): Validates request structure
    - Checks image file present
    - Checks file size <= 10 MB (from Config.UPLOAD_MAX_SIZE)
    - Checks file extension in allowed set
    - Returns 400/413 on failure
    ↓
Flask (api.py): Reads file bytes, extracts algorithm ID and parameters
    ↓
Flask (api.py): Calls service.processing.process_image(image_bytes, algorithm_id, parameters)
    ↓
Service (processing.py): decode step
    - Calls core.preprocessing.decode_image(image_bytes) → np.ndarray (BGR, uint8)
    - Calls core.preprocessing.resize_if_needed(image, max_dimension=4096) → np.ndarray
    - Raises InvalidImageError on failure
    ↓
Service (processing.py): validation step
    - Calls validate_parameters(algorithm_id, parameters) → validated dict
    - Looks up algorithm in registry
    - Raises AlgorithmNotFoundError or InvalidParameterError on failure
    ↓
Service (processing.py): execution step
    - Calls algorithm.callable(image, **validated_params) → AnalysisResult
    - Records start/end time, adds duration_ms to metadata
    - Raises AlgorithmError on failure
    ↓
Service (processing.py): encoding step
    - Calls core.preprocessing.encode_image_to_base64(result.output_image) → str
    - Constructs response dict: {image_base64, measurements, metadata}
    ↓
Flask (api.py): Returns JSON response (200)
    ↓
Browser (JS): Receives JSON, renders result
    - Displays annotated image (from base64)
    - Displays measurements table
    - Shows metadata (algorithm name, duration)
```

---

## Data Formats at Each Stage

### Browser → Flask

```
Content-Type: multipart/form-data
Fields:
  image: binary file (PNG or JPEG, max 10 MB)
  algorithm: string (e.g., "canny_edge")
  parameters: string (JSON-encoded dict, e.g., '{"threshold1": 100, "threshold2": 200}')
```

### Flask → Service

```python
image_bytes: bytes          # Raw file content
algorithm_id: str           # "canny_edge"
parameters: dict            # {"threshold1": 100, "threshold2": 200}
```

### Service → Core (decode)

```python
# Input to decode_image:
image_bytes: bytes

# Output:
image: np.ndarray           # Shape: (H, W, 3), dtype: uint8, colour space: BGR
```

### Service → Core (algorithm execution)

```python
# Input to algorithm callable:
image: np.ndarray           # (H, W, 3) or (H, W), uint8 — depends on algorithm
**params: dict              # Validated parameters matching schema

# Output:
result: AnalysisResult
  .output_image: np.ndarray # (H, W) or (H, W, 3), uint8
  .measurements: dict       # {"edge_pixel_count": 1523.0}
  .metadata: dict           # {"algorithm": "canny_edge", "duration_ms": "45"}
```

### Service → Flask

```python
response: dict = {
    "image_base64": str,             # PNG encoded as base64 (no data URI prefix)
    "measurements": {"key": float},  # Numeric measurements
    "metadata": {"key": "value"},    # Execution metadata
}
```

### Flask → Browser

```json
{
    "image_base64": "iVBORw0KGgo...",
    "measurements": {
        "edge_pixel_count": 1523.0
    },
    "metadata": {
        "algorithm": "canny_edge",
        "duration_ms": "45"
    }
}
```

---

## Image Handling Strategy

### Upload Handling

- Images are read into memory as `bytes` — never written to disk
- File size validated before reading full content (Flask `request.content_length`)
- After reading, file stream is discarded (no temp files)

### Processing

- All processing operates on numpy arrays in memory
- Intermediate results (grayscale conversion, blur) are transient
- Only the final `AnalysisResult.output_image` is retained

### Result Delivery

- Result image encoded to PNG bytes, then base64 string
- Sent inline in JSON response — no server-side file storage
- Browser renders from base64 using `<img src="data:image/png;base64,...">`

---

## Parameter Flow

```
Frontend (JS):
  - User adjusts slider/input → updates local state
  - On submit: JSON.stringify(parameters) → included in form data

Flask (api.py):
  - Extracts "parameters" field from form
  - json.loads() → dict (raw, may have string values)

Service (processing.py):
  - validate_parameters() coerces types (e.g., "100" → 100)
  - Applies defaults for missing parameters
  - Validates ranges against schema

Core (algorithm):
  - Receives validated, correctly-typed keyword arguments
```

---

## Error Handling Flow

| Layer | Error Type | Action |
|-------|-----------|--------|
| Flask | Missing image field | Return 400 `{"error": "No image provided", "code": "INVALID_IMAGE"}` |
| Flask | File too large | Return 413 `{"error": "Image exceeds 10 MB limit", "code": "IMAGE_TOO_LARGE"}` |
| Flask | Invalid extension | Return 400 `{"error": "Unsupported format. Use PNG or JPEG", "code": "INVALID_IMAGE"}` |
| Service | InvalidImageError | Return 400 `{"error": message, "code": "INVALID_IMAGE"}` |
| Service | AlgorithmNotFoundError | Return 400 `{"error": message, "code": "ALGORITHM_NOT_FOUND"}` |
| Service | InvalidParameterError | Return 400 `{"error": message, "code": "INVALID_PARAMETERS"}` |
| Service | AlgorithmError | Return 422 `{"error": message, "code": "ALGORITHM_FAILED"}` |
| Any | Unhandled exception | Log traceback, return 500 `{"error": "Internal server error", "code": "INTERNAL_ERROR"}` |

Flask routes catch service-layer exceptions and map them to HTTP responses. Stack traces are logged server-side but never returned to the client.
