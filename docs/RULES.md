# InvoiceLens — Project Rules (v1.0, DRAFT)

> **AUTHORITY:** Read `PROJECT_CONTRACT.md` first. It defines structure, phase gates,
> anti-hallucination rules and the limit-break recovery protocol. This file is subordinate to it.
>
> These rules come **before code**. If a rule changes, update this file first, then the code.
> Status: DRAFT — owner confirmation pending on the exact 30 business columns.

## 1. Scope rules

1. The system digitises **vendor invoices for a clothing trading business** only.
2. Output is a **30-column master ledger**; any single invoice may contain only a subset of fields.
3. The system never claims 100% automation. **Human review is a designed feature**, not a failure.
4. No handwriting support in v1. Printed / scanned invoices first.

## 2. Naming rules

1. Canonical field names: `snake_case`, e.g. `invoice_no`, `supplier_gstin`, `grand_total`.
2. Aliases: lowercase human phrases, e.g. `"bill no"`, `"inv no"`, `"invoice number"`.
3. One canonical field may have many aliases; **one alias must not map to two canonical fields**.
4. UI labels and report text use plain English, not internal codes.

## 3. Data rules

1. Uploaded images are stored **outside the repository** (Supabase Storage / local `app/data/`).
2. `raw_text` is immutable after extraction — never overwrite it during review.
3. Every extracted field carries: `canonical`, `raw_key`, `raw_value`, `confidence`, `status`, `method`.
4. No real GSTIN / business address is committed to GitHub. Repository samples must be anonymised.
5. Local JSON store (`app/data/invoices.json`) is a **fallback only**; Supabase is the source of truth.

## 4. Extraction rules

1. Order of operations: decode → resize (max 1800 px) → grayscale → deskew → denoise → threshold → OCR.
2. OCR engine priority: `pytesseract` on free tier; PaddleOCR only when RAM >= 2 GB.
3. Word boxes are mandatory — layout parsing needs coordinates, not plain text.
4. Layout groups words into lines by `y` tolerance, then splits into key–value by colon or x-gap.
   Document-title phrases are ignored before mapping (e.g. "TAX INVOICE" header must not
   become a `tax_amount` field); such lines describe the document, not a value.

## 5. Field-matching rules

1. Matching is **hybrid**: fuzzy (RapidFuzz) + semantic (embeddings / fallback) + vendor prior (RAG).
2. Weights (v2, trained classifier added 2026-12-12):
   `0.45 fuzzy + 0.15 semantic + 0.15 prior + 0.25 trained-ML`;
   without semantic model: `0.65 fuzzy + 0.10 prior + 0.25 trained-ML`.
   The ML part is a **trained 30-class TF-IDF + Logistic Regression classifier** on
   synthetic variants of aliases (typos, case, punctuation). Retrain whenever SCHEMA.md changes.
   OCR itself is pretrained DL (Tesseract 4+ LSTM, verified F31).
4. Training data generation must be deterministic: sort generated variants so Python
   hash-order cannot silently change accuracy between runs.
3. Short aliases must not win by substring: partial matches are weighted `0.85`;
   aliases like "to" are removed. Score **< 0.62** → `unmapped` (never silently fill).
4. Score **0.62–0.82** → `needs_review`.
5. Score **>= 0.82** → `auto_accepted`.
6. If two detected keys map to the same canonical field, keep the higher-confidence one; mark the other as duplicate/review.
7. A field absent from the invoice stays **empty** — never guessed, never imputed.

## 6. Validation rules

1. GSTIN must match the 15-character Indian format; otherwise add a **warning**, not a rejection.
2. Dates parsed from known formats; unrecognised dates become warnings.
3. Arithmetic check: `quantity × rate ≈ amount` (tolerance 2% or ₹2).
4. `grand_total < amount` → warning.
5. Warnings are advisory; the review screen decides.

## 7. Human-review rules

1. `needs_review` and `unmapped` fields must be visible with colour coding.
2. Confirm is explicit; no record becomes `confirmed` without it.
3. Every correction is appended to `audit_log` with old value, new value and timestamp.
4. Confirmed records update the vendor template (RAG learning).

## 8. RAG / learning rules

1. Templates are per vendor, keyed by vendor name.
2. Only **confirmed** records may update templates.
3. Retrieval uses TF-IDF cosine over vendor name + field keys in v1; embeddings are an upgrade.
4. Low-similarity retrieval (< 0.1) is ignored.
5. Templates never store images, only field names and values.

## 9. API rules

1. Base URL: `/api`. Health check: `/health`.
2. Upload: `POST /api/invoices/upload` (multipart file) → record + `field_details`.
3. Review: `GET /api/invoices/{id}`, `PATCH /api/invoices/{id}/fields/{field}`, `POST /api/invoices/{id}/confirm`.
4. Analytics: `GET /api/analytics/spend`.
5. IDs are UUID strings. Errors use standard HTTP codes with a readable message.
6. CORS origins come from `CORS_ORIGINS` env var; no wildcard in production.

## 10. Code rules

1. Stack: FastAPI backend + React frontend. **No Streamlit.**
2. One module = one job (preprocessing, ocr, layout, matcher, validator, rag, store).
3. Every non-obvious block carries a **WHAT / WHY / FROM WHERE** comment.
4. Secrets only via environment variables; never hard-coded.
5. No heavy models or system packages beyond Tesseract on the free tier.
6. Schema changes require `docs/SCHEMA.md` update first.

## 11. Testing rules

1. Minimum 5 real printed invoices from at least 3 vendors.
2. Report **field-level accuracy**, not only overall accuracy.
3. Record processing time per invoice (manual baseline vs system).
4. Include one deliberately bad/blurry invoice and document the failure mode.

## 12. Deployment rules

1. Vercel → React frontend; Render → FastAPI; Supabase → DB + storage + vectors.
2. Free Render service sleeps after 15 min idle → external `/health` ping required for demos.
3. Build command installs `tesseract-ocr` + `tesseract-ocr-hin`.
4. Local development must work with **zero cloud credentials** (JSON fallback).

## 13. Change control

1. Rule or schema change → update this doc / `SCHEMA.md` → then update code → then re-run tests.
2. Open decisions go into `docs/DECISIONS.md` with date and reason.
3. Owner inputs still pending: exact 30 business columns, 3–5 sample invoices, Hindi/English mix.

## 14. Research, location and build-log rules (STRICT)

1. **Research gate:** before creating anything (file, folder, config, package, deployment artefact),
   research it and cross-check with an authoritative source or executed command; record evidence
   in `FACTS.md`; only then create. No creation from assumption.
2. **Location lock:** every project-related artefact goes **only** inside `D:\DataScience-Project`.
   Temporary helper scripts too (create in `docs\`, run, delete). No Desktop/C:\ temp files.
   Historical exception: the already-delivered synopsis on OneDrive Desktop; future copies go in `docs\`.
3. **Single build log:** `docs\BUILD_LOG.docx` records the entire project from start to end.
   Append after every work unit: WHAT / WHY / HOW + verification output. No second log, no overwrites.
4. **Re-generation:** any regenerated file/doc must be written at its existing path inside the
   project root; never recreate the same artefact at a different location.
