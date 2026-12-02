"""Image preprocessing utilities: decode, convert, resize, blur, encode."""

import base64

import cv2
import numpy as np

from src.core.exceptions import InvalidImageError


def decode_image(image_bytes: bytes) -> np.ndarray:
    """Decode image bytes (PNG/JPEG) to BGR numpy array.

    Args:
        image_bytes: Raw file bytes (PNG or JPEG format).

    Returns:
        BGR colour image (H x W x 3, uint8, 0-255).

    Raises:
        InvalidImageError: If bytes cannot be decoded to a valid image.
        InvalidImageError: If decoded image has zero dimensions.
    """
    if not image_bytes:
        raise InvalidImageError("Empty image data.")

    arr = np.frombuffer(image_bytes, dtype=np.uint8)
    image = cv2.imdecode(arr, cv2.IMREAD_COLOR)

    if image is None:
        raise InvalidImageError(
            "Could not decode image. Ensure it is a valid PNG or JPEG."
        )

    if image.shape[0] == 0 or image.shape[1] == 0:
        raise InvalidImageError("Decoded image has zero dimensions.")

    return image


def to_grayscale(image: np.ndarray) -> np.ndarray:
    """Convert image to grayscale.

    Args:
        image: Input image. Either BGR (H x W x 3, uint8) or already grayscale (H x W, uint8).

    Returns:
        Grayscale image (H x W, uint8, 0-255).

    Raises:
        InvalidImageError: If image is not 2D or 3D.
        InvalidImageError: If image dtype is not uint8.
    """
    if image.dtype != np.uint8:
        raise InvalidImageError(f"Image dtype must be uint8, got {image.dtype}.")

    if image.ndim == 2:
        return image
    elif image.ndim == 3:
        return cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
    else:
        raise InvalidImageError(f"Image must be 2D or 3D, got {image.ndim}D.")


def resize_if_needed(image: np.ndarray, max_dimension: int = 4096) -> np.ndarray:
    """Resize image if any dimension exceeds max_dimension.

    Preserves aspect ratio. Uses area interpolation for downscaling.

    Args:
        image: Input image (any shape, uint8).
        max_dimension: Maximum allowed width or height in pixels.

    Returns:
        Resized image (uint8). Same as input if no resizing needed.

    Raises:
        ValueError: If max_dimension is less than 1.
    """
    if max_dimension < 1:
        raise ValueError("max_dimension must be >= 1.")

    h, w = image.shape[:2]
    if h <= max_dimension and w <= max_dimension:
        return image

    scale = max_dimension / max(h, w)
    new_w = int(w * scale)
    new_h = int(h * scale)

    return cv2.resize(image, (new_w, new_h), interpolation=cv2.INTER_AREA)


def gaussian_blur(image: np.ndarray, kernel_size: int = 5) -> np.ndarray:
    """Apply Gaussian blur to an image.

    Args:
        image: Input image (H x W or H x W x 3, uint8).
        kernel_size: Size of the Gaussian kernel. Must be odd and >= 1.

    Returns:
        Blurred image (same shape and dtype as input).

    Raises:
        ValueError: If kernel_size is not odd or is less than 1.
    """
    if kernel_size < 1 or kernel_size % 2 == 0:
        raise ValueError(f"kernel_size must be odd and >= 1, got {kernel_size}.")

    return cv2.GaussianBlur(image, (kernel_size, kernel_size), 0)


def encode_image_to_png_bytes(image: np.ndarray) -> bytes:
    """Encode numpy image to PNG bytes.

    Args:
        image: Image to encode (H x W or H x W x 3, uint8).

    Returns:
        PNG-encoded bytes.

    Raises:
        InvalidImageError: If image cannot be encoded.
    """
    success, buffer = cv2.imencode(".png", image)
    if not success:
        raise InvalidImageError("Failed to encode image to PNG.")
    return buffer.tobytes()


def encode_image_to_base64(image: np.ndarray) -> str:
    """Encode numpy image to base64 string (PNG format).

    Args:
        image: Image to encode (H x W or H x W x 3, uint8).

    Returns:
        Base64-encoded PNG string (no data URI prefix).

    Raises:
        InvalidImageError: If image cannot be encoded.
    """
    png_bytes = encode_image_to_png_bytes(image)
    return base64.b64encode(png_bytes).decode("ascii")
