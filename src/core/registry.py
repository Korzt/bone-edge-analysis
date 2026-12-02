"""Algorithm registry enabling discovery and dispatch."""

import re
from collections.abc import Callable

from src.core.exceptions import AlgorithmNotFoundError
from src.core.types import AlgorithmInfo, AlgorithmParam, AnalysisResult

_registry: dict[str, AlgorithmInfo] = {}

_IDENTIFIER_PATTERN = re.compile(r"^[a-z][a-z0-9_]*$")


def register(
    identifier: str,
    display_name: str,
    category: str,
    description: str,
    parameters: list[AlgorithmParam],
    callable: Callable[..., AnalysisResult],
) -> None:
    """Register an algorithm with the global registry.

    Args:
        identifier: Unique slug (lowercase, underscores). Must not already exist.
        display_name: Human-readable name.
        category: Grouping category.
        description: One-sentence description.
        parameters: Parameter schema list.
        callable: Function to execute.

    Raises:
        ValueError: If identifier is already registered.
        ValueError: If identifier is empty or contains invalid characters.
    """
    if not identifier or not _IDENTIFIER_PATTERN.match(identifier):
        raise ValueError(
            f"Invalid identifier '{identifier}': must be lowercase letters, digits, "
            f"and underscores, starting with a letter."
        )
    if identifier in _registry:
        raise ValueError(f"Algorithm '{identifier}' is already registered.")

    _registry[identifier] = AlgorithmInfo(
        identifier=identifier,
        display_name=display_name,
        category=category,
        description=description,
        parameters=parameters,
        callable=callable,
    )


def get_algorithm(identifier: str) -> AlgorithmInfo:
    """Retrieve a registered algorithm by identifier.

    Args:
        identifier: The algorithm slug.

    Returns:
        AlgorithmInfo for the requested algorithm.

    Raises:
        AlgorithmNotFoundError: If identifier is not registered.
    """
    if identifier not in _registry:
        raise AlgorithmNotFoundError(f"Algorithm '{identifier}' not found.")
    return _registry[identifier]


def list_algorithms() -> list[AlgorithmInfo]:
    """Return all registered algorithms, ordered by category then display_name.

    Returns:
        List of AlgorithmInfo. Empty list if no algorithms registered.
    """
    return sorted(
        _registry.values(),
        key=lambda a: (a.category, a.display_name),
    )


def list_categories() -> list[str]:
    """Return sorted unique category names from all registered algorithms.

    Returns:
        List of category strings. Empty list if no algorithms registered.
    """
    return sorted({a.category for a in _registry.values()})


def clear() -> None:
    """Clear all registered algorithms. Used for testing only."""
    _registry.clear()
import sys
