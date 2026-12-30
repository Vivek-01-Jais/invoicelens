# WHAT: turn OCR word boxes into key-value pairs.
# WHY: OCR gives isolated words; schema matching needs (label, value) pairs.
# FROM WHERE: grouping by y (lines), then splitting a line by colon, a real x-gap,
#             or a known multi-word label prefix ("Bill No 1234" -> Bill No | 1234).
from statistics import median
from typing import List, Optional

from .schema import SCHEMA
from .schemas import KeyValue, Word

Y_TOL = 9.0            # px: words within this vertical distance share one line
SPLIT_GAP = 14.0       # px: narrower than this is ordinary word spacing
SPLIT_RATIO = 2.2      # px: split only when the widest gap dwarfs the usual gap
NAME_HINT_CONF = 0.66  # heuristic header guess -> always "needs_review"
ADDRESS_HINT_CONF = 0.63  # address line under the seller name

# Longest-first so "invoice date" wins over "date" when both are prefixes.
_MULTIWORD_ALIASES = sorted(
    {alias for meta in SCHEMA.values() for alias in meta["aliases"] if " " in alias},
    key=len,
    reverse=True,
)


def group_lines(words: List[Word], y_tol: float = Y_TOL) -> List[List[Word]]:
    lines = []
    for w in sorted(words, key=lambda z: (z.y, z.x)):
        placed = False
        for line in lines:
            if abs(line[0].y - w.y) <= y_tol:
                line.append(w)
                placed = True
                break
        if not placed:
            lines.append([w])
    for line in lines:
        line.sort(key=lambda z: z.x)
    return lines


def _split_line(line: List[Word]) -> tuple[str, str]:
    """Split one visual line into (key, value) only when there is real evidence."""
    joined = " ".join(w.text for w in line)
    if ":" in joined:
        left, right = joined.split(":", 1)
        return left.strip(), right.strip()
    if len(line) == 1:
        return line[0].text, ""
    gaps = [line[i + 1].x - (line[i].x + line[i].w) for i in range(len(line) - 1)]
    widest = max(gaps)
    if len(gaps) == 1:
        # Two words: split when the right word is a value ("Date 01/12/2026") or the
        # gap is very wide; otherwise it is one phrase such as a wide-set company name.
        right_is_value = any(ch.isdigit() for ch in line[1].text) and not any(
            ch.isdigit() for ch in line[0].text)
        split = right_is_value or widest >= 3 * SPLIT_GAP
    else:
        # Typical spacing = median of the smaller gaps (the widest one is the separator
        # itself, so it must not raise the bar it has to clear).
        typical = median(sorted(gaps)[:-1])
        split = widest >= SPLIT_GAP and widest >= SPLIT_RATIO * max(typical, 1.0)
    if split:
        cut = gaps.index(widest) + 1
        return (
            " ".join(w.text for w in line[:cut]).strip(),
            " ".join(w.text for w in line[cut:]).strip(),
        )
    # One continuous phrase: keep it whole so a name is never cut into two fields.
    return joined.strip(), ""


def _split_known_label(phrase: str) -> tuple[str, str]:
    """'Sold By Shree Textiles' -> ('Sold By', 'Shree Textiles') using schema aliases."""
    parts = phrase.split()
    low = [p.lower().strip(":.") for p in parts]
    for alias in _MULTIWORD_ALIASES:
        words = alias.split()
        if low[:len(words)] == words and len(parts) > len(words):
            return " ".join(parts[:len(words)]), " ".join(parts[len(words):])
    return phrase, ""


_KNOWN_SHORT = {alias.lower() for meta in SCHEMA.values()
                for alias in [meta.get("type", "")] + meta["aliases"] + list(SCHEMA)} | {"qty", "tax", "vat", "gst", "no", "dt", "rs"}


