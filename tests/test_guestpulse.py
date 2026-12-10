"""Automated tests for Uzbek NLP preprocessing, ML model, and FastAPI endpoints."""

from __future__ import annotations

import sys
from pathlib import Path

from fastapi.testclient import TestClient

PROJECT_ROOT = Path(__file__).resolve().parents[1]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from app.main import app  # noqa: E402
from src.ml.preprocessing import extract_business_aspects, normalize_uzbek_text  # noqa: E402

client = TestClient(app)


def test_uzbek_normalization_preserves_negation_and_apostrophes() -> None:
    raw = "O‘qish va ovqatlar zo‘r emas, lekin do‘kon toza! https://example.com"
    norm = normalize_uzbek_text(raw)
    assert "o'qish" in norm
    assert "emas" in norm
    assert "lekin" in norm
    assert "https" not in norm


def test_aspect_extraction_detects_food_and_speed() -> None:
    aspects = extract_business_aspects("Osh juda mazali, lekin ofitsiant 20 daqiqa kechikdi.")
    assert "Taom va ichimlik" in aspects
    assert "Xizmat va muomala" in aspects
    assert "Tezlik va yetkazib berish" in aspects


def test_health_and_dashboard_endpoints() -> None:
    health = client.get("/api/health")
    assert health.status_code == 200
    assert health.json()["status"] == "ok"

    dash = client.get("/api/dashboard")
    assert dash.status_code == 200
    payload = dash.json()
    assert payload["kpis"]["total_reviews"] == 600
    assert len(payload["category_breakdown"]) == 2
    assert len(payload["aspect_insights"]) >= 1

    rest_dash = client.get("/api/dashboard?category=Restoran")
    assert rest_dash.status_code == 200
    assert rest_dash.json()["kpis"]["total_reviews"] == 300


def test_predict_endpoint_handles_uzbek_sentiments() -> None:
    pos_res = client.post(
        "/api/predict",
        json={"text": "Ovqatlari juda mazali, xizmat ko'rsatish ham a'lo darajada!"},
    )
    assert pos_res.status_code == 200
    assert pos_res.json()["sentiment"] == "positive"

    neg_res = client.post(
        "/api/predict",
        json={"text": "Ovqati umuman mazali emas, xizmat sekin va qo'pol."},
    )
    assert neg_res.status_code == 200
    assert neg_res.json()["sentiment"] == "negative"


def test_batch_csv_upload() -> None:
    csv_bytes = "review_text\nOsh juda mazali!\nKassada navbat ko'p va xizmat yomon.\n".encode("utf-8")
    res = client.post(
        "/api/analyze-batch",
        files={"file": ("test_reviews.csv", csv_bytes, "text/csv")},
    )
    assert res.status_code == 200
    data = res.json()
    assert data["summary"]["total"] == 2
    assert len(data["results"]) == 2
