# WHAT: mine REAL invoice/receipt label wording from the open datasets in data/raw.
# WHY: the synthetic alias generator cannot invent real wording like "Date of issue" or "Amount due".
# FROM WHERE: data/raw/<dataset>/... downloaded by data/download_datasets.py (docs/FACTS.md F62/F63).
# USED BY: app/field_classifier.build_training_data() and notebooks/model_comparison.ipynb.
import ast                        # parse mychen76's Python-literal OCR strings
import json                       # parse Sparrow / GST JSON label strings
import re                         # label regex + whitespace cleaner
from functools import lru_cache   # mine the datasets once per process
from pathlib import Path         # file paths

from .config import RAW_DATA_DIR  # D:\DataScience-Project\data\raw (may be absent on the server)

# Regex for OCR lines written as "Label: value" (value may be empty).
_LABEL_RE = re.compile(r"^([A-Za-z][A-Za-z ./&#()-]{0,30}?)\s*:\s*(.*)$")

# Real OCR label text -> one of our 30 canonical columns (hand-checked against the data).
# Only unambiguous labels are mapped. "tax id" is skipped on purpose: it appears twice on
# Sparrow invoices (seller's and client's) and is also confused with "tax" -> tax_amount.
# "net worth", "server", "table", etc. are skipped for the same reason.
OCR_LABEL_MAP = {
    # Sparrow invoice labels
    "invoice no": "invoice_no",
    "date of issue": "invoice_date",
    "seller": "supplier_name",
    "client": "buyer_name",
    "iban": "payment_mode",
    "description": "item_description",
    "qty": "quantity",
    "um": "unit",
    "net price": "rate",
    # receipt-style invoice labels
    "date": "invoice_date",
    "invoice date": "invoice_date",
    "order number": "invoice_no",
    "bill no": "invoice_no",
    "customer": "buyer_name",
    "card type": "payment_mode",
    "subtotal": "subtotal",
    "sub total": "subtotal",
    "sub-total": "subtotal",
    "total": "grand_total",
    "grand total": "grand_total",
    "amount due": "grand_total",
    "total due": "grand_total",
    "balance due": "grand_total",
    "receipt total": "grand_total",
    "tax": "tax_amount",
    "sales tax": "tax_amount",
    "vat": "tax_amount",
    "total tax": "tax_amount",
    "tax amount": "tax_amount",
    "vat no": "supplier_gstin",
    "vat number": "supplier_gstin",
    "gst no": "supplier_gstin",
    "gstin": "supplier_gstin",
    "gst": "supplier_gstin",
    "discount": "discount",
    "remarks": "remarks",
    "rate": "rate",
    "price": "rate",
    "hsn": "hsn_code",
    "hsn code": "hsn_code",
}

# Table headers that appear WITHOUT a colon in Sparrow's OCR word list.
HEADER_WITHOUT_COLON = {"description", "qty", "um", "net price"}

# Dataset gold-JSON key -> canonical column (keys are compared with "_" replaced by " ").
KEY_MAP = {
    "invoice no": "invoice_no",
    "invoice number": "invoice_no",
    "bill no": "invoice_no",
    "invoice date": "invoice_date",
    "date": "invoice_date",
    "seller": "supplier_name",
    "supplier name": "supplier_name",
    "vendor": "supplier_name",
    "company": "supplier_name",
    "client": "buyer_name",
    "buyer name": "buyer_name",
    "customer": "buyer_name",
    "seller tax id": "supplier_gstin",
    "supplier gstin": "supplier_gstin",
    "client tax id": "buyer_gstin",
    "buyer gstin": "buyer_gstin",
    "address": "supplier_address",
    "supplier address": "supplier_address",
    "buyer address": "buyer_address",
    "iban": "payment_mode",
    "item desc": "item_description",
    "description": "item_description",
    "item qty": "quantity",
    "quantity": "quantity",
    "unit": "unit",
    "item net price": "rate",
    "rate": "rate",
    "item net worth": "amount",
    "hsn sac": "hsn_code",
    "taxable value": "taxable_value",
    "cgst amount": "cgst_amount",
    "sgst amount": "sgst_amount",
    "igst amount": "igst_amount",
    "total net worth": "subtotal",
    "total vat": "tax_amount",
    "total gross worth": "grand_total",
    "grand total": "grand_total",
    "total": "grand_total",
}


