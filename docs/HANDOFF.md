# HANDOFF — LIVE STATE (read this after PROJECT_CONTRACT.md)

**Last updated: 2026-12-30**
**Status marker legend: VERIFIED / CONFIRMED / DRAFT / BLOCKED / [UNVERIFIED]**

---

## Current phase

**Local MVP + ML pipeline built and working (VERIFIED); leakage audit done and fixed.**
The full pipeline runs on an invoice image end-to-end: preprocess → Tesseract OCR (`eng+hin`) →
layout pairs → 30-column hybrid matcher (fuzzy + trained ML + RAG vendor prior) → validator →
JSON store → React 3-page UI.

The trained label classifier learns from **real label wording mined from open datasets** plus
synthetic schema aliases. After the 30 Dec leakage audit the training table is de-duplicated:
**2,064 unique rows / 160 base wordings / 30 classes**, and evaluation now reports two numbers:
**variant split 0.9298** (known wordings + typos) and **unseen-wording grouped 5-fold CV
0.5594 ± 0.0316** (the honest score: whole wording families held out). The old `0.9421` from the
2,503-row table is retired as a headline (25.1% of its test rows were exact copies of train rows).
Frontend is now **v2** (dark sidebar + Dashboard/Upload/History/Analytics, manual column assignment,
search/filter/delete, sample-invoice demo, confirmed-only analytics — plain CSS only).

Deadlines (owner): **submission 31 Dec 2026** · centre viva 7–10 Jan 2027 · national 15 Jan 2027.

Remaining for competition (mail: 5–6 slides, dataset used, source code, GitHub repo link):
1. Real-invoice accuracy harness → **field-level accuracy table** (full pipeline on real images
   from `data/raw/` compared with their ground truth; notebook so far measures label
   classification only)
2. Push complete source to **GitHub** and submit the repo link via the competition Google Form
3. Live deploy (Vercel frontend + Render Docker backend + optional Supabase)
4. 6-slide deck + final report (5 mail sections) — ONLY when owner explicitly says go
5. Optional feature backlog (non-invoice guard, correction→retrain loop, line items, value
   normalisation, PDF/multi-page, duplicate warning) — see PROJECT_STATUS.md

---

## Verified done (latest state)

