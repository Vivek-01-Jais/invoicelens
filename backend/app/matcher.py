# WHAT: map detected invoice labels to the 30 canonical columns.
# WHY: fuzzy catches spelling variants, semantic catches synonyms, vendor priors catch layout habits.
# FROM WHERE: RapidFuzz (string similarity) + optional sentence-transformers (embeddings).
import re
import difflib
from typing import List, Optional

from .config import MATCH_THRESHOLD, ACCEPT_THRESHOLD
from .schema import SCHEMA
from .schemas import KeyValue, FieldResult

# Aligned pairs: candidate label text -> real canonical key.
# (Old version mixed these up and returned the alias as the column name — fixed 2026-12-12.)
_ALIAS_CANON: list[str] = []
_CANONICAL_KEYS: list[str] = []
for _canonical, _meta in SCHEMA.items():
    _ALIAS_CANON.append(_canonical.replace("_", " "))
    _CANONICAL_KEYS.append(_canonical)
    for _alias in _meta["aliases"]:
        _ALIAS_CANON.append(_alias)
        _CANONICAL_KEYS.append(_canonical)

_SEMANTIC = None      # None = not tried yet, False = unavailable


def normalize(text: str) -> str:
    t = str(text).lower()
    t = re.sub(r"[^a-z0-9\u0900-\u097f ]+", " ", t)
    t = re.sub(r"\b(no|number|num|dt|amt|rs|inr)\b", " ", t)
    return re.sub(r"\s+", " ", t).strip()


def _semantic_model():
    """Free-tier friendly: heavy model loads only if installed; otherwise fall back."""
    global _SEMANTIC
    if _SEMANTIC is None:
        try:
            from sentence_transformers import SentenceTransformer
            import numpy as np
            model = SentenceTransformer("all-MiniLM-L6-v2")
            _SEMANTIC = (model, np)
        except Exception:
            _SEMANTIC = False
    return _SEMANTIC


def _fuzzy_best(key: str, allow_partial: bool = True) -> tuple[Optional[str], float]:
    from rapidfuzz import fuzz
    nk = normalize(key)
    best_canonical, best_score = None, 0.0
    for alias_text, canonical_key in zip(_ALIAS_CANON, _CANONICAL_KEYS):
        # Both sides normalised: "bill no" -> "bill". Partial weighted 0.85 so
        # short aliases cannot win by substring ("to" inside "total").
        na = normalize(alias_text)
        partial = 0.85 * fuzz.partial_ratio(nk, na) if allow_partial else 0.0
        s = max(fuzz.token_sort_ratio(nk, na), partial) / 100.0
        if s > best_score:
            best_score, best_canonical = s, canonical_key
    return best_canonical, best_score


def _semantic_best(key: str) -> tuple[Optional[str], float]:
    model_pack = _semantic_model()
    if not model_pack:
        # Lightweight fallback: difflib (still a similarity measure, no extra dependency).
        match = difflib.get_close_matches(normalize(key), _ALIAS_CANON, n=1, cutoff=0.7)
        if match:
            idx = _ALIAS_CANON.index(match[0])
            return _CANONICAL_KEYS[idx], 0.55
        return None, 0.0
    model, np = model_pack
    if not getattr(model, "_alias_vectors", None):
        model._alias_vectors = model.encode(_ALIAS_CANON, normalize_embeddings=True)
    vec = model.encode([normalize(key)], normalize_embeddings=True)[0]
    scores = model._alias_vectors @ vec
    idx = int(np.argmax(scores))
    return _CANONICAL_KEYS[idx], float(scores[idx])


def match_key(key: str, priors: dict | None = None) -> tuple[Optional[str], float, str]:
    from . import field_classifier

    priors = priors or {}
    # Long OCR lines (e.g. "Net worth VAT Gross worth") are summaries, not a single label:
    # no partial-alias matching and no classifier vote (it was trained on short label strings).
    long_line = len(key.split()) > 4 or len(key) > 32
    c_f, s_f = _fuzzy_best(key, allow_partial=not long_line)
    c_s, s_s = _semantic_best(key)
    c_ml, s_ml = (None, 0.0) if long_line else field_classifier.predict_label(key)
    if s_ml < 0.35:                      # trained model is unsure -> ignore its vote
        s_ml, c_ml = 0.0, None
    # Pick the candidate with the strongest individual evidence.
    canonical = max(((c_f, s_f), (c_s, s_s), (c_ml, s_ml)),
                    key=lambda pair: pair[1])[0] or c_f
    prior = float(priors.get(canonical, 0.0))
    heavy = bool(_semantic_model())
    if heavy:
        score = 0.45 * s_f + 0.15 * s_s + 0.15 * prior + 0.25 * s_ml
        method = "fuzzy+semantic+prior+trained_ml"
    else:
        score = 0.65 * s_f + 0.10 * prior + 0.25 * s_ml
        method = "fuzzy+prior+trained_ml"
    if s_f < 0.40 and s_s < 0.50 and s_ml < 0.50:
        return None, 0.0, "no_match"
    return canonical, round(score, 3), method


def _messy_value(value: str) -> bool:
    """True when a value holds several money amounts or an embedded second label."""
    text = str(value or "")
    if ":" in text or text.count("$") + text.count("\u20b9") > 1:
        return True
    amounts = re.findall(r"(?:[$₹]\s*)?\d+(?:,\d{2,3})+(?:[.,]\d+)?|\d+\.\d{2}", text)
    return len(amounts) > 1


def map_fields(pairs: List[KeyValue], priors: dict | None = None) -> List[FieldResult]:
    results: List[FieldResult] = []
    used: set[str] = set()
    for pair in pairs:
        if pair.hint:
            # Layout already decided (e.g. header name); keep its own low confidence.
            canonical, score, method = pair.hint, pair.hint_conf, "layout_hint"
        else:
            canonical, score, method = match_key(pair.key, priors)
        if canonical is None or canonical in used:
            # A second line claiming the same column is not a second field — leave it unmapped.
            results.append(FieldResult(
                canonical=None, raw_key=pair.key, raw_value=pair.value, confidence=score,
                status="unmapped", method=method + (" (duplicate)" if canonical in used else ""),
            ))
            continue
        used.add(canonical)
        status = "auto_accepted" if score >= ACCEPT_THRESHOLD else "needs_review"
        if score < MATCH_THRESHOLD:
            status = "unmapped"
            canonical = None
        if status == "auto_accepted" and _messy_value(pair.value):
            # Never auto-accept multi-column summary text or a line with another label inside it.
            status = "needs_review"
            score = min(score, ACCEPT_THRESHOLD - 0.01)
            method += " (multi-value guard)"
        results.append(FieldResult(
            canonical=canonical, raw_key=pair.key, raw_value=pair.value,
            confidence=score, status=status, method=method,
        ))
    return results
