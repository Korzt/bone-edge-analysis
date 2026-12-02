"""Register all algorithms with the global registry.

Import this module to populate the registry with all available algorithms.
"""

from src.core.contours.canny import canny_contours
from src.core.contours.otsu import otsu_contours
from src.core.contours.threshold import threshold_contours
from src.core.edge_detection.canny import canny_edges
from src.core.edge_detection.kirsch import kirsch_edges
from src.core.edge_detection.laplacian import laplacian_edges
from src.core.edge_detection.sobel import sobel_edges
from src.core.measurement.distance import measure_distance
from src.core.registry import register
from src.core.segmentation.active_contour import active_contour_segmentation
from src.core.shapes.circles import detect_circles
from src.core.types import AlgorithmParam


def register_all() -> None:
    """Register all algorithms with the global registry.

    Safe to call multiple times — skips if already registered.
    """
    from src.core.registry import _registry

    if _registry:
        return  # Already registered

    register(
        identifier="canny_edge",
        display_name="Canny Edge Detection",
        category="edge_detection",
        description="Detect edges using Canny algorithm with double threshold hysteresis.",
        parameters=[
            AlgorithmParam(
                name="threshold1",
                param_type="float",
                default=100.0,
                min_value=0.0,
                max_value=500.0,
                description="Lower threshold for hysteresis.",
            ),
            AlgorithmParam(
                name="threshold2",
                param_type="float",
                default=200.0,
                min_value=0.0,
                max_value=500.0,
                description="Upper threshold for hysteresis.",
            ),
        ],
        callable=canny_edges,
    )

    register(
        identifier="sobel_edge",
        display_name="Sobel Edge Detection",
        category="edge_detection",
        description="Detect edges using Sobel gradient operator.",
        parameters=[
            AlgorithmParam(
                name="kernel_size",
                param_type="int",
                default=5,
                min_value=1,
                max_value=7,
                description="Sobel kernel size (1, 3, 5, or 7).",
            ),
            AlgorithmParam(
                name="direction",
                param_type="choice",
                default="both",
                choices=["x", "y", "both"],
                description="Gradient direction.",
            ),
        ],
        callable=sobel_edges,
    )

    register(
        identifier="laplacian_edge",
        display_name="Laplacian Edge Detection",
        category="edge_detection",
        description="Detect edges using Laplacian second-order derivative.",
        parameters=[
            AlgorithmParam(
                name="kernel_size",
                param_type="int",
                default=3,
                min_value=1,
                max_value=7,
                description="Laplacian kernel size (1, 3, 5, or 7).",
            ),
        ],
        callable=laplacian_edges,
    )

    register(
        identifier="kirsch_edge",
        display_name="Kirsch Compass Edge Detection",
        category="edge_detection",
        description="Detect edges using 8 directional Kirsch compass kernels.",
        parameters=[],
        callable=kirsch_edges,
    )

    register(
        identifier="threshold_contours",
        display_name="Threshold Contours",
        category="contours",
        description="Find contours using binary thresholding.",
        parameters=[
            AlgorithmParam(
                name="threshold_value",
                param_type="int",
                default=127,
                min_value=0,
                max_value=255,
                description="Binary threshold value.",
            ),
        ],
        callable=threshold_contours,
    )

    register(
        identifier="canny_contours",
        display_name="Canny Contours",
        category="contours",
        description="Find external contours using Canny edge detection.",
        parameters=[
            AlgorithmParam(
                name="threshold1",
                param_type="float",
                default=35.0,
                min_value=0.0,
                max_value=500.0,
                description="Canny lower threshold.",
            ),
            AlgorithmParam(
                name="threshold2",
                param_type="float",
                default=75.0,
                min_value=0.0,
                max_value=500.0,
                description="Canny upper threshold.",
            ),
        ],
        callable=canny_contours,
    )

    register(
        identifier="otsu_contours",
        display_name="Otsu Adaptive Contours",
        category="contours",
        description="Find contours using Otsu's automatic threshold selection.",
        parameters=[],
        callable=otsu_contours,
    )

    register(
        identifier="hough_circles",
        display_name="Hough Circle Detection",
        category="shapes",
        description="Detect circles using the Hough Circle Transform.",
        parameters=[
            AlgorithmParam(
                name="param1",
                param_type="float",
                default=50.0,
                min_value=10.0,
                max_value=300.0,
                description="Canny upper threshold for internal edge detection.",
            ),
            AlgorithmParam(
                name="param2",
                param_type="float",
                default=30.0,
                min_value=10.0,
                max_value=100.0,
                description="Accumulator threshold (lower = more circles detected).",
            ),
            AlgorithmParam(
                name="min_radius",
                param_type="int",
                default=1,
                min_value=0,
                max_value=500,
                description="Minimum circle radius in pixels.",
            ),
            AlgorithmParam(
                name="max_radius",
                param_type="int",
                default=100,
                min_value=1,
                max_value=1000,
                description="Maximum circle radius in pixels.",
            ),
        ],
        callable=detect_circles,
    )

    register(
        identifier="active_contour",
        display_name="Active Contour (Snake)",
        category="segmentation",
        description="Segment boundaries using energy-minimising active contour model.",
        parameters=[
            AlgorithmParam(
                name="alpha",
                param_type="float",
                default=0.015,
                min_value=0.0,
                max_value=1.0,
                description="Continuity weight (higher = smoother).",
            ),
            AlgorithmParam(
                name="beta",
                param_type="float",
                default=10.0,
                min_value=0.0,
                max_value=100.0,
                description="Curvature weight (higher = fewer corners).",
            ),
            AlgorithmParam(
                name="gamma",
                param_type="float",
                default=0.001,
                min_value=0.0,
                max_value=0.1,
                description="Time step (higher = faster but less stable).",
            ),
            AlgorithmParam(
                name="initial_radius",
                param_type="int",
                default=100,
                min_value=10,
                max_value=500,
                description="Radius of initial circular contour in pixels.",
            ),
        ],
        callable=active_contour_segmentation,
    )

    register(
        identifier="distance_measurement",
        display_name="Distance Measurement",
        category="measurement",
        description="Measure distances between points or from point to line.",
        parameters=[
            AlgorithmParam(
                name="point1",
                param_type="choice",
                default="100,100",
                description="First point as x,y coordinates.",
            ),
            AlgorithmParam(
                name="point2",
                param_type="choice",
                default="200,200",
                description="Second point as x,y coordinates.",
            ),
            AlgorithmParam(
                name="mode",
                param_type="choice",
                default="point_to_point",
                choices=["point_to_point", "point_to_line"],
                description="Measurement mode.",
            ),
        ],
        callable=_distance_wrapper,
    )


def _distance_wrapper(
    image, point1="100,100", point2="200,200", mode="point_to_point", **kwargs
):
    """Wrapper to handle string coordinate parameters from the web interface."""
    p1 = tuple(int(x.strip()) for x in str(point1).split(","))
    p2 = tuple(int(x.strip()) for x in str(point2).split(","))

    # Clamp points to image bounds
    h, w = image.shape[:2]
    p1 = (min(max(p1[0], 0), w - 1), min(max(p1[1], 0), h - 1))
    p2 = (min(max(p2[0], 0), w - 1), min(max(p2[1], 0), h - 1))

    return measure_distance(image, p1, p2, mode=mode)
