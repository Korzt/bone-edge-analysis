"""API routes for image processing and algorithm discovery."""

import json
import logging

from flask import Blueprint, jsonify, request

from src.config import Config
from src.core.exceptions import (
    AlgorithmError,
    AlgorithmNotFoundError,
    InvalidImageError,
    InvalidParameterError,
)
from src.service.processing import get_available_algorithms, process_image

api_bp = Blueprint("api", __name__, url_prefix="/api")
logger = logging.getLogger("bone_edge")


@api_bp.route("/algorithms", methods=["GET"])
def list_algorithms():
    """Return list of available algorithms with parameter schemas."""
    algorithms = get_available_algorithms()
    return jsonify(algorithms)


@api_bp.route("/process", methods=["POST"])
def process():
    """Process uploaded image with specified algorithm."""
    # Validate image presence
    if "image" not in request.files:
        return jsonify({"error": "No image provided.", "code": "INVALID_IMAGE"}), 400

    file = request.files["image"]
    if not file.filename:
        return jsonify({"error": "No image selected.", "code": "INVALID_IMAGE"}), 400

    # Validate extension
    extension = file.filename.rsplit(".", 1)[-1].lower() if "." in file.filename else ""
    if extension not in Config.ALLOWED_EXTENSIONS:
        return jsonify(
            {
                "error": f"Unsupported format '.{extension}'. Use PNG or JPEG.",
                "code": "INVALID_IMAGE",
            }
        ), 400

    # Validate algorithm parameter
    algorithm_id = request.form.get("algorithm", "").strip()
    if not algorithm_id:
        return jsonify(
            {
                "error": "No algorithm specified.",
                "code": "ALGORITHM_NOT_FOUND",
            }
        ), 400

    # Parse parameters
    params_str = request.form.get("parameters", "{}")
    try:
        parameters = json.loads(params_str)
    except json.JSONDecodeError:
        return jsonify(
            {
                "error": "Invalid parameters JSON.",
                "code": "INVALID_PARAMETERS",
            }
        ), 400

    # Read image bytes
    image_bytes = file.read()

    # Process
    try:
        result = process_image(image_bytes, algorithm_id, parameters)
        return jsonify(result)
    except InvalidImageError as e:
        return jsonify({"error": str(e), "code": "INVALID_IMAGE"}), 400
    except AlgorithmNotFoundError as e:
        return jsonify({"error": str(e), "code": "ALGORITHM_NOT_FOUND"}), 400
    except InvalidParameterError as e:
        return jsonify({"error": str(e), "code": "INVALID_PARAMETERS"}), 400
    except AlgorithmError as e:
        return jsonify({"error": str(e), "code": "ALGORITHM_FAILED"}), 422
    except Exception:
        logger.exception(
            "Unhandled error",
            extra={"request_id": getattr(request, "request_id", "unknown")},
        )
        return jsonify(
            {
                "error": "Internal server error.",
                "code": "INTERNAL_ERROR",
            }
        ), 500


@api_bp.route("/health", methods=["GET"])
def health():
    """Health check endpoint."""
    return jsonify({"status": "ok"})
