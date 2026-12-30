# WHAT: automated end-to-end test of the OCR -> layout -> matcher -> validator pipeline.
# WHY: one command proves the system works on a known invoice (no account, no internet).
# FROM WHERE: samples/synthetic_invoice.png (created with known ground truth, F39).
# RUN: cd D:\DataScience-Project\backend
#      & "C:\Users\intel\anaconda3\python.exe" -m app.smoke_test
from pathlib import Path

from .config import BASE_DIR
from .preprocessing import load_image, preprocess
from .ocr_engine import get_provider
from .layout import pair_key_values
from .matcher import map_fields
from .validator import validate

SAMPLE = BASE_DIR.parent / "samples" / "synthetic_invoice.png"


def main() -> None:
    if not SAMPLE.exists():
        print("sample missing:", SAMPLE)
        return
    raw = SAMPLE.read_bytes()
    image = preprocess(raw)
    words = get_provider().extract(image)
    pairs = pair_key_values(words)
    fields = map_fields(pairs)
    mapped = {f.canonical: f.raw_value for f in fields if f.canonical}

    print(f"sample      : {SAMPLE.name}")
    print(f"words found : {len(words)}")
    print(f"key-values  : {len(pairs)}")
    print("--- mapped fields ---")
    for f in fields:
        print(f"{f.raw_key:22} -> {str(f.canonical):18} {f.confidence:.2f} {f.status}")
    print("warnings    :", validate(mapped))


if __name__ == "__main__":
    main()
