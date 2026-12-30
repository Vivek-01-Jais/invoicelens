# InvoiceLens — Tech Stack Relationship Chart

> One line: **camera → React → FastAPI → OCR+ML → review → confirm → Supabase**.
> Verified facts: F31 (Tesseract LSTM), F36 (Render/Docker), F38 (pytesseract wrapper).

## 1. Flow chart (Mermaid — paste into any Markdown viewer)

```mermaid
flowchart LR
  A[Camera / file upload] --> B[React + plain CSS<br/>Vercel]
  B -->|POST /api/invoices/upload| C[FastAPI<br/>Docker on Render]
  C --> D[OpenCV<br/>clean + straighten image]
  D --> E[Tesseract binary<br/>LSTM OCR · eng+hin]
  E --> F[Layout parser<br/>key → value pairs]
  F --> G[Hybrid matcher<br/>fuzzy + trained ML + RAG prior]
  G --> H[Validator<br/>GSTIN · date · qty×rate]
  H --> I[JSON + confidence<br/>back to React]
  I --> J[Review screen<br/>green / amber / red]
  J -->|Confirm| K[(Supabase<br/>Postgres + storage)]
  J -->|learns| L[Vendor templates<br/>RAG memory]
  L -.->|next invoice| G
```

## 2. ASCII version (for the Word build log / quick reading)

```
CAMERA / FILE
      |
      v
[React UI -- Vercel] ---- upload ----> [FastAPI -- Docker @ Render]
                                           |
                                     OpenCV (clean image)
                                           |
                                     Tesseract (DL OCR, eng+hin)
                                           |
                                     Layout (key:value pairs)
                                           |
                     +---------------------+---------------------+
                     |                     |                     |
                 Fuzzy (RapidFuzz)   Trained ML (TF-IDF+LR)   RAG prior
                     |                     |              (vendor template)
                     +---------- blended score ----------+
                                           |
                                     Validator + confidence
                                           |
                                     JSON -> React review table
                                           |
                                Confirm --> Supabase (DB + images)
                                           |
                                template updated -> next invoice smarter
```

## 3. Who connects to whom, and what each one does

| From → To | Connection | What happens there |
|-----------|-----------|--------------------|
| Browser → Vercel | HTTPS | React app (upload card, review table, Confirm button) is served |
| React → FastAPI | `POST /api/invoices/upload` (multipart image) | Image reaches backend |
| FastAPI → OpenCV | Python call (in-memory) | resizes, deskews, denoises, thresholds |
| OpenCV → pytesseract | Python wrapper → **subprocess** → `tesseract` binary | Text + word boxes; **this is why Docker is needed** |
| pytesseract → matcher | word list | Layout pairs, then fuzzy + trained ML + RAG decide columns |
| matcher → validator | field JSON | format/arithmetic checks, warnings |
| validator → React | JSON response | confidence + status colours |
| React → FastAPI | PATCH / confirm | human corrections saved; vendor template learned |
| FastAPI → Supabase | REST (PostgREST) | invoices, fields, audit log, images persist |
| Supabase → matcher | template retrieval next time | similar past vendor invoice boosts mapping |

## 4. Important clarifications

- **Tesseract is NOT part of Python.** `pytesseract` only *calls* the external `tesseract`
  executable via `subprocess` (verified in installed source: `tesseract_cmd = 'tesseract'`).
  Docker on Render installs that binary with `apt-get`; on this PC we install it via conda-forge.
- **Supabase is NOT a Docker replacement.** Docker = runtime packaging; Supabase = database.
- **Local fallback:** without Supabase, records go to `backend/app/data/invoices.json`.
- **Free tier:** Vercel Hobby + Render Free (0.1 CPU / 512 MB) + Supabase Free.
