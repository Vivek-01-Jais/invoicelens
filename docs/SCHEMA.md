# InvoiceLens — Data & System Schema (v1.0, DRAFT)

> Status: **owner-approved DRAFT**. Owner asked to derive fields from public invoice formats now
> and refine later. Research sources: Wikipedia "Invoice" (header/body/footer structure) and
> Wikipedia "Goods and Services Tax (India)" (HSN, CGST/SGST/IGST) — see FACTS.md F20/F21.
> Everything below is the contract between OCR, matcher, database and frontend.
> A trained ML classifier (`backend/app/field_classifier.py`) maps detected label text to one of
> these 30 canonical columns; it is trained on synthetic variants of the aliases in section A.

---

## A. Master schema — 30 canonical columns (DRAFT)

`#` | `canonical` | Aliases (detected labels) | Type | Validation
---|---|---|---|---
1 | `invoice_no` | bill no, inv no, invoice number, invoice no, voucher no, tax invoice no | str | non-empty
2 | `invoice_date` | date, bill date, dated, invoice dt, invoice date | date | known date format
3 | `supplier_name` | party name, vendor, seller, from, company name, supplier name, sold by, firm name, vendor name | str | non-empty
4 | `supplier_gstin` | gst no, gstin, supplier gstin, gst number, vat number, tax registration number | gstin | 15-char GSTIN
5 | `supplier_address` | address, party address, seller address, seller contact information | str | —
6 | `buyer_name` | billing name, customer, buyer, bill to, billed to, buyer name | str | —
7 | `buyer_gstin` | customer gstin, buyer gst | gstin | 15-char GSTIN
8 | `buyer_address` | ship to, delivery address, buyer address | str | —
9 | `hsn_code` | hsn, hsn code, sac code | str | —
10 | `item_description` | description, particulars, item, product, goods, goods/services, product description | str | —
11 | `quantity` | qty, quantity, pcs, units | float | > 0
12 | `unit` | unit, uom, per | str | —
13 | `rate` | rate, price, unit price, rate per, price per unit | money | > 0
14 | `amount` | amount, value, line total, amount owed, total price | money | qty × rate check
15 | `discount` | discount, disc, discount amt | money | —
16 | `taxable_value` | taxable value, taxable amount, base amount | money | —
17 | `cgst_rate` | cgst rate, cgst %, cgst percent | float | 0–50
18 | `cgst_amount` | cgst amt, cgst | money | —
19 | `sgst_rate` | sgst rate, sgst %, sgst percent | float | 0–50
20 | `sgst_amount` | sgst amt, sgst | money | —
21 | `igst_rate` | igst rate, igst %, igst percent | float | 0–50
22 | `igst_amount` | igst amt, igst | money | —
23 | `cess_amount` | cess, cess amt | money | —
24 | `tax_amount` | total tax, tax amount, gst total, tax amounts, vat | money | —
25 | `subtotal` | sub total, subtotal, net amount | money | —
26 | `grand_total` | grand total, total payable, amount payable, invoice total, total, total amount due | money | >= amount
27 | `total_quantity` | total qty, total pieces | float | —
28 | `payment_terms` | payment terms, terms, credit days, payment due date, credit terms, due date | str | —
29 | `payment_mode` | payment mode, paid by, mode of payment, payment details, bank account | str | —
30 | `remarks` | remarks, note, narration, vehicle no, lr no, shipping information | str | —

**Rules:** 30 exactly; absent fields remain empty; no guessing.

---

## B. Extracted field schema (what OCR sends to UI)

```json
{
  "canonical": "invoice_no",
  "raw_key": "Bill No",
  "raw_value": "INV-2026-45",
  "confidence": 0.91,
  "status": "auto_accepted",
  "method": "fuzzy+semantic+prior"
}
```

**Status values:** `auto_accepted` · `needs_review` · `unmapped`

---

## C. Invoice record schema (stored object)

```json
{
  "id": "9f1c...uuid",
  "vendor": "Shree Textiles",
  "fields": {
    "invoice_no": "INV-2026-45",
    "invoice_date": "2026-12-03",
    "grand_total": "24500.00"
  },
  "warnings": ["supplier_gstin: invalid GSTIN format"],
  "raw_text": "Bill No : INV-2026-45 Date : 03/12/26 ...",
  "status": "extracted",
  "created_at": "2026-12-12T10:22:31Z"
}
```

**Status values:** `extracted` → `confirmed`

