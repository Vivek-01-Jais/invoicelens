# WHAT: clean up a phone photo of an invoice before OCR.
# WHY: deskewed, denoised, high-contrast images drastically improve OCR accuracy.
# FROM WHERE: standard OpenCV document-preprocessing recipe.
import cv2
import numpy as np
from .config import MAX_IMAGE_SIDE


def load_image(image_bytes: bytes) -> np.ndarray:
    """Bytes from upload -> BGR OpenCV image."""
    arr = np.frombuffer(image_bytes, np.uint8)
    img = cv2.imdecode(arr, cv2.IMREAD_COLOR)
    if img is None:
        raise ValueError("Could not decode the uploaded image")
    return img


def _deskew(gray: np.ndarray) -> np.ndarray:
    """Rotate slightly tilted pages back to horizontal (best effort)."""
    try:
        _, bw = cv2.threshold(gray, 0, 255, cv2.THRESH_BINARY_INV + cv2.THRESH_OTSU)
        coords = np.column_stack(np.where(bw > 0))
        if len(coords) < 50:
            return gray
        angle = cv2.minAreaRect(coords)[-1]
        angle = -(90 + angle) if angle < -45 else -angle
        if abs(angle) > 15:            # ignore wild rotations
            return gray
        h, w = gray.shape[:2]
        m = cv2.getRotationMatrix2D((w / 2, h / 2), angle, 1.0)
        return cv2.warpAffine(gray, m, (w, h), flags=cv2.INTER_CUBIC,
                              borderMode=cv2.BORDER_REPLICATE)
    except Exception:
        return gray


def preprocess(image_bytes: bytes) -> np.ndarray:
    """Full pipeline: decode -> resize -> grayscale -> deskew -> denoise -> threshold."""
    img = load_image(image_bytes)
    h, w = img.shape[:2]
    scale = min(1.0, MAX_IMAGE_SIDE / max(h, w))
    if scale < 1.0:
        img = cv2.resize(img, None, fx=scale, fy=scale, interpolation=cv2.INTER_AREA)

    gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
    gray = _deskew(gray)
    # Divide by a heavily blurred background to remove uneven phone-lighting/shadows,
    # then CLAHE lifts local contrast without the harsh text loss of adaptive threshold.
    background = cv2.GaussianBlur(gray, (0, 0), 35)
    normalised = cv2.divide(gray, background, scale=220)
    return cv2.createCLAHE(clipLimit=2.0, tileGridSize=(8, 8)).apply(normalised)
