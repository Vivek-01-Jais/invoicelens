# WHAT: model comparison for the 30-column label classifier (report/viva evidence).
# WHY: proves with numbers why Logistic Regression is the production model - using an
#      HONEST unseen-wording score (whole label wordings held out in grouped 5-fold CV)
#      next to the classic random-split score (known wordings + typos).
# FROM WHERE: build_training_rows() from app/field_classifier.py (synthetic alias/typo
#             variants + real label wording mined from data/raw by app/real_labels.py).
# RUN (from backend/):
#   C:\Users\intel\anaconda3\python.exe -m experiments.model_comparison
# Output: printed table + results/model_comparison.csv
import csv                       # write the results table
import io                        # measure serialised model size in memory
import statistics                # mean / std over CV folds
import time                      # measure training time per model
from datetime import date, datetime  # stamp each run / fallback filename
from pathlib import Path         # result file paths

import joblib                    # same serialiser used by the production model
from sklearn.calibration import CalibratedClassifierCV  # Platt scaling for SVM
from sklearn.ensemble import RandomForestClassifier      # tree ensemble baseline
from sklearn.feature_extraction.text import TfidfVectorizer  # same features as production
from sklearn.linear_model import LogisticRegression    # production model
from sklearn.metrics import accuracy_score, f1_score, log_loss  # metrics
from sklearn.model_selection import StratifiedGroupKFold, train_test_split
from sklearn.naive_bayes import BernoulliNB, ComplementNB, MultinomialNB  # NB family
from sklearn.svm import LinearSVC                       # linear SVM
from sklearn.tree import DecisionTreeClassifier         # single tree baseline

from app.field_classifier import build_training_rows    # de-duplicated training table

RESULTS_DIR = Path(__file__).resolve().parent / "results"
SEED = 42
N_SPLITS = 5


def candidate_models() -> list[tuple[str, object, str]]:
    """(name, estimator, note) in the same order as the report table. Fresh objects each call."""
    return [
        ("LogisticRegression C=4 (production)",
         LogisticRegression(max_iter=2000, C=4.0), "softmax over 30 classes"),
        ("LinearSVC C=1", LinearSVC(C=1.0, max_iter=5000),
         "margin only, no probabilities"),
        ("LinearSVC C=1 + sigmoid calibration",
         CalibratedClassifierCV(LinearSVC(C=1.0, max_iter=5000), cv=3),
         "3-fold Platt scaling, 30x one-vs-rest"),
        ("MultinomialNB alpha=0.1", MultinomialNB(alpha=0.1), "count assumption"),
        ("MultinomialNB alpha=1.0", MultinomialNB(alpha=1.0),
         "count assumption, stronger smoothing"),
        ("ComplementNB alpha=1.0", ComplementNB(alpha=1.0), "NB variant"),
        ("BernoulliNB alpha=1.0", BernoulliNB(alpha=1.0), "binarised tf-idf"),
        ("DecisionTree", DecisionTreeClassifier(random_state=SEED), "single tree"),
        ("RandomForest n=200",
         RandomForestClassifier(n_estimators=200, random_state=SEED, n_jobs=-1),
         "tree ensemble"),
    ]


def _features():
    """Same TF-IDF features as production (fit inside each train split/fold only)."""
    return TfidfVectorizer(analyzer="char_wb", ngram_range=(2, 5))


def _aligned_proba(model, texts: list[str], all_classes: list[str]):
    """predict_proba aligned to all_classes (a fold may not have seen every class)."""
    raw = model.predict_proba(texts)
    aligned = []
    index = {cls: i for i, cls in enumerate(all_classes)}
    for row in raw:
        vec = [0.0] * len(all_classes)
        for cls, prob in zip(model.classes_, row):
            vec[index[str(cls)]] = float(prob)
        aligned.append(vec)
    return aligned


