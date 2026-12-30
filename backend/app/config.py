# WHAT: central configuration. WHY: one place to change paths/thresholds.
# FROM WHERE: environment variables first, sensible local defaults after.
import os
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent      # backend/
DATA_DIR = BASE_DIR / "app" / "data"
DATA_DIR.mkdir(parents=True, exist_ok=True)
RAW_DATA_DIR = BASE_DIR.parent / "data" / "raw"        # open datasets (training time only)
SAMPLES_DIR = BASE_DIR.parent / "samples"              # demo invoice fixtures (Try sample)

# Supabase (optional): without it the app uses a local JSON store.
SUPABASE_URL = os.getenv("SUPABASE_URL", "").rstrip("/")
SUPABASE_KEY = os.getenv("SUPABASE_KEY", "")

# Frontend allowed origins (comma separated).
CORS_ORIGINS = [o.strip() for o in os.getenv(
    "CORS_ORIGINS", "http://localhost:5173,http://127.0.0.1:5173"
).split(",") if o.strip()]

OCR_ENGINE = os.getenv("OCR_ENGINE", "pytesseract")   # or "paddleocr"
TESSERACT_LANG = os.getenv("TESSERACT_LANG", "eng+hin")   # bilingual: F18/F19 verified
TESSERACT_CMD = os.getenv("TESSERACT_CMD", "")            # optional custom binary path

MAX_IMAGE_SIDE = int(os.getenv("MAX_IMAGE_SIDE", "1800"))  # memory guard for free tier
MATCH_THRESHOLD = 0.62      # below this -> unmapped, goes to review
ACCEPT_THRESHOLD = 0.82     # above this -> auto-accepted
