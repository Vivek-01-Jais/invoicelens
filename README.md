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

## Deploy

1. Supabase: run `database/schema.sql` in the SQL editor (optional but recommended).
2. Render: deploy `backend/` as a Docker web service using `backend/render.yaml`.
3. Vercel: import `frontend/` as a Vite project; set the API URL if needed.
4. Set `CORS_ORIGINS` on the backend to the Vercel URL.

## Testing

- Offline: mock `KeyValue` pairs through `matcher.map_fields()` (no OCR needed).
- Smoke test: public invoice images from the internet (owner agreed, 2026-12-12).
- Final accuracy: anonymised real invoices from the business (optional but best).

## Docs (single source of truth)

- `PROJECT_CONTRACT.md` — rules, structure, anti-hallucination, limit-break protocol
- `docs/BUILD_LOG.docx` — single chronological Word record of the whole build
- `docs/RULES.md` · `docs/SCHEMA.md` · `docs/FRONTEND_DESIGN.md`
- `docs/HANDOFF.md` · `docs/FACTS.md` · `docs/DECISIONS.md` · `docs/CHANGELOG.md` · `docs/OPEN_QUESTIONS.md`

All project artefacts live only in `D:\DataScience-Project`.
