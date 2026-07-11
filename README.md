# Bone Edge Analysis

Web application for computer vision analysis of bone X-ray images. Upload an image, select an algorithm, adjust parameters, and view results — all in the browser.

## Algorithms

| Category | Algorithms |
|----------|-----------|
| Edge Detection | Canny, Sobel, Laplacian, Kirsch |
| Contours | Threshold-based, Canny-based |
| Shapes | Hough Circle Detection |
| Segmentation | Active Contour (Snake) |
| Measurement | Point-to-point distance, Point-to-line distance |

## Quick Start

### Run locally

```bash
pip install -r requirements.txt
PYTHONPATH=. python3 -m flask --app src.web.app run --port 5000
```

Open http://localhost:5000

### Run with Docker

```bash
docker compose build
docker compose up
```

Open http://localhost:5000

## Project Structure

```
├── src/
│   ├── core/                    # Pure algorithm functions (no web dependency)
│   │   ├── edge_detection/      # Canny, Sobel, Laplacian, Kirsch
│   │   ├── contours/            # Threshold, Canny contour detection
│   │   ├── shapes/              # Hough Circle Transform
│   │   ├── segmentation/        # Active contour (snake)
│   │   ├── measurement/         # Distance calculations
│   │   ├── preprocessing/       # Image decode, resize, blur, encode
│   │   ├── registry.py          # Algorithm registry (discovery + dispatch)
│   │   ├── types.py             # Shared dataclasses
│   │   └── exceptions.py        # Custom exceptions
│   ├── service/                 # Orchestration layer
│   │   └── processing.py       # Bridges web requests to algorithms
│   └── web/                     # Flask web layer
│       ├── app.py               # App factory
│       ├── routes/              # API and page routes
│       ├── templates/           # HTML
│       └── static/              # CSS, JS
├── tests/                       # 117 tests (pytest)
├── historic-code/               # Original experiments (reference only)
├── .spec/                       # Architecture docs, discovery, review
├── prompts/                     # Structured AI prompts for development
├── Dockerfile
├── docker-compose.yml
└── requirements.txt
```

## Tests

```bash
PYTHONPATH=. pytest tests/ -v
```

## Adding a New Algorithm

1. Create your function in the appropriate `src/core/` module
2. Return an `AnalysisResult` (output image + measurements + metadata)
3. Register it in `src/core/algorithms.py` with parameter schema
4. Done — the UI auto-generates controls from the registry

No route changes, no template changes needed.

## Architecture

```
Browser (HTML/JS)  →  Flask routes (thin)  →  Service layer  →  Core algorithms
```

- Core modules are pure functions with no web dependency
- Service layer handles image decoding, parameter validation, result encoding
- Flask routes only validate HTTP requests and format responses
- Algorithm registry enables dynamic UI without hardcoding

## Tech Stack

- Python 3.12
- Flask (web framework)
- OpenCV (headless, image processing)
- scikit-image (active contour segmentation)
- numpy (array operations)
- gunicorn (production WSGI server)
- Docker (deployment)
- pytest (testing)
