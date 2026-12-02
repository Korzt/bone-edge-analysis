"""Shared data types used across all core modules."""

from collections.abc import Callable
from dataclasses import dataclass, field

import numpy as np


@dataclass
class AnalysisResult:
    """Result of running an algorithm on an image.

    Attributes:
        output_image: Annotated result image (H x W or H x W x 3, uint8, 0-255).
        measurements: Named numeric measurements produced by the algorithm.
        metadata: Contextual information about the execution.
    """

    output_image: np.ndarray
    measurements: dict[str, float] = field(default_factory=dict)
    metadata: dict[str, str] = field(default_factory=dict)


@dataclass
class AlgorithmParam:
    """Schema for a single algorithm parameter.

    Attributes:
        name: Parameter identifier (used as key in parameter dict).
        param_type: One of "int", "float", "bool", "choice".
        default: Default value if not specified by user.
        min_value: Minimum allowed value (int/float types only).
        max_value: Maximum allowed value (int/float types only).
        choices: Allowed values (choice type only).
        description: Human-readable description shown in UI.
    """

    name: str
    param_type: str
    default: int | float | bool | str
    min_value: int | float | None = None
    max_value: int | float | None = None
    choices: list[str] | None = None
    description: str = ""


@dataclass
class AlgorithmInfo:
    """Registration entry for an algorithm.

    Attributes:
        identifier: Unique slug (e.g., "canny_edge").
        display_name: Human-readable name (e.g., "Canny Edge Detection").
        category: Grouping category.
        description: One-sentence description of what the algorithm does.
        parameters: List of parameter schemas for this algorithm.
        callable: Function to invoke.
    """

    identifier: str
    display_name: str
    category: str
    description: str
    parameters: list[AlgorithmParam]
    callable: Callable[..., AnalysisResult]
