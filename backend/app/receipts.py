# WHAT: template-free entity extraction for unlabelled bills/receipts.
# WHY: receipts print a store name, date, item rows and a total, but almost no 'Label: value' lines;
#      the label-driven matcher alone scores ~5-8% on SROIE/mychen76 receipts.
# FROM WHERE: OCR word boxes (y-position + x-columns) and regexes for dates, bill numbers and money.
# NOTES: every returned field is needs_review (confidence <=0.80) - receipt layout is a hint,
#        never silently auto-accepted. The low-OCR-quality guard in main.py still runs first.
import re
from typing import List, Optional

from .layout import group_lines
from .schemas import FieldResult, KeyValue, Word

MONTHS = {"jan": 1, "feb": 2, "mar": 3, "apr": 4, "may": 5, "jun": 6,
          "jul": 7, "aug": 8, "sep": 9, "oct": 10, "nov": 11, "dec": 12}

DATE_RE = re.compile(
    r"(?<!\d)(\d{1,2}[/.\-]\d{1,2}[/.\-]\d{2,4}"
    r"|\d{1,2}[\s\-]?(?:jan|feb|mar|apr|may|jun|jul|aug|sep|oct|nov|dec)['\u2019]?\d{2,4}"
    r"|(?:jan|feb|mar|apr|may|jun|jul|aug|sep|oct|nov|dec)[\s\-]?\d{1,2}['\u2019,]?\s*\d{2,4}"
    r"|20\d{2}-\d{1,2}-\d{1,2})(?!\d)", re.I)

BILL_NO_RE = re.compile(
    r"\b(?:bi|bill|inv|invoice|receipt|voucher|no)\.?\s*(?:no\.?|number|#)?\s*[:#\-]?\s*([A-Z0-9][A-Z0-9\-]{1,14})\b", re.I)

MONEY_RE = re.compile(r"(?:[$₹]\s*)?\d[\d,]*(?:\.\d{1,2})?")
GENERIC = {"receipt", "tax", "invoice", "bill", "cash", "memo", "slip", "thank", "you",
           "visit", "again", "cashier", "total", "subtotal", "amount", "date", "time"}
COMPANY_HINTS = ("sdn bhd", "pte ltd", "pvt ltd", "ltd", "traders", "enterprise",
                 "store", "cafe", "restaurant", "hotel", "market", "supermarket",
                 "pharmacy", "textiles", "agencies", "corporation", "column")


def _text(line: List[Word]) -> str:
    return " ".join(w.text for w in line).strip()


def _num(token: str) -> Optional[float]:
    raw = re.sub(r"[$₹,\s]", "", token)
    try:
        return float(raw)
    except ValueError:
        return None


def _amounts(line: List[Word]) -> list[tuple[float, str, float]]:
    """(value, token, x) for numeric tokens that look like money amounts."""
    out = []
    for w in line:
        for match in MONEY_RE.finditer(w.text):
            token = match.group(0)
            val = _num(token)
            if val is not None and any(ch.isdigit() for ch in token):
                out.append((val, token, w.x))
    return out


def _field(canonical: str, raw_key: str, raw_value: str, confidence: float) -> FieldResult:
    return FieldResult(
        canonical=canonical, raw_key=raw_key[:120], raw_value=str(raw_value).strip(),
        confidence=min(confidence, 0.80), status="needs_review", method="receipt_layout",
    )


