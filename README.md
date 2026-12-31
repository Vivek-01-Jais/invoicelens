# InvoiceLens

**Schema-agnostic invoice digitisation for a small trading business.**

Photograph an invoice → OCR extracts text and positions → a hybrid matcher maps detected labels
to the correct columns of a 30-column register (regardless of name, order or how many fields
appear) → low-confidence fields go to a human review screen → confirmed records build a vendor
template for next time.

## Why it is useful

Manual invoice entry is slow and error-prone. This system reduces it to a few seconds of
verification, keeps an audit trail of every correction, and produces vendor-wise spend analytics.
It is bilingual (English + हिन्दी) and runs on free cloud tiers.

## Architecture (simple)

```
Photo / upload
   → FastAPI backend: preprocess (OpenCV) → OCR (Tesseract, eng+hin)
   → layout (key–value pairs) → hybrid matcher (fuzzy + semantic + vendor template)
   → validator → JSON review → React frontend → confirm → template learning
```

- Frontend: React + plain CSS → **Vercel**
- Backend: FastAPI → **Render** (Tesseract installed at build time)
- Data: Supabase (Postgres + storage), with local JSON fallback so it runs with zero accounts

## Datasets used

All 4 open datasets are downloaded into `data/raw/` by `python data/download_datasets.py`
(manifest: `data/raw/download_manifest.json`). Binary data is **not committed** to GitHub —
the downloader is resumable and reproduces the exact files.

| Dataset | Source (Hugging Face) | Type | Rows | Size | Used for |
|---|---|---|---:|---:|---|
| Sparrow | `katanaml-org/invoices-donut-data-v1` | real | 501 | 197.5 MB | labelled invoice headers, line items, totals + real OCR/evaluation |
| mychen76 OCR v1 | `mychen76/invoices-and-receipts_ocr_v1` | real | 2,238 | 281.7 MB | real OCR label wording mining + receipt evaluation (490 Sparrow duplicates removed) |
| SROIE | `jsdnrs/ICDAR2019-SROIE` | real | 987 | 509.7 MB | real receipt evaluation (company/date/address/total) |
| Indian GST | `Divya52/indian-gst-invoices` | synthetic | 2,064 | 469.6 MB | Indian GST vocabulary + full-pipeline accuracy harness |

Total: **5,790 raw rows → 5,289 unique documents**; 126,284 labelled field values; 9,685 line items.
Real label wording mined from these datasets: 60 cleaned wordings (24 columns, 27 new base wordings).
Honest note: no public labelled *real* Indian GST invoice dataset exists, so Indian GST images are
synthetic; Sparrow/mychen76/SROIE are real but mostly US/EU invoices and receipts.

## Run locally

```powershell
# backend (Anaconda python)
cd D:\DataScience-Project\backend
& "C:\Users\intel\anaconda3\python.exe" -m pip install -r requirements.txt
& "C:\Users\intel\anaconda3\python.exe" -m uvicorn app.main:app --reload --port 8000

# frontend (new terminal)
cd D:\DataScience-Project\frontend
npm install
npm run dev
```

Open `http://localhost:5173`. Without Supabase credentials the app saves to
`backend/app/data/invoices.json`.

## Deploy (with Supabase)

1. **Supabase (free)**: create a project → run `database/schema.sql` in the SQL editor → copy the
   **Project URL** and **service_role** key (server-side only; never expose it to the browser).
2. **Local Supabase mode**: copy `backend/.env.example` to `backend/.env` and set `SUPABASE_URL`
   and `SUPABASE_KEY`; leave them blank for the local JSON fallback.
3. **Render**: deploy `backend/` as a Docker web service using `backend/render.yaml`; add
   `SUPABASE_URL`, `SUPABASE_KEY` and `CORS_ORIGINS` (your Vercel URL) in Render environment variables.
   `Dockerfile` installs Tesseract 5 + Hindi traineddata, so bilingual OCR works on free tier.
4. **Vercel**: import `frontend/` as a Vite project; set the API URL to your Render backend.
5. Both `invoices` (fields, warnings, field_details) and learned `vendor_templates` persist in
   Supabase, so confirmations survive Render's ephemeral filesystem restarts.

## ML & verification

- `notebooks/model_comparison.ipynb` — end-to-end label-classifier pipeline (42 cells, 9 charts):
  load → clean/dedupe → mine real label wording → 2,064 unique rows / 160 base wordings →
  TF-IDF char 2–5 + LogisticRegression (2.0 MB) → 9-model comparison → saved joblib.
  Leakage-audited: variant split **0.9298**, unseen-wording grouped CV **0.5594 ± 0.0316**.
- `backend/experiments/real_invoice_accuracy.py` + `notebooks/real_invoice_accuracy.ipynb` —
  full OCR-to-field pipeline on **100 unseen images / 784 gold values**:
  strict recall **0.1798**, lenient **0.1926**, precision **0.3363**, auto-accept precision
  **0.5191** (on real labelled invoices: 0.268 recall / 0.528 precision / 93% auto-accept
  precision). A receipt entity path for unlabelled bills lifted SROIE recall 8% -> 14%. Both views are reported honestly; human review is core to the product.
  Low-quality photos (mean OCR confidence <55%) return no guessed fields and a retake-photo
  warning rather than a table of wrong values.

## Testing

- Smoke test (with `TESSDATA_PREFIX` and `TESSERACT_CMD` set):
  `cd backend && python -m app.smoke_test` → 42 words, 11 pairs, 9/9 real fields.
- Accuracy harness: `cd backend && python -m experiments.real_invoice_accuracy`
- Offline: mock `KeyValue` pairs through `matcher.map_fields()` (no OCR needed).
- Final accuracy: anonymised real invoices from the business (optional but best).

## Docs (single source of truth)

- `PROJECT_CONTRACT.md` — rules, structure, anti-hallucination, limit-break protocol
- `docs/BUILD_LOG.docx` — single chronological Word record of the whole build
- `docs/RULES.md` · `docs/SCHEMA.md` · `docs/FRONTEND_DESIGN.md`
- `docs/HANDOFF.md` · `docs/FACTS.md` · `docs/DECISIONS.md` · `docs/CHANGELOG.md` · `docs/OPEN_QUESTIONS.md`

All project artefacts live only in `D:\DataScience-Project`.