# ---------------------------------------------------------------------------
# cleaning helpers
# ---------------------------------------------------------------------------
def parse_jsonish(value):
    """Parse a JSON string or a Python-literal string; return None if unparseable."""
    if value is None or isinstance(value, (dict, list)):
        return value
    text = str(value).strip()
    if not text:
        return None
    for loader in (json.loads, ast.literal_eval):   # JSON first, then single-quote repr
        try:
            return loader(text)
        except Exception:
            continue
    return None


def clean_label(text: str) -> str:
    """Lowercase, trim, collapse spaces and drop trailing colon / period."""
    out = re.sub(r"\s+", " ", str(text).strip().lower())
    return out.strip(" :.-")


# ---------------------------------------------------------------------------
# raw dataset readers (no image bytes are loaded -> fast and low memory)
# ---------------------------------------------------------------------------
def _parquet_tables(folder: Path, columns: list[str]):
    """Yield pyarrow tables for every .parquet under folder (pyarrow imported lazily)."""
    if not folder.exists():
        return
    import pyarrow.parquet as pq   # only needed at training time, not when serving the API
    for path in sorted(folder.rglob("*.parquet")):
        yield pq.read_table(path, columns=columns)


def _dir_key(raw_dir: Path | None) -> str:
    """Normalise the raw-data folder argument so the cache key is always the same."""
    return str(raw_dir or RAW_DATA_DIR)


@lru_cache(maxsize=4)
def _sparrow_rows(base_str: str) -> tuple[dict, ...]:
    base = Path(base_str) / "sparrow"
    rows = []
    for table in _parquet_tables(base, ["ground_truth"]):
        for raw in table.column("ground_truth").to_pylist():
            gt = parse_jsonish(raw) or {}
            gt = gt.get("gt_parse", gt) if isinstance(gt, dict) else {}
            rows.append({
                "header": gt.get("header") or {},
                "items": [i for i in (gt.get("items") or []) if isinstance(i, dict)],
                "summary": gt.get("summary") or {},
            })
    return tuple(rows)


def load_sparrow(raw_dir: Path | None = None) -> list[dict]:
    """501 real invoices: ground_truth JSON -> {header, items, summary} per row."""
    return list(_sparrow_rows(_dir_key(raw_dir)))


@lru_cache(maxsize=4)
def _mychen76_rows(base_str: str) -> tuple[dict, ...]:
    base = Path(base_str) / "mychen76_ocr_v1"
    rows = []
    for table in _parquet_tables(base, ["id", "parsed_data", "raw_data"]):
        ids = table.column("id").to_pylist()
        parsed = table.column("parsed_data").to_pylist()
        raw = table.column("raw_data").to_pylist()
        for doc_id, parsed_raw, raw_raw in zip(ids, parsed, raw):
            p = parse_jsonish(parsed_raw) or {}
            r = parse_jsonish(raw_raw) or {}
            header = {}
            if isinstance(p, dict) and p.get("json"):
                js = parse_jsonish(p["json"])
                if isinstance(js, dict):
                    header = js.get("header") or {}
            words = r.get("ocr_words") if isinstance(r, dict) else None
            if isinstance(words, str):
                words = parse_jsonish(words)
            if not isinstance(words, list):
                words = []
            rows.append({"id": doc_id, "header": header,
                         "ocr_lines": [str(w) for w in words]})
    return tuple(rows)


def load_mychen76(raw_dir: Path | None = None) -> list[dict]:
    """2,238 documents: id, parsed invoice header (if any), and the OCR word lines."""
    return list(_mychen76_rows(_dir_key(raw_dir)))


@lru_cache(maxsize=4)
def _sroie_rows(base_str: str) -> tuple[dict, ...]:
    base = Path(base_str) / "sroie"
    rows = []
    for table in _parquet_tables(base, ["key", "entities", "words"]):
        keys = table.column("key").to_pylist()
        entities = table.column("entities").to_pylist()
        words = table.column("words").to_pylist()
        for key, ent, wds in zip(keys, entities, words):
            rows.append({"key": key, "entities": ent or {},
                         "words": [str(w) for w in (wds or [])]})
    return tuple(rows)


def load_sroie(raw_dir: Path | None = None) -> list[dict]:
    """987 receipt rows (train+test): key, 4 entities and the OCR word list."""
    return list(_sroie_rows(_dir_key(raw_dir)))