def _usable_line(text: str, value: str) -> bool:
    """Drop OCR garbage (single characters, punctuation, '??') before it reaches the matcher."""
    body = f"{text} {value}".strip()
    if sum(ch.isalnum() for ch in body) < 2:
        return False
    solid = sum(ch.isalpha() or ch.isdigit() for ch in body)
    if solid / max(len(body), 1) < 0.45 or body.count("?") >= 2:
        return False
    if not value and len(text.strip()) <= 3 and text.strip().lower() not in _KNOWN_SHORT:
        return False
    return True


_HEADER_WORDS = {"net", "worth", "gross", "taxable", "value", "hsn/sac", "qty",
                 "unit", "rate", "cgst", "sgst", "igst", "particulars", "amount", "total"}


def _is_table_header(joined: str) -> bool:
    """Multi-word column header (e.g. 'Net worth VAT Gross worth') is not a key-value line."""
    if any(ch.isdigit() for ch in joined):
        return False
    hits = sum(w.lower().strip(":/.") in _HEADER_WORDS for w in joined.split())
    return hits >= 3


def pair_key_values(words: List[Word]) -> List[KeyValue]:
    pairs = []
    for line in group_lines(words):
        key, value = _split_line(line)
        if not key:
            continue
        if not value:
            key, value = _split_known_label(key)
        joined = f"{key} {value}".strip()
        if joined.upper() == "TAX INVOICE":
            continue   # document title, not a field (RULES.md step 4)
        if _is_table_header(joined):
            continue   # table/summary column header, not a labelled field
        if not _usable_line(key, value):
            continue   # low-quality OCR noise must not become a review-row
        pairs.append(KeyValue(
            key=key, value=value, x=line[0].x, y=line[0].y,
            conf=sum(w.conf for w in line) / len(line),
        ))
    return pairs


def _looks_like_name(text: str) -> bool:
    """Business-name shape: 2-6 words, letters only, no digits."""
    words = text.split()
    if not 2 <= len(words) <= 6:
        return False
    if any(ch.isdigit() for ch in text):
        return False
    letters = sum(ch.isalpha() for ch in text)
    solid = len(text.replace(" ", ""))
    return letters >= 4 and letters / max(solid, 1) >= 0.7


def guess_supplier(pairs: List[KeyValue], mapped: list) -> Optional[KeyValue]:
    """Top-of-page phrase that matched no column is usually the seller's name.

    `mapped` is the FieldResult list returned by map_fields(pairs) - same order.
    """
    if not pairs:
        return None
    if any(field.canonical == "supplier_name" for field in mapped):
        return None   # a labelled line ("Sold By ...") is stronger evidence than a bare header
    top = min(p.y for p in pairs)
    bottom = max(p.y for p in pairs)
    header_limit = top + max((bottom - top) * 0.40, 1.0)
    for pair, field in sorted(zip(pairs, mapped), key=lambda z: z[0].y):
        if pair.y > header_limit:
            break
        if pair.value or field.canonical:
            continue   # real key/value line or already matched
        if _looks_like_name(pair.key):
            return pair
    return None


def guess_address(pairs: List[KeyValue], mapped: list,
                  name_pair: Optional[KeyValue]) -> Optional[KeyValue]:
    """The line right under the seller name in the header is usually its address."""
    if name_pair is None:
        return None
    for pair, field in sorted(zip(pairs, mapped), key=lambda z: z[0].y):
        if pair is name_pair or pair.value or field.canonical:
            continue
        if 0 < pair.y - name_pair.y <= 70 and (
                any(ch.isdigit() for ch in pair.key) or "," in pair.key):
            return pair
    return None


def drop_repeated_name(pairs: List[KeyValue], name: str) -> List[KeyValue]:
    """Remove a bare header phrase that only repeats the vendor we already found."""
    needle = " ".join(str(name).lower().split())
    if not needle or needle == "unknown":
        return pairs
    kept = []
    for pair in pairs:
        phrase = " ".join(pair.key.lower().split())
        if not pair.value and not pair.hint and phrase and (
                phrase in needle or needle in phrase):
            continue
        kept.append(pair)
    return kept
