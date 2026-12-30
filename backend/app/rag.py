# WHAT: retrieve similar past invoices and learn vendor templates.
# WHY: every vendor has habits ("Bill No" top-right) - reusing them improves mapping.
# FROM WHERE: TF-IDF + cosine similarity (zero extra dependencies, free-tier safe).
#            sentence-transformers can be swapped in later for true embeddings.
import json
from .config import DATA_DIR
from .schemas import InvoiceRecord

TEMPLATE_FILE = DATA_DIR / "vendor_templates.json"


def template_count() -> int:
    """How many vendor templates have been learned (shown on the dashboard)."""
    return len(_load())


def _load() -> dict:
    if not TEMPLATE_FILE.exists():
        return {}
    return json.loads(TEMPLATE_FILE.read_text(encoding="utf-8"))


def _save(templates: dict) -> None:
    TEMPLATE_FILE.write_text(json.dumps(templates, indent=2), encoding="utf-8")


def _vectorise(texts: list[str]):
    from sklearn.feature_extraction.text import TfidfVectorizer
    from sklearn.metrics.pairwise import cosine_similarity
    if not texts:
        return None, None
    vec = TfidfVectorizer(analyzer="char", ngram_range=(2, 4))
    matrix = vec.fit_transform(texts)
    return vec, matrix


def retrieve_similar(query_text: str, top_k: int = 3) -> list[dict]:
    """Semantic-ish retrieval over stored vendor templates."""
    templates = _load()
    if not templates:
        return []
    texts = [" ".join([t.get("vendor", "")] + list(t.get("field_map", {}).keys()))
             for t in templates.values()]
    vec, matrix = _vectorise(texts)
    if vec is None:
        return []
    from sklearn.metrics.pairwise import cosine_similarity
    scores = cosine_similarity(vec.transform([query_text]), matrix)[0]
    order = scores.argsort()[::-1][:top_k]
    keys = list(templates.keys())
    return [{**templates[keys[i]], "similarity": float(scores[i])} for i in order if scores[i] > 0]


def priors_from(templates: list[dict], vendor_hint: str = "") -> dict:
    """Boost fields seen in similar templates / same vendor."""
    priors: dict[str, float] = {}
    for t in templates:
        boost = 0.35 if t.get("vendor", "").lower() == vendor_hint.lower() else 0.15
        for field in t.get("field_map", {}):
            priors[field] = max(priors.get(field, 0.0), boost * float(t.get("similarity", 1.0)))
    return priors


def learn_from_confirmation(record: InvoiceRecord) -> None:
    """Confirmed fields become the vendor's template for next time."""
    templates = _load()
    vendor = record.vendor or "unknown"
    templates[vendor] = {
        "vendor": vendor,
        "field_map": {k: v for k, v in record.fields.items() if v not in (None, "")},
        "similarity": 1.0,
    }
    _save(templates)
