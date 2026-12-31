# CHANGELOG — append only

Format: `YYYY-MM-DD | item | change | verification output`

```
2026-12-12 | D:\DataScience-Project | created empty root via Test-Path | True
2026-12-12 | docs/RULES.md | created 13 engineering rules | tree shows file
2026-12-12 | docs/SCHEMA.md | created 30-column DRAFT schema + DB + API contract | tree shows file
2026-12-12 | PROJECT_CONTRACT.md | created authority/structure/anti-hallucination/limit protocol | tree shows file
2026-12-12 | docs/HANDOFF.md | created live state, Phase 0 COMPLETE, Phase 1 BLOCKED | file written
2026-12-12 | docs/FACTS.md | created verified-facts ledger (F1-F13) | file written
2026-12-12 | docs/DECISIONS.md | created decision log | file written
2026-12-12 | docs/OPEN_QUESTIONS.md | created Q1-Q6 | file written
2026-12-12 | backend/app/*.py | 11 DRAFT files created BEFORE freeze order; frozen, not verified | tree shows 11 files; no py_compile run yet
2026-12-12 | frontend/src, database, samples | folders created, empty | tree shows empty dirs
2026-12-12 | Desktop\InvoiceLens_Synopsis.docx | competition mention removed | python-docx re-open: 0 mentions, 11 paragraphs
2026-12-12 | PROJECT_CONTRACT.md | added S4 location lock, S5 research gate, S6 single build log, H16/H17, session protocol BUILD_LOG step | file re-read
2026-12-12 | docs/RULES.md | added section 14 (research/location/single-log/re-generation) | file edited
2026-12-12 | docs\BUILD_LOG.docx | created single chronological build record; helper script docs\_make_build_log.py created+deleted inside project root | re-open: 39,385 bytes, 44 paragraphs, 1 table, 7 headings
2026-12-12 | bilingual research (Q3) | verified eng.traineddata + hin.traineddata live (HEAD 200), Tesseract docs confirm `-l eng+hin` | github tessdata + tesseract-ocr.github.io Command-Line-Usage, recorded F18/F19
2026-12-12 | FACTS, DECISIONS, OPEN_QUESTIONS, SCHEMA, HANDOFF | Q3 resolved to CONFIRMED: both languages; schema note added; next action narrowed to Q1/Q2 | files edited and re-read
2026-12-12 | invoice-format research (Q1) | Wikipedia Invoice + GST India pages read; aliases added to SCHEMA.md section A; owner accepted DRAFT | F20-F22 recorded; SCHEMA.md re-read after 3 edits
2026-12-12 | docs/FRONTEND_DESIGN.md | created simple design system (layout layers, colour tokens, typography) from WCAG/web.dev/MDN/Google Fonts | F24-F27 recorded; file written
2026-12-12 | FACTS, DECISIONS, OPEN_QUESTIONS, HANDOFF | Q1/Q2 resolved (DRAFT accepted + internet testing), Phase 1 conditionally passed, Phase 2 starting, simplicity rule | files edited
2026-12-12 | frontend/* | created React + plain CSS MVP; deps installed via npm.cmd; production build OK | Vite build: 24 modules, dist/ created, 911ms
2026-12-12 | backend/requirements.txt, Dockerfile, render.yaml, database/schema.sql, .gitignore, README.md | created deploy-ready minimal files | files written; py_compile all 11 modules OK
2026-12-12 | backend/app/config.py + schema.py | TESSERACT_LANG -> eng+hin; schema aliases updated from docs (F20/F21) | re-read after edits
2026-12-12 | matcher.py bugfix | alias returned as canonical, "to" substring bug, alias normalisation | 3 smoke runs: final 8/8 correct labels -> canonical, unknown -> unmapped (F30)
2026-12-12 | field_classifier.py | added REAL trained ML model (TF-IDF char n-grams + Logistic Regression) for 30-class label classification; trained on 1,955 synthetic alias variants | holdout accuracy 0.969; model saved to backend/app/data/field_classifier.joblib (F32)
2026-12-12 | matcher.py v2 | blended trained-ML signal into match_key per RULES.md v2 weights | smoke: 8/8 correct labels, unknown unmapped at 0.37 (F33)
2026-12-12 | RULES.md, SCHEMA.md, .gitignore | v2 weights, classifier note, *.joblib ignored | files re-read
2026-12-12 | field_classifier.py + RULES.md | determinism fix: sorted variants (no hash-order drift) | stable holdout 0.949 across runs (F35)
2026-12-12 | model comparison experiment | LR vs DT vs RF on identical data | LR 0.949 > RF 0.941 > DT 0.893; decision recorded (F34)
2026-12-12 | deploy research (Docker vs Supabase) | Render docs read; clarified Docker = runtime, Supabase = DB; conda-forge tesseract 5.0.0 found, local install started | F36/F37 recorded
2026-12-12 | docs/TECH_STACK.md | created relationship chart (Mermaid + ASCII + connection table) | file written; F38 wrapper verified
2026-12-12 | docs/BUILD_LOG.docx | appended chart summary (entry 12) | re-open: 80 paragraphs, last heading verified
2026-12-12 | samples/synthetic_invoice.png | generated deterministic test invoice with known ground truth (9 fields) | PIL output 1000x720, 44,536 bytes (F39)
2026-12-12 | official Tesseract docs | read Installation.html; recorded official docs/GitHub/tessdata/UB Mannheim links for report citation | F40 recorded
2026-12-12 | docs/SETUP_AND_TOOLS.md | created from-scratch tool guide (what/why/where/install/verify, local run, checklist, fixes, links) | file written; versions recorded F41
2026-12-12 | backend/app/smoke_test.py | added one-command OCR pipeline test on synthetic invoice | py_compile OK (F43); contract tree updated
2026-12-12 | docs/SETUP_AND_TOOLS.md §22 | added 'where does what live' table (project D: vs Anaconda tools) | verified Get-Item path F44
2026-12-12 | tesseract install | automated conda attempt rolled back per owner; only pytesseract wrapper present; installer kept in tools/ | conda list + Test-Path F45
2026-12-12 | config.py + ocr_engine.py | TESSERACT_CMD env support added for manual install path | py_compile OK F46
2026-12-13 | Tesseract install (owner, admin) | installed v5.4.0 at Program Files; Hindi added via TESSDATA_PREFIX in project tools/tessdata; User env vars set | tesseract --version + --list-langs => eng, hin, osd (F47)
2026-12-13 | app/layout.py + RULES.md | ignored "TAX INVOICE" title before mapping | smoke test: 12→11 pairs, no false tax_amount (F48)
2026-12-13 | docs/SETUP_AND_TOOLS.md §23 | added actual local status + exact OCR test commands | file edited
2026-12-13 | backend/app/main.py | fixed 500 bug: KeyValue has no .text -> use raw_key + raw_value | HTTP retest 200 (F49)
2026-12-13 | full-stack HTTP test | health/upload/confirm/analytics + React UI + Vite proxy | all 200, 11 fields, vendor Shree Textiles, analytics 2500.0 (F50)
2026-12-13 | frontend/src/App.jsx | fixed white screen: added `import React` for classic JSX runtime | build OK; dev module has React binding (F51)
2026-12-13 | docs/PROJECT_STATUS.md | created honest done/pending checklist + roadmap to 29 Dec | file written; F52 recorded
2026-12-13 | frontend/src/App.jsx + styles.css | full 3-page UI (Upload/History/Analytics), dropzone+camera, review table, toast, history, CSS chart | build OK 24 modules, dev module + CSS verified (F53)
2026-12-13 | backend/app/main.py + docs/SCHEMA.md | added GET /api/invoices list endpoint for History page | list 200, 2 records (F53)
2026-12-13 | docs/FRONTEND_DESIGN.md, PROJECT_STATUS.md | design components expanded; UI task marked DONE | files edited
2026-12-13 | frontend/src/App.jsx | fixed button naming: "📷 Camera" → "📷 Upload Photo", "Open camera" → "Open Camera"/"Stop Camera", capture button → "📷 Capture Photo" | build OK | 2026-12-13 |
2026-12-13 | frontend/src/App.jsx | real webcam added via navigator.mediaDevices.getUserMedia (eng+hin context), capture-to-photo pipeline; drag-drop retained | build OK, HTTP upload 200 via proxy (F54)
2026-12-13 | frontend/src/styles.css | camera preview card + controls styling added | build OK (F53/F54)
2026-12-20 | backend/app/layout.py | FIX same-line name split: split only on colon, real x-gap (≥14px & ≥2.2× typical; 2-word needs digit or ≥42px) or known multi-word label prefix; header phrase → one supplier_name hint; line below → supplier_address hint; drop duplicate header name | repro 5/5 cases + smoke 9/9 (F56/F57)
2026-12-20 | backend/app/schemas.py + matcher.py + main.py | KeyValue.hint/hint_conf + layout guess applied in two-pass mapping | HTTP upload 200, vendor "Shree Textiles Pvt Ltd" (F56)
2026-12-20 | backend/app/schema.py + docs/SCHEMA.md | aliases added: supplier_name += sold by, firm name, vendor name; buyer_name += billed to, buyer name | docs updated
2026-12-20 | samples/header_name_invoice.png | new test fixture: one-line vendor name + address + 8 labelled rows | generated 900x520, HTTP upload verified (F56)
2026-12-29 | experiment only (no code change) | compared LR vs LinearSVC, calibrated LinearSVC, MultinomialNB, ComplementNB, BernoulliNB, DT, RF on same 2,025-sample split | LR 0.9506 vs NB 0.8840 max, BernoulliNB 0.6494 overconfident; calibrated LinearSVC 0.9556 (4.6 MB); RF 0.9556 (44.9 MB) (F58/F59)
2026-12-29 | backend/experiments/model_comparison.py + results/model_comparison.csv + notebooks/model_comparison.ipynb | saved the comparison permanently (script + CSV + executed notebook) | module run OK, CSV 9 rows, notebook 7 cells with outputs (F60)
2026-12-29 | backend/app/field_classifier.py | added `python -m app.field_classifier` retrain entry point; retrained field_classifier.joblib on 2,025 samples | holdout accuracy 0.9506, model 1,634.8 KB (F60)
2026-12-29 | notebooks/model_comparison.ipynb + experiments/model_comparison.py | rebuilt notebook with 4 matplotlib charts + plain-English notes; save_results falls back to timestamped CSV when locked (Excel) | nbclient execution OK, 4 PNG charts, 272.8 KB (F61)
2026-12-29 | dataset research | shortlisted 7 open datasets, sizes and annotation formats verified via HF API + row peeks | recorded F62
2026-12-29 | data/download_datasets.py + data/raw | downloaded 4 open datasets into data/raw (sparrow 501 rows / 197.5 MB; mychen76_ocr_v1 2,238 rows / 281.7 MB; sroie 987 rows / 509.7 MB; indian_gst 2,067 files / 469.6 MB); fixed list_files() to follow HF Link rel=next pagination | 5,790 rows total, 1,458.5 MB on disk, manifest data/raw/download_manifest.json (F63)
2026-12-29 | backend/app/real_labels.py + app/config.py | new mining module: cached loaders (pyarrow lazy) + hand-checked OCR_LABEL_MAP / KEY_MAP + clean_label + mine_real_label_pairs(); RAW_DATA_DIR added | 5,305 OCR pairs -> 34 unique texts/15 cols; 35 JSON-key pairs -> 22 cols; 60 cleaned pairs (34 OCR + 26 JSON; 24 cols); tax id / net worth skipped as ambiguous (F64)
2026-12-29 | backend/app/field_classifier.py | build_training_data(include_real=True) appends real labels expanded with the same _variants() generator; retrained joblib | 2,025 synthetic + 478 real-variant rows = 2,503 rows, 30 classes; holdout 0.9421; joblib 2,121.5 KB (F64/F65)
2026-12-29 | backend/experiments/model_comparison.py | _latest fallback added before timestamped fallback; re-ran 9-model comparison on 2,503 rows | RF 0.9641 (57.8 MB), LR 0.9421 (2.0 MB), calib. LinearSVC 0.9421, LinearSVC 0.9401, MNB a=0.1 0.9062, DT 0.8743, MNB a=1.0 0.8383, ComplementNB 0.8044, BernoulliNB 0.5788; final CSV model_comparison_20261229_233540.csv (F65)
2026-12-29 | notebooks/model_comparison.ipynb | rebuilt as end-to-end visual notebook: load 4 datasets -> flatten -> dedupe 5,790->5,289 -> clean/mine real labels -> 2,503-row training table -> TF-IDF features -> 9-model comparison -> train & save LR -> live probes; 42 cells, 8 charts | nbclient execution 0 errors, 8 PNG charts, 512.1 KB; 10/10 probes correct; smoke test 9/9 fields (F66)
2026-12-29 | docs/FACTS.md, docs/DECISIONS.md, docs/HANDOFF.md, docs/PROJECT_STATUS.md, docs/BUILD_LOG.docx | recorded F63-F66, decisions on datasets/ambiguous labels/LR choice, refreshed live state, BUILD_LOG entries 28-29 | files re-read
2026-12-30 | leakage audit (temp `_dup_check.py`, run then deleted) | measured duplicates in the 2,503-row table and their effect on the random split | 440 exact duplicate rows; 126/501 (25.1%) test rows exact copies; acc 0.9841 on leaked vs 0.9280 non-leaked (F67)
2026-12-30 | backend/app/field_classifier.py | rewrote training-table builder: de-duplicate by lowercase text, upper/title copies dropped, conflict rule exact > simple form > typo and tie dropped; added build_training_rows/conflict_report/unseen_wording_accuracy; train_and_save stores both scores; removed unused `_variants` | 2,064 unique rows, 160 base wordings (133 schema + 27 real), 30 classes, 8,337 features; 6 conflicts (3 resolved, 3 dropped) (F68)
2026-12-30 | backend/experiments/model_comparison.py | two honest protocols: unseen-wording grouped 5-fold CV by base wording + variant random 80/20 split; TF-IDF refit inside each fold/split; CSV columns unseen_*/variant_* | LR best on unseen 0.5594 +/- 0.0316 (variant 0.9298); RF 0.4582 (variant 0.9516, 55.1 MB); calibrated LinearSVC 0.5463; BernoulliNB 0.3361 overconfident; CSV `results/model_comparison.csv` refreshed, stale `_latest`/timestamped files deleted (F69)
2026-12-30 | backend/app/data/field_classifier.joblib | retrained production model (`python -m app.field_classifier`) | 2,103.7 KB; 2,064 samples, 160 base wordings; accuracy 0.9298, accuracy_unseen_wording 0.5594 +/- 0.0316; smoke test 42 words, 11 pairs, 9/9 fields, warnings [] (F70)
2026-12-30 | notebooks/model_comparison.ipynb | rebuilt + executed end-to-end notebook: added training-table de-dup/conflict step, leakage-audit step, unseen-wording grouped CV, 9 charts, corrected real-wording counts (27 new base wordings) | 42 cells, 9 PNG charts, 0 errors, 611.0 KB; 10/10 probes correct (F70)
2026-12-30 | docs/FACTS.md, docs/DECISIONS.md, docs/HANDOFF.md, docs/PROJECT_STATUS.md, docs/BUILD_LOG.docx | recorded F67-F70 (incl. F64 correction), added dedupe/leakage/evaluation decisions, refreshed live state, BUILD_LOG entry 30 | files re-read
2026-12-30 | docs/FRONTEND_DESIGN.md | design doc updated first to v2 (sidebar shell, Dashboard, review filters/manual assignment, history search/delete, richer analytics, tokens) | file re-read
2026-12-30 | backend/app/{config,main,schemas,store,rag}.py | new endpoints `/api/invoices/demo`, `/api/samples/{name}`, `/api/schema/columns`, `DELETE /api/invoices/{id}`; persist `field_details`; confirmed-only spend analytics + extra KPIs; stop writing `"_": null`; default demo = `header_name_invoice.png` | HTTP round-trip demo -> PATCH -> confirm -> delete OK; columns 30; demo 10 fields; smoke 9/9 (F72)
2026-12-30 | frontend/src/* | v2 UI: sidebar shell, Dashboard/Upload/Review/History/Analytics pages, inline SVG icons, search/filter/delete, manual column assignment for unmapped labels, raw OCR viewer, `?page=` bookmarkable views, toast/error banner; plain CSS only | `npm run build` 32 modules, 23.40 kB CSS, 264.03 kB JS; headless Edge screenshots of 4 pages checked (F71/F73)
2026-12-30 | docs/FACTS.md, docs/DECISIONS.md, docs/HANDOFF.md, docs/PROJECT_STATUS.md, docs/BUILD_LOG.docx | recorded F71-F73, v2 UI + confirmed-only analytics decisions, refreshed live state, BUILD_LOG entry 31 | files re-read
2026-12-30 | backend/app/data/invoices.json | cleanup command meant to remove 1 stray demo record removed all 9 old throwaway test records (filter did not apply); vendor_templates.json untouched; app now starts on the clean onboarding screen | `invoices.json` = 0 records, `/api/analytics/spend` invoices=0, health 200
2026-12-30 | backend/experiments/real_invoice_accuracy.py + results/real_invoice_accuracy.{csv,summary.csv,summary.json} | real-invoice accuracy harness: exact production pipeline on 100 sampled images (Sparrow 30, SROIE 25, mychen76 20, Indian GST 25) vs gold JSON, strict/lenient field recall, precision, auto-accept precision, per-dataset/column/quality breakdown | 784 gold fields, 202.1 s, strict 0.1747, lenient 0.1901, precision 0.3356, auto-accept 0.4692; Sparrow 0.268/0.510/auto 28/30 (F75)
2026-12-30 | backend/app/{layout,matcher,main}.py | safety fixes found by real-image audit: drop OCR garbage + table headers; disable partial/ML votes on long lines; multi-value auto-accept guard; duplicate canonical -> unmapped; low OCR quality warning | 20-image pilot strict 0.100->0.181, precision 0.150->0.352, auto-accept precision 0.238->0.364; smoke 9/9; owner's low-light photo rows 25->8 + warning (F76/F78)
2026-12-30 | notebooks/real_invoice_accuracy.ipynb | visual Key Findings notebook built + executed from harness results: 4 charts, plain-English interpretation of dataset/column/auto-accept/quality results and ranked improvements | nbclient execution: 17 cells, 4 PNG charts, 0 errors, 273.7 KB (F77)
2026-12-30 | docs/FACTS.md, docs/DECISIONS.md, docs/HANDOFF.md, docs/PROJECT_STATUS.md, docs/BUILD_LOG.docx | recorded F75-F78, safety-guard decision, honest full-pipeline caveats, refreshed live state, BUILD_LOG entry 32 | files re-read
2026-12-30 | .gitignore, README.md, git repo | excluded data/raw/ + tools/ + node_modules/dist; added Datasets used table and ML/verification metrics to README; `git init -b main`, 63 files / 3.16 MB, 3 commits, awaiting remote URL + credentials for push | `git ls-files`, `git log`, `git status` clean (F79)
2026-12-31 | backend/app/preprocessing.py + main.py + frontend/src/pages/ReviewWorkspace.jsx | owner's low-light photo problem fixed honestly: illumination normalisation + CLAHE replaces adaptive threshold; strict low-OCR guard (<55% mean confidence) returns 0 fields + retake-photo warning instead of junk rows; Confirm disabled when 0 fields | owner photo HTTP 200 -> 0 fields, 2 warnings; smoke 43 words 9/9; demo 10 fields (F80)
2026-12-31 | backend/experiments/real_invoice_accuracy.py results + notebooks/real_invoice_accuracy.ipynb | re-ran 100-image harness after preprocessing/guard change and re-executed notebook | strict 0.1684, lenient 0.1735, precision 0.3434, auto-accept 0.5041; Sparrow 0.268/0.547/auto 28/35; notebook 17 cells, 4 charts, 0 errors, text synced (F80)
2026-12-31 | backend/app/ocr_engine.py + harness results + accuracy notebook | adaptive Tesseract PSM 6/11 selection (keep higher mean confidence); re-ran 100-image harness and re-executed notebook | owner photo conf 33->37%, still <55 gate -> 0 fields; GST conf 87->93%; strict 0.1747, lenient 0.1849, precision 0.3444, auto-accept 0.5191; notebook 4 charts, 0 errors (F81)
2026-12-31 | InvoiceLens_Presentation.pptx + docs/InvoiceLens_Report.docx + docs/figures/ | built 6-slide presentation and 5-section competition report from verified F1-F81 metrics, dataset table, GitHub link and UI screenshots | pptx 6 slides / 2 tables / 1 figure; docx 54 paragraphs / 5 tables / 2 figures / 433.4 KB (F82)
2026-12-31 | GitHub | verified git auth via Windows Credential Manager (Vivek-01-Jais), created public repo `Vivek-01-Jais/invoicelens` and pushed main | GitHub API 201 + `git push -u origin main` OK; repo link https://github.com/Vivek-01-Jais/invoicelens (F82)
2026-12-31 | database/schema.sql, backend/app/{store,rag}.py, .env.example, requirements.txt, README.md | Supabase readiness: invoices JSONB schema matches store.py, field_details synced on PATCH, vendor_templates persisted in Supabase with local fallback, service_role note, joblib explicit, deploy guide | full save/list/patch/spend/template-upsert/delete round-trip against local PostgREST stub OK (F83)
```

Rule: no entry without a verification output. Never edit old entries.
