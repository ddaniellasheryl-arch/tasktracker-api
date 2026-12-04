"""Tests of the health endpoint and its configuration."""

from app import create_app


def test_version_comes_from_environment(monkeypatch):
    monkeypatch.setenv("APP_VERSION", "1.2.3")
    client = create_app({"TESTING": True, "DATABASE_URL": None}).test_client()
    assert client.get("/health").get_json()["version"] == "1.2.3"


def test_health_reports_pod(client):
    assert "pod" in client.get("/health").get_json()


def test_health_reports_service(client):
    assert client.get("/health").get_json()["service"] == "tasktracker-api"
