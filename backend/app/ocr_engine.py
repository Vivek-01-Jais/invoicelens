# WHAT: OCR engines behind one common interface.
# WHY: pytesseract is light enough for Render Free (512 MB); PaddleOCR is the accuracy upgrade.
# FROM WHERE: pytesseract.image_to_data gives word boxes + confidence; PaddleOCR gives polygon boxes.
from abc import ABC, abstractmethod
from typing import List
from .config import OCR_ENGINE, TESSERACT_LANG, TESSERACT_CMD
from .schemas import Word


class OCRProvider(ABC):
    @abstractmethod
    def extract(self, image) -> List[Word]:
        """Return words with bounding boxes and confidence."""


class PytesseractProvider(OCRProvider):
    name = "pytesseract"

    def __init__(self):
        if TESSERACT_CMD:
            import pytesseract
            pytesseract.pytesseract.tesseract_cmd = TESSERACT_CMD

    def extract(self, image) -> List[Word]:
        import pytesseract
        from pytesseract import Output

        data = pytesseract.image_to_data(
            image, lang=TESSERACT_LANG, output_type=Output.DICT, config="--psm 6"
        )
        words = []
        for i, text in enumerate(data["text"]):
            txt = str(text).strip()
            try:
                conf = float(data["conf"][i])
            except (TypeError, ValueError):
                conf = 0.0
            if txt and conf > 0:
                words.append(Word(
                    text=txt,
                    x=float(data["left"][i]), y=float(data["top"][i]),
                    w=float(data["width"][i]), h=float(data["height"][i]),
                    conf=conf,
                ))
        return words


class PaddleOCRProvider(OCRProvider):
    """Optional, heavier. Use only on a paid plan with >= 2 GB RAM."""
    name = "paddleocr"

    def __init__(self):
        try:
            from paddleocr import PaddleOCR
        except ImportError as exc:
            raise RuntimeError("PaddleOCR not installed; see requirements-optional.txt") from exc
        self.engine = PaddleOCR(use_angle_cls=True, lang="en", show_log=False)

    def extract(self, image) -> List[Word]:
        result = self.engine.ocr(image, cls=True)
        words = []
        for line in (result or []):
            for box, (text, conf) in line:
                xs = [p[0] for p in box]
                ys = [p[1] for p in box]
                words.append(Word(
                    text=str(text).strip(), x=float(min(xs)), y=float(min(ys)),
                    w=float(max(xs) - min(xs)), h=float(max(ys) - min(ys)),
                    conf=float(conf),
                ))
        return words


def get_provider(name: str | None = None) -> OCRProvider:
    name = (name or OCR_ENGINE).lower()
    if name == "paddleocr":
        return PaddleOCRProvider()
    return PytesseractProvider()
