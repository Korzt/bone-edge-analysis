"""Flask application factory."""

import json
import logging
import sys
import uuid

from flask import Flask, request

from src.config import Config


def create_app(config: Config | None = None) -> Flask:
    """Create and configure the Flask application.

    Args:
        config: Optional configuration override.

    Returns:
        Configured Flask application.
    """
    app = Flask(
        __name__,
        template_folder="templates",
        static_folder="static",
    )

    if config is None:
        config = Config()

    app.config["MAX_CONTENT_LENGTH"] = config.UPLOAD_MAX_SIZE

    # Configure logging
    _configure_logging(config)

    # Register algorithms
    from src.core.algorithms import register_all

    register_all()

    # Register blueprints
    from src.web.routes.api import api_bp
    from src.web.routes.pages import pages_bp

    app.register_blueprint(api_bp)
    app.register_blueprint(pages_bp)

    # Request ID middleware
    @app.before_request
    def _add_request_id():
        request.request_id = str(uuid.uuid4())[:8]

    @app.after_request
    def _log_request(response):
        logger = logging.getLogger("bone_edge")
        logger.info(
            "request_complete",
            extra={
                "method": request.method,
                "path": request.path,
                "status": response.status_code,
                "request_id": getattr(request, "request_id", "unknown"),
            },
        )
        return response

    return app


def _configure_logging(config: Config) -> None:
    """Configure structured JSON logging."""
    logger = logging.getLogger("bone_edge")
    logger.setLevel(getattr(logging, config.LOG_LEVEL.upper(), logging.INFO))

    handler = logging.StreamHandler(sys.stdout)

    if config.LOG_FORMAT == "json":
        formatter = _JsonFormatter()
    else:
        formatter = logging.Formatter("%(asctime)s %(levelname)s %(message)s")

    handler.setFormatter(formatter)
    logger.addHandler(handler)


class _JsonFormatter(logging.Formatter):
    """JSON log formatter."""

    def format(self, record: logging.LogRecord) -> str:
        log_data = {
            "timestamp": self.formatTime(record),
            "level": record.levelname,
            "message": record.getMessage(),
        }
        # Add extra fields
        for key in (
            "method",
            "path",
            "status",
            "request_id",
            "algorithm",
            "duration_ms",
        ):
            if hasattr(record, key):
                log_data[key] = getattr(record, key)
        return json.dumps(log_data)
