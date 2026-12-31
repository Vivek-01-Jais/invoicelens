# WHAT: FastAPI application - the only entry point for the frontend.
# WHY: one contract for upload, review, confirm and analytics.
# FROM WHERE: FastAPI + the pipeline modules in this package.
import uuid
from fastapi import FastAPI, UploadFile, File, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse

from .config import CORS_ORIGINS, SAMPLES_DIR
from .schemas import InvoiceRecord, FieldResult
from .preprocessing import preprocess
from .ocr_engine import get_provider
from .layout import (pair_key_values, guess_supplier, guess_address,
                     drop_repeated_name, NAME_HINT_CONF, ADDRESS_HINT_CONF)
from .matcher import map_fields
from .receipts import extract_receipt_fields
from .schema import SCHEMA
from .validator import validate
from . import rag, store

SAMPLE_FILES = {"synthetic_invoice.png", "header_name_invoice.png"}

app = FastAPI(title="InvoiceLens API", version="0.1.0")
app.add_middleware(
    CORSMiddleware,
    allow_origins=CORS_ORIGINS,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/health")
def health():
    return {"status": "ok", "service": "InvoiceLens"}


def _process_image(image_bytes: bytes) -> dict:
    """Shared OCR -> layout -> matcher -> validator pipeline for upload and demo."""
    try:
        image = preprocess(image_bytes)
        words = get_provider().extract(image)
        # Honest image-quality guard: a blurry/dark photo produces mostly garbage OCR.
        # Refuse to guess fields instead of filling the review table with wrong values.
        mean_ocr_conf = sum(w.conf for w in words) / len(words) if words else 0.0
        usable_words = sum(1 for w in words if sum(ch.isalnum() for ch in w.text) >= 2)
        if mean_ocr_conf < 55 or usable_words < 12:
            return InvoiceRecord(
                id=str(uuid.uuid4()), vendor="unknown", fields={}, field_details=[],
                warnings=[f"Low OCR quality ({mean_ocr_conf:.0f}% mean word confidence, "
                          f"{usable_words} usable words) - retake the photo in bright, "
                          f"even light with the whole bill in frame",
                          "No fields extracted to avoid wrong data - the raw OCR text is below"],
                raw_text=" ".join(w.text for w in words)[:4000],
            ).model_dump()
        pairs = pair_key_values(words)

        # Step 1: a quick pass to guess the supplier (needs no priors).
        quick = map_fields(pairs)
        name_pair = guess_supplier(pairs, quick)
        if name_pair is not None:
            # A header line with no label is the seller's name, not a field of its own.
            name_pair.key, name_pair.value = "supplier name", name_pair.key
            name_pair.hint, name_pair.hint_conf = "supplier_name", NAME_HINT_CONF
            quick = map_fields(pairs)
            address_pair = guess_address(pairs, quick, name_pair)
            if address_pair is not None:
                address_pair.key, address_pair.value = "supplier address", address_pair.key
                address_pair.hint = "supplier_address"
                address_pair.hint_conf = ADDRESS_HINT_CONF
                quick = map_fields(pairs)

        raw_text = " ".join(f"{p.key} {p.value}" for p in pairs)
        vendor_hint = next(
            (f.raw_value for f in quick if f.canonical == "supplier_name" and f.raw_value),
            "unknown",
        )
        # A header line repeating the seller name adds nothing to the review table.
        pairs = drop_repeated_name(pairs, vendor_hint)
        raw_text = " ".join(f"{p.key} {p.value}" for p in pairs)
        # Step 2: retrieve similar vendor templates, then re-map with priors.
        templates = rag.retrieve_similar(raw_text, top_k=3)
        priors = rag.priors_from(templates, vendor_hint)
        fields = map_fields(pairs, priors)

        # Unlabelled receipts have <=2 label-driven fields: add layout/regex entities as
        # needs_review hints (never auto-accepted), so restaurant/store bills are still usable.
        if sum(1 for f in fields if f.canonical) <= 2:
            fields += extract_receipt_fields(words, pairs,
                                             {f.canonical for f in fields if f.canonical})

        field_map = {f.canonical: f.raw_value for f in fields if f.canonical}
        if vendor_hint == "unknown" and field_map.get("supplier_name"):
            vendor_hint = str(field_map["supplier_name"])
        record = InvoiceRecord(
            id=str(uuid.uuid4()), vendor=vendor_hint,
            fields=field_map, warnings=validate(field_map),
            raw_text=raw_text[:4000],
            field_details=[f.model_dump() for f in fields],
        )
        store.save_record(record)
        return record.model_dump()
    except Exception as exc:
        raise HTTPException(500, f"processing failed: {exc}") from exc


@app.post("/api/invoices/upload")
async def upload_invoice(file: UploadFile = File(...)):
    """Photo/PDF image -> extracted fields with confidence scores."""
    image_bytes = await file.read()
    if not image_bytes:
        raise HTTPException(400, "empty upload")
    return _process_image(image_bytes)


@app.post("/api/invoices/demo")
def demo_invoice(sample: str = "header_name_invoice.png"):
    """Run the pipeline on a built-in sample invoice (one-click demo, no file needed)."""
    if sample not in SAMPLE_FILES:
        raise HTTPException(400, f"unknown sample; choose from {sorted(SAMPLE_FILES)}")
    path = SAMPLES_DIR / sample
    if not path.exists():
        raise HTTPException(404, "sample file missing")
    return _process_image(path.read_bytes())


@app.get("/api/samples/{sample_name}")
def get_sample(sample_name: str):
    """Serve a built-in sample image so the review pane can show it after Demo."""
    if sample_name not in SAMPLE_FILES:
        raise HTTPException(404, "not found")
    path = SAMPLES_DIR / sample_name
    if not path.exists():
        raise HTTPException(404, "sample file missing")
    return FileResponse(path)


@app.get("/api/schema/columns")
def schema_columns():
    """The 30 register columns, used for manual assignment of unmapped OCR labels."""
    return {"columns": [{"key": key, "type": meta["type"]} for key, meta in SCHEMA.items()]}


@app.get("/api/invoices")
def list_invoices(limit: int = 100):
    """Recent saved invoices, newest first (History page)."""
    return store.list_records(limit)


@app.get("/api/register")
def register(limit: int = 1000):
    """30-column spreadsheet view: one row per saved invoice, values in canonical columns."""
    return store.register_rows(limit)


@app.get("/api/invoices/{record_id}")
def get_invoice(record_id: str):
    record = store.get_record(record_id)
    if record is None:
        raise HTTPException(404, "not found")
    return record


@app.patch("/api/invoices/{record_id}/fields/{field}")
def correct_field(record_id: str, field: str, payload: dict):
    record = store.update_field(record_id, field, payload.get("value"))
    if record is None:
        raise HTTPException(404, "not found")
    return record


@app.delete("/api/invoices/{record_id}")
def delete_invoice(record_id: str):
    """Remove an invoice (e.g. a test entry) from history."""
    if not store.delete_record(record_id):
        raise HTTPException(404, "not found")
    return {"deleted": True, "id": record_id}


@app.post("/api/invoices/{record_id}/confirm")
def confirm(record_id: str):
    record = store.get_record(record_id)
    if record is None:
        raise HTTPException(404, "not found")
    record["status"] = "confirmed"
    store.update_field(record_id, "_", None, reviewed=True)
    rag.learn_from_confirmation(InvoiceRecord(**record))
    return record


@app.get("/api/analytics/spend")
def analytics():
    return {**store.spend_summary(), "vendor_templates": rag.template_count()}