| Item | Status | Evidence |
|------|--------|----------|
| Backend FastAPI `http://127.0.0.1:8000` — health, upload, list, get, patch, confirm, analytics | VERIFIED | HTTP tests 200 (F50, F54) |
| Frontend React+Vite `http://127.0.0.1:5173` — Upload / History / Analytics, camera, review table | VERIFIED | build OK, UI 200 (F53, F54) |
| OCR: Tesseract 5.4.0 + pytesseract, `eng+hin` | VERIFIED | smoke test 42 words (F47) |
| Layout one-line vendor fix | VERIFIED | repro 5/5 + HTTP upload (F56); smoke 9/9 (F57) |
| Open datasets in `data/raw/`: sparrow (501 rows), mychen76_ocr_v1 (2,238), sroie (987), indian_gst (2,064 metadata rows) = 1,458.5 MB | VERIFIED | file counts/sizes + manifest (F63) |
| Real label mining `backend/app/real_labels.py` | VERIFIED | 60 cleaned real pairs (34 OCR + 26 JSON key, 24 cols), **27 new base wordings** (33 already schema aliases) (F64/F68) |
| Leakage audit | VERIFIED | old table: 440 exact duplicate rows; 126/501 (25.1%) test rows exact copies; acc 98.4% leaked vs 92.8% non-leaked (F67) |
| Training table fixed `build_training_rows()` | VERIFIED | 2,064 unique rows, 160 base wordings (133 schema + 27 real), 30 classes, 8,337 features; 3 conflicts resolved, 3 ambiguous texts dropped (F68) |
| Trained ML: TF-IDF char 2–5 + LogisticRegression C=4, 30 classes | VERIFIED | variant split 0.9298 · unseen-wording grouped CV 0.5594 ± 0.0316; joblib 2,103.7 KB, keys `vec, clf, accuracy, accuracy_unseen_wording, accuracy_unseen_std, samples, base_wordings` (F69/F70) |
| 9-model comparison on both protocols | VERIFIED | unseen: LR 0.5594 > calib. LinearSVC 0.5463 > LinearSVC 0.5371 > MNB .1 0.5157 > MNB 1.0 0.4874 > RF 0.4582 > ComplementNB 0.4565 > DT 0.3987 > BernoulliNB 0.3361; RF best on variant split 0.9516 but 55.1 MB and overconfident NB/DT (F69) |
| End-to-end visual notebook `notebooks/model_comparison.ipynb` | VERIFIED | 42 cells, **9 PNG charts**, 0 errors, 611.0 KB; includes de-dup step, leakage-audit table, grouped CV, confidence-honesty chart; 10/10 probes correct (F70) |
| Synthetic invoice smoke test | VERIFIED | 42 words, 11 pairs, 9/9 real fields, warnings [] (F70) |
| Results CSV | VERIFIED | `backend/experiments/results/model_comparison.csv` refreshed 2026-12-30 (canonical, 9 rows × 14 cols, unseen_*/variant_* metrics); stale `_latest` and timestamped CSVs deleted (F69) |
| Frontend v2 (`frontend/src/*`, `docs/FRONTEND_DESIGN.md`) | VERIFIED | 4-page sidebar shell, dashboard KPIs/donut/bars, review filters + manual column assignment + raw OCR viewer, history search/filter/delete, analytics monthly/top invoices, `?page=` deep links; build 32 modules, 0 errors; 5 headless screenshots checked (F71/F73) |
| Feature endpoints (`main.py`, `store.py`, `schemas.py`) | VERIFIED | `/api/invoices/demo` (default `header_name_invoice.png`), `/api/samples/{name}`, `/api/schema/columns` (30), `DELETE /api/invoices/{id}`; `field_details` persisted; confirmed-only spend analytics (F72) |
| Real-invoice accuracy harness + visual notebook | VERIFIED | `experiments/real_invoice_accuracy.py` on 100 real/synthetic images (784 gold values): strict recall 0.1798, lenient 0.1926, precision 0.3363, auto-accept precision 0.5191; Sparrow 0.268/0.528/auto 28/30; notebook `notebooks/real_invoice_accuracy.ipynb` 17 cells, 4 charts, 0 errors, numbers synced (F75/F77/F80/F81/F84) |
| OCR safety guards + illumination preprocessing | VERIFIED | illumination normalisation + CLAHE; adaptive Tesseract PSM 6/11 selection (higher-confidence reading); layout garbage/table-header filter; long-line partial/ML block; multi-value auto-accept guard; duplicate canonical -> unmapped; low-quality guard returns 0 fields + retake warning; smoke 9/9, owner's low-light photo 25/36 junk rows -> 0 fields + warning (F76/F78/F80/F81) |
| RAG vendor templates, Supabase schema, Docker/Render/Vercel configs | VERIFIED | files + docs |
| Receipt entity path (`app/receipts.py`) | VERIFIED | needs_review hints (<=0.80) for unlabelled bills; SROIE recall 0.080->0.140; overall strict 0.1798 / lenient 0.1926 / precision 0.3363 / auto-accept 0.5191; smoke 9/9 (F84) |
| Live camera/file quality meter | VERIFIED | `frontend/src/quality.js` brightness + Laplacian sharpness, calibrated on real photos; 900 ms camera check + file check; warns Too dark / Blurry before OCR; build 33 modules, 0 errors (F85) |
| 30-column Register sheet | VERIFIED | `GET /api/register` + `RegisterPage.jsx`: one invoice per row, values in canonical columns, search/filter, Open, CSV export; 30 cols/4 rows; screenshot in `docs/figures/ui_register.png`; PPT + report updated (F87) |
| AWS EC2 deploy path | READY | `deploy/aws_ubuntu_setup.sh` (bash -n OK) + `docs/AWS_DEPLOY.md` for PuTTY/WinSCP; EBS persists data so Supabase is optional; awaiting owner's EC2 instance (F86) |
| Supabase backend readiness | VERIFIED (local stub) | `database/schema.sql` matches `store.py` (JSONB invoices); `rag.py` persists vendor_templates in Supabase with local fallback; full save/patch/spend/template/delete round trip against a local PostgREST stub OK; awaiting live Supabase URL + service_role key (F83) |
| Submission deliverables | VERIFIED | `InvoiceLens_Presentation.pptx` (6 slides, all 5 mail sections + quantified findings), `docs/InvoiceLens_Report.docx` (5 sections + appendix, 5 tables, 2 figures), `docs/figures/`; public GitHub repo `https://github.com/Vivek-01-Jais/invoicelens` pushed via Windows Credential Manager auth (F82) |
| Docs: FACTS (F1–F85), CHANGELOG, DECISIONS, BUILD_LOG.docx (entries 1–38) | VERIFIED | files in `docs/` |

