# InvoiceLens — Frontend Design (simple, research-backed)

> Goal: clean, fast, resume-worthy UI. No component library, no Tailwind — just React + plain CSS.
> Sources: WCAG 2.2 SC 1.4.3 (F24), web.dev Typography (F25), MDN CSS Grid (F26), Google Fonts (F27).
> **v2 (2026-12-30):** owner said v1 looked plain — new app shell, dashboard, richer review/history/analytics.

## 1. Layout (layers)

| Layer | Rule |
|-------|------|
| App shell | Left dark sidebar (260px: brand + 4 nav items + engine-status card) + right content column; collapses to a top bar under 900px |
| Top bar | Page title + one-line subtitle (left) · workspace chip + primary "New invoice" button (right) |
| Pages | Dashboard (new default) · Upload · **Register** · History · Analytics — React state, no router, bookmarkable `?page=` |
| Review workspace | Two panes via CSS Grid: left = invoice image (5/12, sticky), right = field table (7/12); single column on mobile |
| Spacing | 8px scale: 8 / 16 / 24 / 32; gap 16px between cards |
| z-index | base 0 → panels 1 → sticky header/bar 10 → modal 100 → toast 200 |
| Sticky | Top bar stays visible; Confirm bar sticks to the bottom of the review pane |

## 2. Color (accessible, minimal)

| Token | Hex | Use |
|-------|-----|-----|
| background | `#F4F6FB` | page |
| surface | `#FFFFFF` | cards, tables |
| sidebar | `#0B1220` → `#111C34` | app shell gradient |
| primary | `#4338CA` (hover `#3730A3`) | buttons, active nav, chart bars, focus ring |
| primary-soft | `#EEF2FF` | icon tiles, active chips, subtle fills |
| ink | `#0F172A` | body text, headings |
| muted | `#64748B` | secondary labels |
| line | `#E2E8F0` | borders, dividers |
| green | `#047857` on `#ECFDF5` | auto_accepted ✓ / confirmed |
| amber | `#B45309` on `#FFFBEB` | needs_review ! / warnings |
| red | `#BE123C` on `#FFF1F2` | unmapped ✕ / errors / delete |

- Contrast: normal text ≥ **4.5:1**, large text (≥18pt / ≥14pt bold) ≥ **3:1** (WCAG AA).
- **Never colour alone** — always status word + symbol (✓ / ! / ✕).
- 60% neutral background/surface · 30% primary/sidebar · 10% semantic accents.

## 3. Typography

- Fonts: **Inter** (Latin) + **Noto Sans Devanagari** (Hindi) via Google Fonts, `font-display: swap`.
- Scale: 12 / 13 / 14 / 16 / 18 / 24 / 32 px. Body 15–16px, table 14px, labels 12px.
- `line-height: 1.5` (unitless). Prose `max-inline-size: 66ch` (45–75 char comfortable range).
- Headings: page title `clamp(1.4rem, 1.1rem + 1vw, 1.9rem)`; card title 16px/600.
- Numbers use `font-variant-numeric: tabular-nums`.

## 4. Pages & components

**Sidebar:** gradient logo tile + InvoiceLens + tagline; nav items with inline SVG icons and active
pill; bottom card shows engine status (OCR `eng+hin`, 30-class classifier, local JSON store) and
version. No external icon font.

1. **Dashboard (new default)** — hero banner with two CTAs (Upload invoice / Try sample invoice);
   four KPI cards (invoices processed, total spend from confirmed invoices, average invoice value,
   vendor templates learned); recent invoices list (click opens the record); vendor spend bars;
   status-mix donut; 4-step pipeline strip (OCR → Layout → Matcher → Review). Onboarding empty
   state with 3 steps when there are no records yet.
2. **Upload page** — left card: big dropzone (drag-over highlight) + file picker; selected-file bar
   with thumbnail and size; buttons: Choose file · Open camera · Try a sample invoice · Clear;
   primary Extract fields button with loading state. Right card: "How it works" 3 steps.
   **Real webcam** via `navigator.mediaDevices.getUserMedia({video:{facingMode:'environment'}})`
   (MDN: secure context required — localhost qualifies; browser permission prompt appears).
   On click: live `<video>` preview → Capture photo draws to canvas → `toBlob()` → `File`
   → same pipeline as an uploaded photo. Errors (NotAllowedError/NotFoundError) show a readable
   message and the user can fall back to file upload.
   **Review workspace (after extraction or opening a record):**
   - left: image preview (`object-fit: contain`, "Open full size" link), warnings list, raw OCR
     text in a collapsible `<details>`; when a history record has no stored image, an honest
     placeholder is shown instead of a blank pane;
   - right: status filter chips with counts (All / Needs review / Accepted / Unmapped), field
     table: Register column (pretty label, or an "Assign column…" select for unmapped rows) ·
     Detected as (raw label + method tags such as ML / fuzzy / layout) · editable Value input ·
     Confidence % + coloured bar · Status pill;
   - bottom: sticky Confirm bar with "N to review · M edited" and Confirm & save; after confirm a
     success banner says the vendor template was updated.
3. **Register page (30-column data sheet)** — one invoice per row, one cell per canonical column
   from `GET /api/register`; sticky Vendor / Bill no / Status identity columns, horizontally
   scrollable 30 columns, filled vs empty cells, search + status filter, Open to review,
   one-click **Export CSV**. Auto-accepted values land immediately; `In review` rows are labelled
   so unconfirmed values are never mistaken for final data.
4. **History page** — search box (vendor / bill no / date / total), status filter chips
   (All / Confirmed / Extracted), count chip, table: vendor with initial avatar, bill no, invoice
   date, total, status, saved date, actions (Open · Delete with inline confirm). Row click opens
   the record in the review workspace. Distinct empty states for "no invoices yet" and
   "no matches".
4. **Analytics page** — KPI cards (confirmed spend, average invoice value, confirmed invoices,
   active vendors) + vendor-wise spend bars with share % + monthly spend bars + status donut +
   top invoices table. Spend is counted from **confirmed** invoices only (stated on the page).
5. **Toast** — animated top-right chip with icon after upload/confirm/delete/sample.
6. **Error banner** — dismissible red banner under the top bar.

**Rules:** no UI framework, no router, no chart library; empty states must be explicit
("No invoices yet"), never a blank screen.

## 5. Rules

- Plain CSS only; no UI framework.
- Every input has a visible focus outline.
- Empty fields stay visibly empty — never show guessed values.
- Design changes: update this doc first, then CSS (Rule H9 spirit).
