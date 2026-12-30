# WHAT: sanity checks on mapped values.
# WHY: an OCR digit error in "amount" is expensive; arithmetic catches most of them.
# FROM WHERE: GSTIN format (15 chars), common date formats, line-item arithmetic.
import re
from datetime import datetime
from typing import List

GSTIN_RE = re.compile(r"^[0-9]{2}[A-Z]{5}[0-9]{4}[A-Z]{1}[1-9A-Z]{1}Z[0-9A-Z]{1}$")
DATE_FORMATS = ["%d/%m/%Y", "%d-%m-%Y", "%d.%m.%Y", "%Y-%m-%d", "%d/%m/%y", "%d-%b-%Y"]


def clean_money(value: str) -> float | None:
    t = re.sub(r"[₹,\s]", "", str(value))
    t = re.sub(r"[^\d.\-]", "", t)
    try:
        return float(t) if t else None
    except ValueError:
        return None


def parse_date(value: str) -> str | None:
    for fmt in DATE_FORMATS:
        try:
            return datetime.strptime(str(value).strip(), fmt).date().isoformat()
        except ValueError:
            continue
    return None


def valid_gstin(value: str) -> bool:
    return bool(GSTIN_RE.match(re.sub(r"\s", "", str(value)).upper()))


def validate(field_map: dict) -> List[str]:
    """Return human-readable warnings; empty list = clean."""
    warnings = []
    for key in ("supplier_gstin", "buyer_gstin"):
        if field_map.get(key) and not valid_gstin(str(field_map[key])):
            warnings.append(f"{key}: invalid GSTIN format")

    for key in ("invoice_date",):
        if field_map.get(key) and not parse_date(str(field_map[key])):
            warnings.append(f"{key}: date not recognised")

    qty, rate, amount = (clean_money(field_map.get(k, "")) for k in ("quantity", "rate", "amount"))
    if None not in (qty, rate, amount) and rate and amount:
        expected = qty * rate
        if abs(expected - amount) > max(2.0, 0.02 * expected):
            warnings.append(f"amount {amount} != qty x rate ({expected:.2f})")

    total = clean_money(field_map.get("grand_total", ""))
    if total is not None and amount is not None and total < amount:
        warnings.append("grand_total is smaller than line amount")
    return warnings
