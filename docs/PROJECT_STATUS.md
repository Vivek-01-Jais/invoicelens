# InvoiceLens — Project Status (updated 2026-12-30)

> Honest status: **working MVP + end-to-end ML pipeline on open datasets complete, leakage-audited
> and fixed; competition submission NOT complete.** Scope estimate ~70% (subjective, based on the
> competition mail). Deadlines (owner): submission **31 Dec 2026** · centre viva 7–10 Jan 2027 ·
> national 15 Jan 2027.

## ✅ DONE (verified)

| Area | What | Evidence |
|------|------|----------|
| Data pipeline | OCR → layout → hybrid matcher → validator, bilingual `eng+hin` | F47/F48 |
| Layout fix | One-line vendor name stays one field | F56/F57 |
| Open datasets | 4 datasets in `data/raw/`: Sparrow 501 rows, mychen76 OCR v1 2,238 rows, SROIE 987 rows, Indian GST 2,064 metadata rows (1,458.5 MB) | F63 |
| Real label mining | `app/real_labels.py`: 60 cleaned real label pairs (34 OCR + 26 gold JSON key, 24 columns), 27 new base wordings (33 already schema aliases); ambiguous labels skipped | F64/F68 |
| Leakage audit | Old 2,503-row table had 440 exact duplicate rows and 126/501 (25.1%) test rows were exact copies of a train row (98.4% vs 92.8% accuracy). Fixed | F67 |
| Training table | `build_training_rows()`: 2,064 unique rows, 160 base wordings (133 schema + 27 real), 30 classes, 8,337 features; every text unique; 3 conflict texts resolved by exact alias, 3 ambiguous dropped | F68 |
| Trained ML | 30-class TF-IDF char 2–5 + LogisticRegression C=4 on 2,064 rows; **variant split 0.9298** (known wordings + typos) and **unseen-wording grouped 5-fold CV 0.5594 ± 0.0316** (honest new-wording score); joblib 2,103.7 KB | F69/F70 |
| Model comparison | 9 models on both protocols; LR best on the honest unseen-wording score (0.5594) at 1.96 MB; RF best on variant split (0.9516) but 55.1 MB and drops to 0.4582 on unseen wordings; BernoulliNB/DT badly overconfident (conf 0.97/1.00 vs acc 0.34/0.40) | F69 |
| Visual notebook | `notebooks/model_comparison.ipynb` end-to-end: 42 cells, 9 charts, 0 errors, 10/10 probes correct; includes de-dup step, leakage-audit table, grouped CV, confidence-honesty chart | F70 |
| Results CSV | `backend/experiments/results/model_comparison.csv` refreshed 2026-12-30 (canonical, 9 rows × 14 cols, unseen_*/variant_*); stale copies deleted | F69 |
| Frontend v2 | Dark sidebar shell + Dashboard/Upload/History/Analytics, inline SVG icons, KPIs, charts, review filters + manual column assignment + raw OCR viewer, history search/filter/delete, sample-invoice demo, `?page=` links; plain CSS only; build 32 modules, 0 errors, 5 screenshots checked | F71/F73 |
| Feature endpoints | `POST /api/invoices/demo`, `GET /api/samples/{name}`, `GET /api/schema/columns` (30), `DELETE /api/invoices/{id}`; `field_details` persisted; confirmed-only spend analytics | F72 |
| Real-invoice accuracy harness | 100 images / 784 gold values: strict recall 0.1798, lenient 0.1926, precision 0.3363, auto-accept precision 0.5191; Sparrow 0.268/0.528/auto 28/30; + visual notebook (17 cells, 4 charts) | F75/F77/F80/F81/F84 |
| Receipt entity path | `app/receipts.py`: needs_review hints for unlabelled bills, SROIE recall 8% -> 14%; smoke 9/9 | F84 |
| OCR safety guards | Illumination normalisation + CLAHE; adaptive Tesseract PSM 6/11; garbage/table-header filter, long-line partial+ML block, multi-value auto-accept block, duplicate canonical -> unmapped, low-quality guard (0 fields + retake warning); smoke 9/9 | F76/F78/F80/F81 |
| RAG | vendor templates learned from confirmed records | code + docs |
| Backend API | health, upload, demo, list, get, patch, confirm, delete, analytics — all 200 over HTTP | F50/F72 |
| Storage | Supabase schema.sql + local JSON fallback | files |
| Deploy config | Dockerfile, render.yaml, Vercel-ready Vite build | files |
| Submission deck + report | `InvoiceLens_Presentation.pptx` (6 slides, 5 mail sections), `docs/InvoiceLens_Report.docx` (5 sections + appendix), `docs/figures/` | F82 |
| GitHub repo | Public repo `https://github.com/Vivek-01-Jais/invoicelens` created + pushed via Windows Credential Manager auth | F82 |
| Supabase readiness | `invoices` JSONB schema + `vendor_templates` persistence verified via local PostgREST stub; live project credentials still needed | F83 |
| AWS EC2 deploy path | `deploy/aws_ubuntu_setup.sh` + `docs/AWS_DEPLOY.md` ready for PuTTY/WinSCP; EBS persists data so Supabase optional | F86 |
| Camera quality meter | Live brightness + Laplacian sharpness check warns Too dark / Blurry before OCR (calibrated on real photos) | F85 |
| 30-column Register | `GET /api/register` + Register page: one invoice per row, values in canonical columns, search/filter + CSV export; PPT & report updated | F87 |
| Docs | contract, rules, schema, tech chart, setup guide, single Word BUILD_LOG (entries 1–35) | docs/ |

