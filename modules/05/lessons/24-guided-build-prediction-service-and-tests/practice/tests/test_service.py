import os
from pathlib import Path

import pytest
from fastapi.testclient import TestClient

from app.main import create_app


ARTIFACT = Path(os.getenv("MODEL_PATH", str(Path(__file__).resolve().parents[1] / "artifacts/model.joblib")))


def test_valid_prediction(monkeypatch):
    monkeypatch.setenv("MODEL_PATH", str(ARTIFACT))
    with TestClient(create_app()) as client:
        response = client.post("/predict", json={"age": 35, "monthly_spend": 80.0})
    assert response.status_code == 200
    body = response.json()
    assert type(body["label"]) is int
    assert body["label"] in (0, 1)
    assert type(body["positive_class_probability"]) is float
    assert 0.0 <= body["positive_class_probability"] <= 1.0


def test_extra_feature_is_rejected(monkeypatch):
    monkeypatch.setenv("MODEL_PATH", str(ARTIFACT))
    with TestClient(create_app()) as client:
        response = client.post(
            "/predict",
            json={"age": 35, "monthly_spend": 80.0, "unknown_feature": 1},
        )
    assert response.status_code == 422
    assert "label" not in response.json()


def test_missing_artifact_prevents_startup(monkeypatch):
    monkeypatch.setenv("MODEL_PATH", "/srv/artifacts/missing.joblib")
    with pytest.raises(RuntimeError, match="Model artifact unavailable"):
        with TestClient(create_app()):
            pass


@pytest.mark.parametrize('payload', [
    {}, [], {'age': True, 'monthly_spend': 80.0},
    {'age': '35', 'monthly_spend': 80.0},
    {'age': 17, 'monthly_spend': 80.0},
    {'age': 101, 'monthly_spend': 80.0},
    {'age': 35, 'monthly_spend': -1.0},
    {'age': 35, 'monthly_spend': 10001.0},
    {'age': 35, 'monthly_spend': '80.0'},
    {'age': 35, 'monthly_spend': True},
])
def test_invalid_contract_payloads(monkeypatch, payload):
    monkeypatch.setenv('MODEL_PATH', str(ARTIFACT))
    with TestClient(create_app()) as client:
        response = client.post('/predict', json=payload)
    assert response.status_code == 422
    assert 'label' not in response.json()


@pytest.mark.parametrize('payload', [
    {'age': 18, 'monthly_spend': 0.0},
    {'age': 100, 'monthly_spend': 10000.0},
    {'age': 35, 'monthly_spend': 80},
])
def test_valid_boundaries(monkeypatch, payload):
    monkeypatch.setenv('MODEL_PATH', str(ARTIFACT))
    with TestClient(create_app()) as client:
        assert client.post('/predict', json=payload).status_code == 200


@pytest.mark.parametrize('number', ['NaN', 'Infinity', '-Infinity', '1e10000'])
def test_nonfinite_rejected(monkeypatch, number):
    monkeypatch.setenv('MODEL_PATH', str(ARTIFACT))
    with TestClient(create_app()) as client:
        response = client.post('/predict', content='{"age":35,"monthly_spend":'+number+'}',
                               headers={'Content-Type': 'application/json'})
    assert response.status_code == 422
    assert 'label' not in response.json()