---

## D. Database schema (Supabase / Postgres)

### `vendors`
| Column | Type | Rule |
|---|---|---|
| id | uuid PK | generated |
| name | text UNIQUE | vendor display name |
| gstin | text | nullable |
| aliases_json | jsonb | alternative names |
| created_at | timestamptz | default now() |

### `invoices`
| Column | Type | Rule |
|---|---|---|
| id | uuid PK | client generated |
| vendor_id | uuid FK → vendors.id | nullable |
| vendor | text | denormalised for speed |
| file_path | text | Supabase Storage path |
| raw_text | text | immutable |
| grand_total | numeric | derived from fields |
| status | text | `extracted` / `confirmed` |
| created_at | timestamptz | default now() |

### `invoice_fields`
| Column | Type | Rule |
|---|---|---|
| id | uuid PK | generated |
| invoice_id | uuid FK → invoices.id | ON DELETE CASCADE |
| canonical | text | one of the 30 |
| raw_key | text | OCR label |
| raw_value | text | OCR value |
| confidence | numeric | 0–1 |
| status | text | match status |
| UNIQUE | (invoice_id, canonical) | no duplicate columns |

### `line_items`
| Column | Type | Rule |
|---|---|---|
| id | uuid PK | generated |
| invoice_id | uuid FK → invoices.id | cascade |
| description | text | — |
| quantity | numeric | — |
| rate | numeric | — |
| amount | numeric | — |

### `vendor_templates` (RAG store)
| Column | Type | Rule |
|---|---|---|
| id | uuid PK | generated |
| vendor | text | template key |
| field_map_json | jsonb | canonical → value |
| updated_at | timestamptz | confirmed records only |

### `audit_log` (append-only)
| Column | Type | Rule |
|---|---|---|
| id | uuid PK | generated |
| invoice_id | uuid FK | — |
| field | text | canonical name |
| old_value | text | — |
| new_value | text | — |
| changed_at | timestamptz | default now() |

**Indexes:** `invoices(created_at)`, `invoice_fields(invoice_id)`, `vendor_templates(vendor)`.

---

## E. API schema

| Method | Endpoint | Request | Response |
|---|---|---|---|
| GET | `/health` | — | `{status, service}` |
| POST | `/api/invoices/upload` | multipart `file` | Invoice record + `field_details[]` |
| GET | `/api/invoices` | `?limit=100` | list of recent invoice records (for History page) |
| GET | `/api/invoices/{id}` | — | Invoice record |
| PATCH | `/api/invoices/{id}/fields/{field}` | `{"value": "..."}` | updated record |
| POST | `/api/invoices/{id}/confirm` | — | confirmed record |
| GET | `/api/analytics/spend` | — | `{vendor_totals, invoices}` |

---

## F. Confidence state machine

```
no match       -> confidence 0.00 -> unmapped     -> review [RED]
weak match     -> 0.62 - 0.82    -> needs_review -> review [YELLOW]
strong match   -> >= 0.82        -> auto_accepted-> stored  [GREEN]
duplicate key  -> any            -> needs_review -> review [YELLOW]
confirm action -> any            -> confirmed    -> template learned
```

---

## G. Vendor template JSON (RAG shape)

```json
{
  "Shree Textiles": {
    "vendor": "Shree Textiles",
    "field_map": {"invoice_no": "INV-2026-45", "grand_total": "24500.00"},
    "similarity": 1.0
  }
}
```

Retrieval: TF-IDF cosine over `vendor + field keys`; top 3; ignore score < 0.1.

---

## H. Data flow

```
image -> preprocess -> OCR(words+boxes) -> layout(pairs)
      -> matcher(fuzzy+semantic+prior) -> validator(warnings)
      -> InvoiceRecord -> store (Supabase / local JSON)
      -> React review -> confirm -> vendor_templates (learning)
      -> analytics
```

---

## I. Open items (owner input needed)

1. **Exact 30 business columns** (replace section A draft).
2. **3–5 sample invoices** (anonymised) to tune aliases and layout rules.
3. ~~Language mix?~~ **CONFIRMED: both English + Hindi** → `TESSERACT_LANG="eng+hin"`.
   Requires `eng.traineddata` + `hin.traineddata` (F18); bilingual flag verified (F19).
   Hindi aliases (e.g. "बिल नंबर") must be added to section A before Phase 2.
4. Confirm whether line items or only header totals matter for the ledger.
