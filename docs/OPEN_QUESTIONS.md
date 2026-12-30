# OPEN QUESTIONS — owner inputs pending

Answer these to unlock Phase 1. Mark answers as CONFIRMED in DECISIONS.md and update SCHEMA.md.

| # | Question | Why needed | Status |
|---|----------|-----------|--------|
| Q1 | What are the **exact 30 columns** of your master register? | Section A of SCHEMA.md is a DRAFT; code must match reality | ✅ Owner accepted web-derived DRAFT for now (F22); refine later |
| Q2 | Please place **3–5 anonymised invoice images** in `samples\` | Needed to tune aliases, layout rules and measure accuracy | ✅ Testing via internet invoices agreed (F23); owner samples welcome but not blocking |
| Q3 | Invoice language: **English only, Hindi only, or both?** | Sets `TESSERACT_LANG` | ✅ CONFIRMED: **both** → `eng+hin` (owner 2026-12-12; F18/F19 verified) |
| Q4 | Do you need **line items** (qty/rate per item) or only **header totals**? | Decides whether `line_items` table is populated in v1 | BLOCKED |
| Q5 | Should the app have **login/auth**, or single-user open access? | Decides Supabase Auth usage | BLOCKED |
| Q6 | Confirm submission deadline **2026-12-29** and report format | Work planning | DRAFT |
