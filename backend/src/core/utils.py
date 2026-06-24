import cv2
import numpy as np
import base64
from typing import Tuple


def load_image(path: str) -> np.ndarray:
    """
    Load an image from disk as RGB uint8.
    """
    img_bgr = cv2.imread(path, cv2.IMREAD_COLOR)
    if img_bgr is None:
        raise FileNotFoundError(f"Could not read image at {path}")
    img_rgb = cv2.cvtColor(img_bgr, cv2.COLOR_BGR2RGB)
    return img_rgb


def save_image(path: str, img_rgb: np.ndarray) -> None:
    """
    Save an RGB image (numpy array) to disk.
    """
    img_bgr = cv2.cvtColor(img_rgb, cv2.COLOR_RGB2BGR)
    cv2.imwrite(path, img_bgr)


def ensure_block_compatible(img: np.ndarray,
                            block_size: int) -> Tuple[np.ndarray, Tuple[int, int, int]]:
    """
    Pad the image so that H and W are multiples of block_size.

    Returns:
        padded_img, original_shape
    """
    h, w, c = img.shape
    pad_h = (block_size - (h % block_size)) % block_size
    pad_w = (block_size - (w % block_size)) % block_size

    padded = np.pad(
        img,
        pad_width=((0, pad_h), (0, pad_w), (0, 0)),
        mode="constant",
        constant_values=0,
    )
    return padded, (h, w, c)


def crop_to_shape(img: np.ndarray,
                  original_shape: Tuple[int, int, int]) -> np.ndarray:
    """
    Crop the padded image back to the original shape.
    """
    h, w, c = original_shape
    return img[:h, :w, :c]


def image_to_png_bytes(img_rgb: np.ndarray) -> bytes:
    """
    Encode an RGB image to PNG bytes (for network transfer / base64).
    """
    img_bgr = cv2.cvtColor(img_rgb, cv2.COLOR_RGB2BGR)
    success, buf = cv2.imencode(".png", img_bgr)
    if not success:
        raise RuntimeError("Failed to encode image as PNG.")
    return buf.tobytes()


def png_bytes_to_image(png_bytes: bytes) -> np.ndarray:
    """
    Decode PNG bytes to an RGB numpy array.
    """
    arr = np.frombuffer(png_bytes, dtype=np.uint8)
    img_bgr = cv2.imdecode(arr, cv2.IMREAD_COLOR)
    if img_bgr is None:
        raise RuntimeError("Failed to decode PNG bytes.")
    img_rgb = cv2.cvtColor(img_bgr, cv2.COLOR_BGR2RGB)
    return img_rgb


def png_bytes_to_base64(png_bytes: bytes) -> str:
    """
    Convert PNG bytes to base64 string.
    """
    return base64.b64encode(png_bytes).decode("utf-8")


def base64_to_png_bytes(b64_str: str) -> bytes:
    """
    Convert base64 string back to PNG bytes.
    """
    return base64.b64decode(b64_str.encode("utf-8"))
