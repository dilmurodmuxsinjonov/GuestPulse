"""Train and evaluate Uzbek sentiment classification models for GuestPulse."""

from __future__ import annotations

import json
import sys
from pathlib import Path
from typing import Any

import joblib
import numpy as np
import pandas as pd
from sklearn.calibration import CalibratedClassifierCV
from sklearn.ensemble import RandomForestClassifier
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import (
    accuracy_score,
    classification_report,
    confusion_matrix,
    f1_score,
)
from sklearn.model_selection import StratifiedKFold, cross_val_score, train_test_split
from sklearn.naive_bayes import MultinomialNB
from sklearn.pipeline import FeatureUnion, Pipeline
from sklearn.svm import LinearSVC

PROJECT_ROOT = Path(__file__).resolve().parents[2]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from src.ml.preprocessing import normalize_uzbek_text  # noqa: E402

LABELS = ["negative", "neutral", "positive"]


def build_vectorizer() -> FeatureUnion:
    """Combine word n-grams and character n-grams for agglutinative Uzbek text."""
    return FeatureUnion(
        [
            (
                "word_tfidf",
                TfidfVectorizer(
                    preprocessor=normalize_uzbek_text,
                    ngram_range=(1, 2),
                    min_df=2,
                    max_features=8000,
                    sublinear_tf=True,
                ),
            ),
            (
                "char_tfidf",
                TfidfVectorizer(
                    preprocessor=normalize_uzbek_text,
                    analyzer="char_wb",
                    ngram_range=(3, 5),
                    min_df=3,
                    max_features=12000,
                    sublinear_tf=True,
                ),
            ),
        ]
    )


def get_candidate_models() -> dict[str, Any]:
    """Return candidate classifiers for benchmarking."""
    return {
        "Logistic Regression": LogisticRegression(
            max_iter=1000, C=2.0, random_state=42
        ),
        "Linear SVM (Calibrated)": CalibratedClassifierCV(
            LinearSVC(C=1.0, random_state=42), cv=3
        ),
        "Multinomial Naive Bayes": MultinomialNB(alpha=0.5),
        "Random Forest": RandomForestClassifier(
            n_estimators=200, random_state=42, n_jobs=-1
        ),
    }


def train_and_evaluate() -> dict[str, Any]:
    """Train candidate pipelines, benchmark with CV + test split, and save the best."""
    data_path = PROJECT_ROOT / "data" / "uzbek_reviews.csv"
    models_dir = PROJECT_ROOT / "models"
    models_dir.mkdir(parents=True, exist_ok=True)

    df = pd.read_csv(data_path)
    X = df["review_text"].astype(str)
    y = df["sentiment"].astype(str)

    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.2, stratify=y, random_state=42
    )

    cv = StratifiedKFold(n_splits=5, shuffle=True, random_state=42)
    comparison: list[dict[str, Any]] = []
    best_name = ""
    best_pipeline: Pipeline | None = None
    best_rank = (-1.0, -1.0)
    best_test_preds: np.ndarray | None = None

    for name, clf in get_candidate_models().items():
        pipeline = Pipeline(
            [
                ("features", build_vectorizer()),
                ("classifier", clf),
            ]
        )
        cv_scores = cross_val_score(
            pipeline, X_train, y_train, cv=cv, scoring="f1_macro"
        )
        pipeline.fit(X_train, y_train)
        preds = pipeline.predict(X_test)

        acc = float(accuracy_score(y_test, preds))
        macro_f1 = float(f1_score(y_test, preds, average="macro"))
        weighted_f1 = float(f1_score(y_test, preds, average="weighted"))
        cv_mean = float(np.mean(cv_scores))

        comparison.append(
            {
                "model": name,
                "cv_macro_f1": round(cv_mean, 4),
                "test_accuracy": round(acc, 4),
                "test_macro_f1": round(macro_f1, 4),
                "test_weighted_f1": round(weighted_f1, 4),
            }
        )

        combined_rank = (macro_f1, cv_mean)
        if combined_rank > best_rank:
            best_rank = combined_rank
            best_name = name
            best_pipeline = pipeline
            best_test_preds = preds

    assert best_pipeline is not None and best_test_preds is not None

    report = classification_report(
        y_test, best_test_preds, labels=LABELS, output_dict=True, zero_division=0
    )
    cm = confusion_matrix(y_test, best_test_preds, labels=LABELS).tolist()

    # Refit winning pipeline on full dataset for production inference
    best_pipeline.fit(X, y)
    model_path = models_dir / "sentiment_pipeline.joblib"
    joblib.dump(best_pipeline, model_path)

    best_entry = next(item for item in comparison if item["model"] == best_name)
    metrics_payload = {
        "best_model": best_name,
        "labels": LABELS,
        "train_size": int(len(X_train)),
        "test_size": int(len(X_test)),
        "total_samples": int(len(df)),
        "accuracy": best_entry["test_accuracy"],
        "macro_f1": best_entry["test_macro_f1"],
        "weighted_f1": best_entry["test_weighted_f1"],
        "cv_macro_f1": best_entry["cv_macro_f1"],
        "per_class": {
            lbl: {
                "precision": round(float(report[lbl]["precision"]), 4),
                "recall": round(float(report[lbl]["recall"]), 4),
                "f1_score": round(float(report[lbl]["f1-score"]), 4),
                "support": int(report[lbl]["support"]),
            }
            for lbl in LABELS
        },
        "confusion_matrix": cm,
        "model_comparison": sorted(
            comparison, key=lambda x: x["test_macro_f1"], reverse=True
        ),
    }

    metrics_path = models_dir / "metrics.json"
    metrics_path.write_text(
        json.dumps(metrics_payload, indent=2, ensure_ascii=False), encoding="utf-8"
    )

    print(f"Best Model: {best_name}")
    print(f"Test Accuracy: {best_entry['test_accuracy']:.4f} | Macro F1: {best_entry['test_macro_f1']:.4f}")
    print(f"Saved model to {model_path}")
    print(f"Saved metrics to {metrics_path}")
    return metrics_payload


if __name__ == "__main__":
    train_and_evaluate()
