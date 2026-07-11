"""Custom exceptions for structured error handling."""


class BoneEdgeError(Exception):
    """Base exception for all application errors."""

    pass


class InvalidImageError(BoneEdgeError):
    """Raised when input image is invalid (wrong format, size, dtype)."""

    pass


class AlgorithmError(BoneEdgeError):
    """Raised when an algorithm fails during processing."""

    pass


class AlgorithmNotFoundError(BoneEdgeError):
    """Raised when a requested algorithm identifier is not in the registry."""

    pass


class InvalidParameterError(BoneEdgeError):
    """Raised when algorithm parameters fail validation."""

    pass
