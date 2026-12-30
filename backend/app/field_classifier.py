# WHAT: a REAL trained ML model that classifies a detected label into one of 30 columns.
# WHY: fuzzy rules alone are brittle; a trained model learns typo/case/variant patterns.
# FROM WHERE: training data = SCHEMA.md aliases + synthetic typos + real label wording
#            mined from data/raw by app/real_labels.py. TF-IDF char n-grams + Logistic Regression.
# NOTES: every text is lowercased and de-duplicated before training; if the same text could
#        mean two columns, exact base label > simple form > typo, else the text is dropped.
#        Two scores are kept: "accuracy" (random split, seen wording + typos) and
#        "accuracy_unseen_wording" (grouped 5-fold CV, whole wording families held out).
import random
import string
import statistics
from pathlib import Path

import joblib
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import accuracy_score
from sklearn.model_selection import StratifiedGroupKFold, train_test_split

from .config import DATA_DIR
from .real_labels import mine_real_label_pairs   # real wording mined from data/raw (F63)
from .schema import SCHEMA

MODEL_PATH = DATA_DIR / "field_classifier.joblib"


def _variant_forms(text: str, rng: random.Random) -> dict[str, int]:
    """Return {lowercase variant: priority} for one base label.

    priority 0 = the base label itself (exact alias), 1 = simple form (":", " no",
    no spaces), 2 = typo. Uppercase/Title versions are not stored separately because
    the vectorizer and predict_label() lowercase everything anyway.
    """
    base = text.lower().strip()
    forms = {base: 0}
    for variant in (base + ":", base + " no", base.replace(" ", "")):
        if variant and variant not in forms:
            forms[variant] = 1
    if len(base) > 3:
        for _ in range(3):
            i = rng.randrange(len(base))
            typos = [base[:i] + base[i + 1:],
                     base[:i] + rng.choice(string.ascii_lowercase) + base[i + 1:]]
            if i + 1 < len(base):
                typos.append(base[:i] + base[i + 1] + base[i] + base[i + 2:])
            for variant in typos:
                if variant and variant not in forms:
                    forms[variant] = 2
    return forms


def _candidates(seed: int, include_real: bool) -> dict[str, list[dict]]:
    """Collect every label candidate grouped by its lowercase text."""
    rng = random.Random(seed)
    found: dict[str, list[dict]] = {}
    sources = []
    for canonical, meta in SCHEMA.items():
        for label in [canonical.replace("_", " ")] + meta["aliases"]:
            sources.append((label, canonical, "synthetic"))
    if include_real:
        for pair in mine_real_label_pairs():
            sources.append((pair["text"], pair["label"], pair["source"].lower().replace(" ", "-")))
    for label, canonical, source in sources:
        base = label.lower().strip()
        for text, priority in _variant_forms(label, rng).items():
            found.setdefault(text, []).append(
                {"text": text, "label": canonical, "base": base,
                 "priority": priority, "source": source})
    return found


def _resolve(entries: list[dict]) -> dict | None:
    """Pick the one meaning of a text; None means it is a true conflict and is dropped."""
    if len({e["label"] for e in entries}) == 1:
        return min(entries, key=lambda e: e["priority"])
    best = min(e["priority"] for e in entries)
    best_entries = [e for e in entries if e["priority"] == best]
    if len({e["label"] for e in best_entries}) == 1:
        return best_entries[0]
    return None


def build_training_rows(seed: int = 42, include_real: bool = True) -> list[dict]:
    """De-duplicated training table: one row per unique lowercase label text.

    Each row: text, label (one of the 30 columns), base (the wording it came from),
    source (synthetic / real-ocr / gold-json-key), priority (0 exact, 1 form, 2 typo).
    """
    found = _candidates(seed, include_real)
    rows = []
    for text in sorted(found):
        chosen = _resolve(found[text])
        if chosen is not None:
            rows.append(dict(chosen))
    return rows


