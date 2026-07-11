# Docker

## Dockerfile

```dockerfile
# === Build stage ===
FROM python:3.12-slim AS builder

WORKDIR /app

# Install system dependencies required by OpenCV
RUN apt-get update && \
    apt-get install -y --no-install-recommends \
        libglib2.0-0 \
        libsm6 \
        libxext6 \
        libxrender-dev \
    && rm -rf /var/lib/apt/lists/*

# Install Python dependencies
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# === Runtime stage ===
FROM python:3.12-slim

WORKDIR /app

# Install runtime system dependencies
RUN apt-get update && \
    apt-get install -y --no-install-recommends \
        libglib2.0-0 \
        libsm6 \
        libxext6 \
        libxrender-dev \
    && rm -rf /var/lib/apt/lists/*

# Create non-root user
RUN useradd --create-home --shell /bin/bash appuser

# Copy installed packages from builder
COPY --from=builder /usr/local/lib/python3.12/site-packages /usr/local/lib/python3.12/site-packages
COPY --from=builder /usr/local/bin /usr/local/bin

# Copy application code
COPY src/ ./src/
COPY pyproject.toml .

# Switch to non-root user
USER appuser

# Expose port
EXPOSE 5000

# Health check
HEALTHCHECK --interval=30s --timeout=5s --start-period=10s --retries=3 \
    CMD python -c "import urllib.request; urllib.request.urlopen('http://localhost:5000/health')" || exit 1

# Entry point: gunicorn
CMD ["gunicorn", "--bind", "0.0.0.0:5000", "--workers", "2", "--timeout", "30", "src.web.app:create_app()"]
```

### Decisions

- **Base image**: `python:3.12-slim` — small footprint, sufficient for OpenCV headless
- **Multi-stage build**: Keeps builder dependencies out of runtime (pip, build tools)
- **System packages**: Minimal set required by opencv-python-headless
- **Non-root user**: Security best practice; `appuser` owns no system files
- **Workers**: 2 workers — image processing is CPU-bound, more workers than cores adds overhead
- **Timeout**: 30 seconds — matches the design constraint for algorithm execution
- **Health check**: Uses Python urllib (no curl needed, keeps image smaller)

---

## Docker Compose

```yaml
version: "3.9"

services:
  app:
    build: .
    ports:
      - "5000:5000"
    environment:
      - FLASK_ENV=development
      - LOG_LEVEL=DEBUG
      - UPLOAD_MAX_SIZE=10485760
    volumes:
      - ./src:/app/src:ro
    healthcheck:
      test: ["CMD", "python", "-c", "import urllib.request; urllib.request.urlopen('http://localhost:5000/health')"]
      interval: 30s
      timeout: 5s
      retries: 3
      start_period: 10s

  app-prod:
    build: .
    ports:
      - "5000:5000"
    environment:
      - FLASK_ENV=production
      - LOG_LEVEL=INFO
      - UPLOAD_MAX_SIZE=10485760
    profiles:
      - production
    healthcheck:
      test: ["CMD", "python", "-c", "import urllib.request; urllib.request.urlopen('http://localhost:5000/health')"]
      interval: 30s
      timeout: 5s
      retries: 3
      start_period: 10s
```

### Development Service (`app`)

- Source code mounted read-only — enables rapid iteration without rebuild
- `FLASK_ENV=development` for debug logging
- gunicorn `--reload` flag added via compose command override if needed:
  ```yaml
  command: gunicorn --bind 0.0.0.0:5000 --workers 1 --reload --timeout 30 "src.web.app:create_app()"
  ```

### Production Service (`app-prod`)

- No volume mounts — code baked into image
- `FLASK_ENV=production`
- Activated with: `docker compose --profile production up`

---

## .dockerignore

```
.git
.github
.spec
historic-code
prompts
initiatives
test
tests
__pycache__
*.pyc
*.pyo
.pytest_cache
.mypy_cache
.ruff_cache
*.egg-info
dist
build
.env
*.md
!requirements.txt
```

### Rationale

- **historic-code/**: Large resource images (>2 MB), not needed in container
- **test/tests/**: Not needed in production image (run separately)
- **.spec/prompts/initiatives/**: Documentation only
- **.git/**: Version history not needed in runtime
- **__pycache__/**: Regenerated at runtime

---

## Image Size Considerations

| Strategy | Impact |
|----------|--------|
| `python:3.12-slim` instead of `python:3.12` | ~700 MB → ~150 MB base |
| `opencv-python-headless` instead of `opencv-python` | Avoids Qt/GTK libraries (~200 MB saved) |
| Multi-stage build | Excludes pip cache and build tools from runtime |
| `--no-install-recommends` | Installs only required apt packages |
| `rm -rf /var/lib/apt/lists/*` | Removes apt cache after install |
| `.dockerignore` | Excludes ~3 MB of historic resources from build context |

Expected final image size: **~400-500 MB** (dominated by numpy + OpenCV + scikit-image).

---

## Development Workflow

### Build

```bash
docker compose build
```

### Run locally

```bash
docker compose up
# Application at http://localhost:5000
```

### Run with live reload (development)

```bash
docker compose up
# Source mounted as volume — edit src/ and gunicorn reloads
```

### Run tests in container

```bash
docker compose run --rm app pytest tests/ -v
```

### Rebuild after dependency changes

```bash
docker compose build --no-cache
```

### View logs

```bash
docker compose logs -f app
```

---

## Production Considerations

### WSGI Server

- **gunicorn** with 2 workers (CPU-bound workload)
- `--timeout 30` — kills workers that exceed algorithm time limit
- `--access-logfile -` — access logs to stdout
- No need for async workers (synchronous processing is appropriate)

### Request Limits

- **Upload size**: Enforced at Flask level via `MAX_CONTENT_LENGTH = 10 * 1024 * 1024`
- **gunicorn timeout**: 30 seconds per request
- **No nginx** in initial deployment (single container); add if traffic requires it

### Stateless Design

- No server-side session storage
- No uploaded file persistence (processed in-memory, discarded after response)
- Any container instance can handle any request (horizontally scalable if needed)

### Logging

- Python `logging` module configured at app startup
- Format: JSON (structured, machine-parseable)
- Output: stdout (Docker captures and routes to log driver)
- Fields per log entry:
  - `timestamp` (ISO 8601)
  - `level` (INFO, WARNING, ERROR)
  - `message`
  - `request_id` (UUID, generated per request)
  - `duration_ms` (for algorithm execution logs)
- Log events:
  - Request received (INFO): method, path, content_length
  - Algorithm started (INFO): algorithm_id, image dimensions
  - Algorithm completed (INFO): algorithm_id, duration_ms
  - Error (ERROR): exception type, message, request_id

### Temporary File Cleanup

Not applicable — no temporary files are created. All processing is in-memory. If future features require temp storage (e.g., large batch processing), use Python's `tempfile` with context managers for automatic cleanup.

### Security

- Non-root container user
- No secrets in image (configuration via environment variables)
- Read-only filesystem compatible (no writes to container filesystem)
- File type validation (not just extension — cv2.imdecode returns None for invalid images)
