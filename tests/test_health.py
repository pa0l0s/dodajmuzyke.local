import asyncio

from app.main import healthz


def test_healthz_reports_revision_used_to_verify_deploys(monkeypatch):
    monkeypatch.setenv("APP_REVISION", "abc123")
    assert asyncio.run(healthz())["revision"] == "abc123"
