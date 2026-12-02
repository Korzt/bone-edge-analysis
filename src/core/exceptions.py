"""Custom exceptions for structured error handling."""


class BoneEdgeError(Exception):
    """Base exception for all application errors."""


class InvalidImageError(BoneEdgeError):
    """Raised when input image is invalid (wrong format, size, dtype)."""


class AlgorithmError(BoneEdgeError):
    """Raised when an algorithm fails during processing."""


class AlgorithmNotFoundError(BoneEdgeError):
    """Raised when a requested algorithm identifier is not in the registry."""


class InvalidParameterError(BoneEdgeError):
    """Raised when algorithm parameters fail validation."""