@lru_cache(maxsize=4)
def _gst_rows(base_str: str) -> tuple[dict, ...]:
    base = Path(base_str) / "indian_gst"
    rows = []
    for subset in ("synthetic", "injection", "regional"):
        meta = base / subset / "metadata.jsonl"
        if not meta.exists():
            continue
        with meta.open(encoding="utf-8", errors="replace") as fh:
            for line in fh:
                line = line.strip()
                if not line:
                    continue
                obj = json.loads(line)
                label = parse_jsonish(obj.get("label")) or {}
                row = {k: v for k, v in obj.items() if k != "label"}
                row["subset"] = subset
                row["label"] = label if isinstance(label, dict) else {}
                rows.append(row)
    return tuple(rows)


def load_gst(raw_dir: Path | None = None) -> list[dict]:
    """Indian GST metadata rows (synthetic 2000 + injection 24 + regional 40)."""
    return list(_gst_rows(_dir_key(raw_dir)))


# ---------------------------------------------------------------------------
# mining label text -> canonical column
# ---------------------------------------------------------------------------
def mine_ocr_pairs(ocr_docs: list[dict]) -> list[tuple[str, str]]:
    """Return (cleaned_label, canonical_column) pairs found in real OCR lines."""
    pairs: list[tuple[str, str]] = []
    for doc in ocr_docs:
        for line in doc.get("ocr_lines", []):
            text = str(line).strip()
            match = _LABEL_RE.match(text)
            if match:
                label = clean_label(match.group(1))
                canonical = OCR_LABEL_MAP.get(label)
                if canonical:
                    pairs.append((label, canonical))
                continue
            token = clean_label(text)                 # colon-less table headers
            if token in HEADER_WITHOUT_COLON:
                pairs.append((token, OCR_LABEL_MAP[token]))
    return pairs


def mine_json_key_pairs(sparrow: list[dict], gst: list[dict],
                        sroie: list[dict]) -> list[tuple[str, str]]:
    """Return (key_text, canonical_column) pairs from the datasets' gold JSON keys."""
    keys: set[str] = set()
    for row in sparrow:
        keys.update(row.get("header", {}).keys())
        keys.update(row.get("summary", {}).keys())
        for item in row.get("items", []):
            keys.update(item.keys())
    for row in gst:
        label = row.get("label", {})
        keys.update(label.keys())
        for side in ("supplier", "buyer"):
            if isinstance(label.get(side), dict):
                keys.update(f"{side} {k}" for k in label[side].keys())
        for item in label.get("line_items") or []:
            if isinstance(item, dict):
                keys.update(item.keys())
        if isinstance(label.get("totals"), dict):
            keys.update(label["totals"].keys())
    for row in sroie:
        keys.update(row.get("entities", {}).keys())

    pairs = []
    for key in sorted(keys):
        text = clean_label(str(key).replace("_", " "))
        canonical = KEY_MAP.get(text)
        if canonical:
            pairs.append((text, canonical))
    return pairs


@lru_cache(maxsize=1)
def _mine_cached(raw_dir_str: str) -> tuple[dict, ...]:
    """Mine + merge + deduplicate once per process; returns tuple of dict rows."""
    raw_dir = Path(raw_dir_str)
    candidates: list[tuple[str, str, str]] = []
    for text, canonical in mine_ocr_pairs(load_mychen76(raw_dir)):
        candidates.append((text, canonical, "real OCR"))
    for text, canonical in mine_json_key_pairs(
            load_sparrow(raw_dir), load_gst(raw_dir), load_sroie(raw_dir)):
        candidates.append((text, canonical, "gold JSON key"))

    seen: dict[str, str] = {}
    sources: dict[str, str] = {}
    conflicts: set[str] = set()
    for text, canonical, source in candidates:
        text = clean_label(text)
        if not text or len(text) > 40 or text.isdigit():
            continue
        if text in seen and seen[text] != canonical:
            conflicts.add(text)               # same wording mapped to two columns -> drop
            continue
        if text not in seen:
            seen[text] = canonical
            sources[text] = source
    for bad in conflicts:
        seen.pop(bad, None)

    return tuple({"text": text, "label": seen[text], "source": sources[text]}
                 for text in sorted(seen))


def mine_real_label_pairs(raw_dir: Path | None = None) -> list[dict]:
    """Cleaned, deduplicated real label pairs: [{text, label, source}, ...].

    Empty list when data/raw is absent (e.g. on the hosted API server).
    """
    return [dict(row) for row in _mine_cached(str(raw_dir or RAW_DATA_DIR))]
