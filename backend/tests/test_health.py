import pytest

from app.core.config import Settings


def test_liveness(client):
    r = client.get("/api/v1/health/live")
    assert r.status_code == 200 and r.json() == {"status": "ok"}


def test_readiness_with_db(client):
    assert client.get("/api/v1/health/ready").json() == {"status": "ready"}


def test_scanning_disabled_by_default(client):
    assert client.get("/api/v1/version").json()["scanning_enabled"] is False


def test_production_rejects_default_secret():
    with pytest.raises(RuntimeError):
        Settings(environment="production", secret_key="change-me").validate_for_runtime()


def test_production_accepts_real_secret():
    Settings(environment="production", secret_key="x" * 32).validate_for_runtime()