def extract_receipt_fields(words: List[Word], pairs: List[KeyValue],
                           existing: set[str]) -> list[FieldResult]:
    """Return needs_review FieldResults for an unlabelled bill/receipt."""
    if not words:
        return []
    lines = group_lines(words)
    ys = [line[0].y for line in lines]
    top, bottom = min(ys), max(ys)
    span = max(bottom - top, 1.0)
    lines_with_y = sorted([(line, line[0].y) for line in lines], key=lambda z: z[1])
    found: list[FieldResult] = []

    def add(canonical, raw_key, value, conf):
        if canonical in existing or not value:
            return
        existing.add(canonical)
        found.append(_field(canonical, raw_key, value, conf))

    def valid_date(text: str) -> bool:
        m = DATE_RE.search(text)
        if not m:
            return False
        parts = re.findall(r"\d+", m.group(1))
        if len(parts) < 3:
            return False
        a, b, y = int(parts[0]), int(parts[1]), int(parts[2])
        if y < 100:
            y += 2000
        if not (2000 <= y <= 2035):
            return False
        # accept either d/m/y or m/d/y, but reject impossible day/month pairs in both
        return (1 <= a <= 12 and 1 <= b <= 31) or (1 <= a <= 31 and 1 <= b <= 12)

    def company_like(txt: str) -> bool:
        low = txt.lower()
        words_txt = txt.split()
        letters = sum(ch.isalpha() for ch in txt)
        if letters < 4 or letters / max(len(txt.replace(" ", "")), 1) < 0.6:
            return False
        if any(w.lower().strip(":,.") in GENERIC for w in words_txt[:2]):
            return False
        return (len(words_txt) >= 3
                or any(hint in low for hint in COMPANY_HINTS)
                or (len(words_txt) == 2 and all(w.isupper() for w in words_txt if w.isalpha())))

    # 1. Store/vendor name: prefer a company-shaped line in the top half over a person's name.
    vendor_line = None
    for line, y in lines_with_y:
        if y > top + span * 0.50:
            break
        txt = _text(line)
        if company_like(txt):
            vendor_line = (line, y, txt)
            break
    if vendor_line:
        line, y, txt = vendor_line
        add("supplier_name", txt, txt, 0.70)
        # Address / phone line right beneath the store name.
        for line2, y2 in lines_with_y:
            if 0 < y2 - y <= 55 and line2 is not line:
                txt2 = _text(line2)
                if (any(ch.isdigit() for ch in txt2) or "," in txt2) and not DATE_RE.search(txt2):
                    add("supplier_address", txt2, txt2, 0.62)
                break

    # 2. Bill number and date from the top/middle lines.
    for line, y in lines_with_y[:max(6, len(lines_with_y) // 2)]:
        txt = _text(line)
        for candidate in [txt] + [w.text for w in line]:
            m = BILL_NO_RE.search(candidate)
            if m and m.group(1).upper() not in GENERIC:
                add("invoice_no", txt, m.group(1), 0.76)
                break
        if "invoice_no" in existing:
            break

    for line, y in lines_with_y:
        txt = _text(line)
        m = DATE_RE.search(txt)
        if m and valid_date(txt):
            add("invoice_date", txt, m.group(1), 0.78)
            break

    # 3. Grand total: labelled total line first, else largest amount in the bottom third.
    total_candidates = []
    for line, y in lines_with_y:
        txt = _text(line)
        amts = _amounts(line)
        if not amts:
            continue
        labelled = bool(re.search(r"\b(total|amount\s*due|grand\s*total|balance|payable)\b", txt, re.I))
        if labelled and not DATE_RE.search(txt):
            best = max(amts, key=lambda z: z[0])
            total_candidates.append((best[0], 2, -abs(y - bottom), best[1], txt))
        elif y >= top + span * 0.78 and not DATE_RE.search(txt) and any(
                sym in txt for sym in ("$", "\u20b9")):
            best = max(amts, key=lambda z: z[0])
            total_candidates.append((best[0], 1, -abs(y - bottom), best[1], txt))
    if total_candidates:
        total_candidates.sort(key=lambda z: (z[1], z[0], z[2]), reverse=True)
        _, _, _, token, raw_key = total_candidates[0]
        add("grand_total", raw_key, token, 0.80)

    # 4. First line item with x-aligned numeric columns (our 30-column schema holds one item row).
    for line, y in lines_with_y:
        if not (top + span * 0.30 <= y <= top + span * 0.88):
            continue
        amts = _amounts(line)
        if len(amts) < 2:
            continue
        first_num_x = min(a[2] for a in amts)
        desc_words = [w.text for w in line if w.x + w.w <= first_num_x + 2 and not MONEY_RE.fullmatch(w.text)]
        desc = " ".join(desc_words).strip()
        if (len(desc) < 5 or sum(ch.isalpha() for ch in desc) < 3
                or any(w.lower() in GENERIC for w in desc.split()[:2])):
            continue
        nums = [a[0] for a in sorted(amts, key=lambda z: z[2])]
        add("item_description", desc, desc, 0.60)
        if len(nums) >= 3 and nums[0].is_integer() and 1 <= nums[0] <= 100 and nums[2] >= nums[1] * 0.5:
            add("quantity", _text(line), str(int(nums[0])), 0.58)
            add("rate", _text(line), f"{nums[1]:.2f}", 0.58)
            add("amount", _text(line), f"{nums[2]:.2f}", 0.58)
        break

    return found