def conflict_report(seed: int = 42, include_real: bool = True) -> list[dict]:
    """Texts that could mean more than one column, with how each was resolved."""
    report = []
    for text, entries in sorted(_candidates(seed, include_real).items()):
        labels = sorted({e["label"] for e in entries})
        if len(labels) < 2:
            continue
        chosen = _resolve(entries)
        report.append({"text": text, "possible columns": ", ".join(labels),
                       "result": chosen["label"] if chosen else "dropped (ambiguous)"})
    return report


def build_training_data(seed: int = 42, include_real: bool = True) -> tuple[list[str], list[str]]:
    """Return (texts, labels) from the de-duplicated training rows."""
    rows = build_training_rows(seed, include_real)
    return [r["text"] for r in rows], [r["label"] for r in rows]


def _new_model_pair():
    """Unfitted (vectorizer, classifier) pair - the production recipe."""
    return (TfidfVectorizer(analyzer="char_wb", ngram_range=(2, 5)),
            LogisticRegression(max_iter=2000, C=4.0))


def unseen_wording_accuracy(seed: int = 42, n_splits: int = 5) -> tuple[float, float, list[float]]:
    """Grouped CV score: all variants of a base wording stay in the same fold.

    This measures how well the model reads label wordings it has NEVER seen, which is
    what happens on a new vendor's invoice. Returns (mean accuracy, std, per-fold list).
    """
    rows = build_training_rows(seed)
    texts = [r["text"] for r in rows]
    labels = [r["label"] for r in rows]
    groups = [r["base"] for r in rows]
    folds = []
    splitter = StratifiedGroupKFold(n_splits=n_splits)
    for train_idx, test_idx in splitter.split(texts, labels, groups):
        vec, clf = _new_model_pair()
        clf.fit(vec.fit_transform([texts[i] for i in train_idx]), [labels[i] for i in train_idx])
        pred = clf.predict(vec.transform([texts[i] for i in test_idx]))
        folds.append(float(accuracy_score([labels[i] for i in test_idx], pred)))
    return float(statistics.fmean(folds)), float(statistics.pstdev(folds)), folds


def train_and_save(seed: int = 42) -> tuple[float, int]:
    """Fit the production model and overwrite field_classifier.joblib.

    Stores both scores: accuracy (random 80/20 split on unique texts -> typo/case
    robustness of known wordings) and accuracy_unseen_wording (grouped 5-fold CV ->
    new wording families held out).
    """
    rows = build_training_rows(seed)
    texts = [r["text"] for r in rows]
    labels = [r["label"] for r in rows]
    Xtr, Xte, ytr, yte = train_test_split(
        texts, labels, test_size=0.2, random_state=seed, stratify=labels)
    vec, clf = _new_model_pair()
    clf.fit(vec.fit_transform(Xtr), ytr)
    acc = float(accuracy_score(yte, clf.predict(vec.transform(Xte))))
    unseen_mean, unseen_std, _ = unseen_wording_accuracy(seed)
    joblib.dump({"vec": vec, "clf": clf, "accuracy": acc,
                 "accuracy_unseen_wording": unseen_mean, "accuracy_unseen_std": unseen_std,
                 "samples": len(texts),
                 "base_wordings": len({r["base"] for r in rows})}, MODEL_PATH)
    return acc, len(texts)


_model = None


def get_model():
    global _model
    if _model is None:
        if not MODEL_PATH.exists():
            train_and_save()
        _model = joblib.load(MODEL_PATH)
    return _model


def predict_label(text: str) -> tuple[str, float]:
    """Return (canonical_column, confidence) for a detected label string."""
    model = get_model()
    vec = model["vec"].transform([str(text).lower()])
    proba = model["clf"].predict_proba(vec)[0]
    idx = int(proba.argmax())
    return str(model["clf"].classes_[idx]), float(proba[idx])


if __name__ == "__main__":
    # Retrain entry point: python -m app.field_classifier  (run from backend/)
    # Overwrites backend/app/data/field_classifier.joblib with a fresh model.
    accuracy, sample_count = train_and_save()
    unseen, unseen_std, _ = unseen_wording_accuracy()
    print(f"saved: {MODEL_PATH}")
    print(f"samples={sample_count}  variant-split accuracy={accuracy:.4f}  "
          f"unseen-wording accuracy={unseen:.4f} (+/- {unseen_std:.4f})")
