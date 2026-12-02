"""Service layer - orchestrates algorithm execution and result encoding."""

import time
from typing import Any

from src.config import Config
from src.core.exceptions import (
    AlgorithmError,
    InvalidImageError,
    InvalidParameterError,
)
from src.core.preprocessing.image import (
    decode_image,
    encode_image_to_base64,
    resize_if_needed,
)
from src.core.registry import get_algorithm, list_algorithms
from src.core.types import AlgorithmParam


def process_image(image_bytes: bytes, algorithm_id: str, parameters: dict) -> dict:
    """Process uploaded image with specified algorithm.

    Args:
        image_bytes: Raw uploaded file bytes.
        algorithm_id: Registered algorithm identifier.
        parameters: Dict of parameter name → value.

    Returns:
        JSON-serialisable dict with image_base64, measurements, metadata.

    Raises:
        InvalidImageError: If image cannot be decoded.
        AlgorithmNotFoundError: If algorithm_id not registered.
        InvalidParameterError: If parameters fail validation.
        AlgorithmError: If algorithm execution fails.
    """
    # Decode image
    image = decode_image(image_bytes)
    image = resize_if_needed(image, Config.MAX_IMAGE_DIMENSION)

    # Look up algorithm
    algo = get_algorithm(algorithm_id)

    # Validate and coerce parameters
    validated_params = validate_parameters(algorithm_id, parameters)

    # Execute algorithm
    start = time.time()
    try:
        result = algo.callable(image, **validated_params)
    except (InvalidImageError, InvalidParameterError):
        raise
    except Exception as e:
        raise AlgorithmError(f"Algorithm '{algorithm_id}' failed: {e}") from e

    duration_ms = str(int((time.time() - start) * 1000))
    result.metadata["duration_ms"] = duration_ms

    # Encode result
    image_base64 = encode_image_to_base64(result.output_image)

    return {
        "image_base64": image_base64,
        "measurements": result.measurements,
        "metadata": result.metadata,
    }


def get_available_algorithms() -> list[dict]:
    """Return algorithm list with parameter schemas, JSON-serialisable.

    Returns:
        List of dicts with identifier, display_name, category, description, parameters.
    """
    algorithms = list_algorithms()
    result = []
    for algo in algorithms:
        result.append(
            {
                "identifier": algo.identifier,
                "display_name": algo.display_name,
                "category": algo.category,
                "description": algo.description,
                "parameters": [
                    {
                        "name": p.name,
                        "param_type": p.param_type,
                        "default": p.default,
                        "min_value": p.min_value,
                        "max_value": p.max_value,
                        "choices": p.choices,
                        "description": p.description,
                    }
                    for p in algo.parameters
                ],
            }
        )
    return result


def validate_parameters(algorithm_id: str, parameters: dict) -> dict:
    """Validate and coerce parameters against algorithm schema.

    Args:
        algorithm_id: Registered algorithm identifier.
        parameters: Raw parameter dict.

    Returns:
        Validated and coerced parameter dict.

    Raises:
        AlgorithmNotFoundError: If algorithm_id not registered.
        InvalidParameterError: If any parameter fails validation.
    """
    algo = get_algorithm(algorithm_id)
    schema = {p.name: p for p in algo.parameters}
    validated: dict[str, Any] = {}

    for param_def in algo.parameters:
        name = param_def.name
        if name in parameters:
            value = _coerce_value(param_def, parameters[name])
        else:
            value = param_def.default

        _validate_value(param_def, value)
        validated[name] = value

    # Check for unknown parameters
    unknown = set(parameters.keys()) - set(schema.keys())
    if unknown:
        raise InvalidParameterError(
            f"Unknown parameters: {sorted(unknown)}. "
            f"Valid parameters: {sorted(schema.keys())}."
        )

    return validated


def _coerce_value(param: AlgorithmParam, value: Any) -> Any:
    """Coerce a parameter value to the correct type."""
    try:
        if param.param_type == "int":
            return int(value)
        elif param.param_type == "float":
            return float(value)
        elif param.param_type == "bool":
            if isinstance(value, str):
                return value.lower() in ("true", "1", "yes")
            return bool(value)
        elif param.param_type == "choice":
            return str(value)
        else:
            return value
    except (ValueError, TypeError) as e:
        raise InvalidParameterError(
            f"Cannot convert parameter '{param.name}' value '{value}' "
            f"to type '{param.param_type}': {e}"
        )


def _validate_value(param: AlgorithmParam, value: Any) -> None:
    """Validate a parameter value against its schema."""
    if param.param_type in ("int", "float"):
        if param.min_value is not None and value < param.min_value:
            raise InvalidParameterError(
                f"Parameter '{param.name}' value {value} is below minimum {param.min_value}."
            )
        if param.max_value is not None and value > param.max_value:
            raise InvalidParameterError(
                f"Parameter '{param.name}' value {value} is above maximum {param.max_value}."
            )
    elif param.param_type == "choice" and param.choices and value not in param.choices:
        raise InvalidParameterError(
            f"Parameter '{param.name}' value '{value}' not in allowed choices: {param.choices}."
        )