## ⌛ PENDING for competition (mail requirements + ML backlog)

| # | Missing item | Priority | Effort |
|---|--------------|:---:|:---:|
| 1 | **GitHub repository**: push complete project + dataset list and submit repo link through the competition Google Form | 🔴 MUST | 0.5 day |
| 3 | **6-slide presentation** (mail: not more than 5-6 slides) + **report** covering Problem Statement, Overall Solution Approach, Key Findings, Further Improvements, Justification — only after owner says go | 🔴 MUST | 1-2 days |
| 4 | **Deploy live** on Vercel + Render + optional Supabase, capture screenshots for slides | 🟠 HIGH | 1 day |
| 5 | **ML backlog**: non-invoice guard, correction→retrain feedback loop, line-item extraction, value normalisation (dates/amounts), PDF + multi-page, duplicate invoice warning, Hindi invoice sample; more real label wording (OCR Indian GST images) to raise unseen-wording accuracy | 🟡 MED | 2-3 days |
| 6 | **Automated test suite** (pytest) beyond smoke_test.py | 🟡 NICE | 1 day |
| 7 | README/resume polish + screenshots | 🟡 NICE | 0.5 day |

## 📅 Roadmap to submission (deadline 2026-12-31)

```
29 Dec  ML pipeline + end-to-end notebook done (F63-F66)
30 Dec  leakage audit + dedupe fix + honest evaluation + frontend v2 + feature endpoints (F67-F73)
30 Dec  real-invoice accuracy harness (100 images) + safety guards + accuracy notebook (F75-F78)
30-31  GitHub push + form link; deploy (Render + Vercel)
31 Dec  6 slides + report (5 mail sections); buffer, polish, final checks (only after owner says go)
7-10 Jan centre viva · 15 Jan national round
```

## 🎯 Definition of done (competition)

- [x] GitHub repo pushed: `https://github.com/Vivek-01-Jais/invoicelens` (submit link via Google Form)
- [x] 6 slides ready (`InvoiceLens_Presentation.pptx`: problem → approach → findings → impact)
- [x] Report with all 5 mail sections, real metrics (`docs/InvoiceLens_Report.docx`)
- [x] ML pipeline: datasets → cleaning → features → comparison → saved model → notebook
- [x] Label-classifier leakage audit + honest unseen-wording evaluation
- [x] Field-level accuracy table from real/synthetic invoice images (100 docs, 784 gold values)
- [ ] Code repo clean + README + requirements
- [ ] Live URL or reproducible local demo
- [x] Honest limitations + next steps

## ⚠️ Honest caveats to present

- Label-classifier accuracy: **0.9298 variant split** (same wording family + typos on both sides)
  and **0.5594 ± 0.0316 grouped 5-fold CV by base wording** (new wordings) both measure **label
  classification only** (label text → column).
- Full-pipeline field accuracy on 100 images / 784 gold values: **0.1798 strict / 0.1926 lenient
  recall, 0.3363 precision**; on real labelled invoices (Sparrow) **0.268 recall / 0.528 precision /
  93% auto-accept precision**. Unlabelled receipts (~1–7%), line-item vs total tax ambiguity and
  low-light phone photos are the main gaps; low-quality photos now return 0 fields + a retake
  warning instead of junk. Report all three views honestly — human review is core.
- Vocabulary is small: 160 base wordings, only 27 from real data. A new vendor wording is often
  misread by the classifier alone — the app relies on fuzzy alias matching, layout hints and
  human review for those.
- Handwritten invoices not supported in v1 (documented, not hidden).
- Indian GST invoices are **synthetic** (no public labelled real Indian GST dataset exists);
  Sparrow/mychen76/SROIE are real but mostly US/EU/receipt layouts (Tax Id, IBAN, VAT).
- Render free tier sleeps after 15 min idle (health ping needed).
- Single-user scope in v1 (no auth yet).