---

## Blockers / pending

- **B1** 30-column schema still labelled DRAFT (owner accepted; refine aliases in docs first).
- **B5 RESOLVED** Field-level accuracy on real/synthetic images measured on 100 documents / 784
  gold values (F84): 0.1926 lenient recall, 0.3363 precision overall; 0.268 recall / 0.528
  precision / 93% auto-accept precision on real labelled invoices (Sparrow). Report both this and
  label-classifier scores (0.9298 variant / 0.5594 unseen wording) — never one without the other.
- **B7** Not deployed live yet (Vercel + Render + Supabase config ready).
- **B8** Deck + report not started (intentional: owner asked to wait for go).
- **B10** Unseen-wording accuracy (~56%) and full-pipeline recall (~19%) are honest limitations,
  not bugs to hide: the training vocabulary has 160 base wordings (27 real), unlabelled receipts
  have no `Label: value` lines, and low-light phone photos lose most text to OCR (see owner's
  `samples/test image.png`, F78). In the app fuzzy aliases, layout hints, safety guards and human
  review carry those cases; ranked improvements are in `notebooks/real_invoice_accuracy.ipynb`.

---

## Exact next action (competition mail checklist: deadline 31 Dec 2026)

1. **Submit via Google Form** (MUST, deadline 31 Dec): `https://github.com/Vivek-01-Jais/invoicelens`
   + `InvoiceLens_Presentation.pptx` (6 slides) + dataset list in README + source code.
2. **Supabase + live deploy** (owner requested): create Supabase Free project (DB + storage), set
   `SUPABASE_URL` / `SUPABASE_KEY` on Render, deploy backend Docker on Render + frontend on Vercel.
3. **ML improvements (one by one, owner's order)**: receipt entity path -> live camera quality meter
   -> table/summary alignment + GSTIN repair -> PaddleOCR fallback benchmark -> more real label wording.
5. Clean state: the 8 older throwaway test records + 1 stray demo record in
   `backend/app/data/invoices.json` were cleared on 30 Dec during API cleanup (the filter command
   deleted all 9, not just the demo record); `vendor_templates.json` (2 learned templates) is
   untouched. History/Dashboard now start empty with the onboarding screen — perfect for a clean
   competition demo. Use **Try sample** + **Confirm & save** to seed a clean demo record.

---

## How to run locally (cmd)

```
set "TESSDATA_PREFIX=D:\DataScience-Project\tools\tessdata"
set "TESSERACT_CMD=C:\Program Files\Tesseract-OCR\tesseract.exe"
cd /d D:\DataScience-Project\backend
"C:\Users\intel\anaconda3\python.exe" -m uvicorn app.main:app --host 127.0.0.1 --port 8000
```
```
cd /d D:\DataScience-Project\frontend
"C:\Program Files\nodejs\npm.cmd" run dev -- --host 127.0.0.1
```

Tests / ML commands (from `backend/`):
- Smoke test: `python -m app.smoke_test` (synthetic invoice, 9/9 fields)
- Retrain + overwrite joblib: `python -m app.field_classifier` (prints variant-split AND unseen-wording accuracy)
- 9-model comparison (both protocols): `python -m experiments.model_comparison`
- Re-execute notebook: open `notebooks/model_comparison.ipynb` in Jupyter, or run via nbclient

Fixtures: `samples/synthetic_invoice.png`, `samples/header_name_invoice.png`.

---

## Layout change log (backend/app/layout.py, 2026-12-20)

- A line splits into key/value only on `:` , a real x-gap (≥14px and ≥2.2× typical gap;
  2-word lines need a digit on the right or ≥42px), or a known multi-word label prefix.
- A continuous phrase stays whole (names are never cut into two fields).
- A header phrase with no label → single `supplier_name` guess (needs_review, 0.66).
- Line right below it (digits/comma) → `supplier_address` guess (needs_review, 0.63).
- A duplicate bare header name is dropped from the review table.
- Schema alias additions: supplier_name += sold by, firm name, vendor name;
  buyer_name += billed to, buyer name (mirrored in docs/SCHEMA.md).