def run_comparison(seed: int = SEED, verbose: bool = True, n_splits: int = N_SPLITS) -> list[dict]:
    """Train every candidate on two protocols and return one metric row per model.

    Protocol A (unseen wording): StratifiedGroupKFold by base wording, so every variant of
    a wording stays in one fold and the scored fold only contains wordings never trained on.
    Protocol B (variant split): random stratified 80/20 split of the de-duplicated table
    (same wording family can appear on both sides -> measures typo/case robustness only).
    """
    rows_data = build_training_rows(seed)
    X = [r["text"] for r in rows_data]
    y = [r["label"] for r in rows_data]
    groups = [r["base"] for r in rows_data]
    all_classes = sorted(set(y))

    # Protocol A: grouped folds, fresh vectorizer per fold (no feature leakage)
    splits = list(StratifiedGroupKFold(n_splits=n_splits).split(X, y, groups))

    # Protocol B: one random stratified split on the de-duplicated rows
    Xtr, Xte, ytr, yte = train_test_split(X, y, test_size=0.2, random_state=seed, stratify=y)
    vec_b = _features()
    A = vec_b.fit_transform(Xtr)
    B = vec_b.transform(Xte)

    if verbose:
        print(f"rows={len(X)}  base_wordings={len(set(groups))}  classes={len(all_classes)}")
        print(f"unseen-wording CV: {n_splits} grouped folds | variant split: train={A.shape} test={B.shape}")

    rows = []
    for name, _, note in candidate_models():
        # ---- Protocol A: unseen wording (grouped 5-fold CV) ----
        fold_acc, fold_f1 = [], []
        oof_pred: list[str | None] = [None] * len(X)
        oof_proba: list[list[float] | None] = [None] * len(X)
        for train_idx, test_idx in splits:
            vec_a = _features()
            tr_texts = [X[i] for i in train_idx]
            te_texts = [X[i] for i in test_idx]
            model = next(m for n, m, _ in candidate_models() if n == name)
            model.fit(vec_a.fit_transform(tr_texts), [y[i] for i in train_idx])
            pred = model.predict(vec_a.transform(te_texts))
            y_true = [y[i] for i in test_idx]
            fold_acc.append(float(accuracy_score(y_true, pred)))
            fold_f1.append(float(f1_score(y_true, pred, average="macro")))
            proba = None
            if hasattr(model, "predict_proba"):
                try:
                    proba = _aligned_proba(model, vec_a.transform(te_texts), all_classes)
                except Exception:
                    proba = None
            for pos, i in enumerate(test_idx):
                oof_pred[i] = str(pred[pos])
                if proba is not None:
                    oof_proba[i] = proba[pos]

        unseen_logloss = unseen_conf = None
        if all(p is not None for p in oof_proba):
            cp = [p for p in oof_proba if p is not None]
            unseen_logloss = round(float(log_loss(y, cp, labels=all_classes)), 4)
            unseen_conf = round(float(sum(max(p) for p in cp) / len(cp)), 3)

        # ---- Protocol B: random split on de-duplicated rows ----
        t0 = time.perf_counter()
        model_b = next(m for n, m, _ in candidate_models() if n == name)
        model_b.fit(A, ytr)
        seconds = time.perf_counter() - t0
        pred_b = model_b.predict(B)
        variant_logloss = variant_conf = None
        if hasattr(model_b, "predict_proba"):
            try:
                proba_b = model_b.predict_proba(B)
                variant_logloss = round(
                    float(log_loss(yte, proba_b, labels=list(model_b.classes_))), 4)
                variant_conf = round(float(proba_b.max(axis=1).mean()), 3)
            except Exception:
                pass
        buf = io.BytesIO()
        joblib.dump(model_b, buf, compress=0)   # in-memory size, same format as disk
        size_kb = round(buf.tell() / 1024, 1)

        row = {
            "run_date": date.today().isoformat(),
            "model": name,
            "unseen_acc": round(statistics.fmean(fold_acc), 4),
            "unseen_acc_std": round(statistics.pstdev(fold_acc), 4),
            "unseen_macro_f1": round(statistics.fmean(fold_f1), 4),
            "unseen_log_loss": unseen_logloss,
            "unseen_confidence": unseen_conf,
            "variant_acc": round(float(accuracy_score(yte, pred_b)), 4),
            "variant_macro_f1": round(float(f1_score(yte, pred_b, average="macro")), 4),
            "variant_log_loss": variant_logloss,
            "variant_confidence": variant_conf,
            "train_seconds": round(seconds, 3),
            "size_kb": size_kb,
            "notes": note,
        }
        rows.append(row)
        if verbose:
            ul = f"{unseen_logloss:.4f}" if unseen_logloss is not None else "-"
            vl = f"{variant_logloss:.4f}" if variant_logloss is not None else "-"
            print(f"{name:38} unseen={row['unseen_acc']:.4f} +/- {row['unseen_acc_std']:.4f} "
                  f"ll={ul:>7} | variant={row['variant_acc']:.4f} ll={vl:>7} "
                  f"| train={row['train_seconds']:5.2f}s size={row['size_kb']:8.1f}KB")
    return rows


def _write_csv(path: Path, rows: list[dict]) -> None:
    with path.open("w", newline="", encoding="utf-8") as fh:
        writer = csv.DictWriter(fh, fieldnames=list(rows[0].keys()))
        writer.writeheader()
        writer.writerows(rows)


def save_results(rows: list[dict], filename: str = "model_comparison.csv") -> Path:
    """Write rows to backend/experiments/results/<filename>.

    If the file is open in Excel (Windows locks it), write a stable _latest copy, and if
    that is locked too a timestamped copy, so a run never fails or loses results.
    """
    RESULTS_DIR.mkdir(parents=True, exist_ok=True)
    out = RESULTS_DIR / filename
    try:
        _write_csv(out, rows)
        return out
    except PermissionError:
        latest = out.with_name(f"{out.stem}_latest{out.suffix}")
        try:
            _write_csv(latest, rows)
            return latest
        except PermissionError:
            stamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            fallback = out.with_name(f"{out.stem}_{stamp}{out.suffix}")
            _write_csv(fallback, rows)
            return fallback


if __name__ == "__main__":
    result_rows = run_comparison()
    print("saved:", save_results(result_rows))
