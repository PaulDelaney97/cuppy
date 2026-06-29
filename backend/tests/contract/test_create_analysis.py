import pytest
from rest_framework.test import APIClient

from app.analyses.models import SourcePageAnalysis


class _NoopTask:
    def __call__(self, analysis_id: str, page_text: str, tournament_id: str, started_at_iso: str) -> None:
        analysis = SourcePageAnalysis.objects.get(id=analysis_id)
        analysis.status = "completed"
        analysis.overall_summary = "Test summary"
        analysis.save(update_fields=["status", "overall_summary"])


@pytest.mark.django_db
def test_create_analysis_contract_returns_expected_response_shape(monkeypatch):
    monkeypatch.setattr("app.analyses.views.run_analysis_task", _NoopTask())

    client = APIClient()
    payload = {
        "pageUrl": "https://example.com/article",
        "pageTitle": "Brazil dominates",
        "pageText": "Brazil played brilliantly. " * 12,
        "tournamentId": "wc-2026",
        "language": "en",
    }

    response = client.post("/api/v1/analyses", payload, format="json")

    assert response.status_code == 202
    body = response.json()
    assert set(body.keys()) == {"analysisId", "status", "submittedAt"}
    assert body["status"] == "pending"


@pytest.mark.django_db
def test_create_analysis_contract_rejects_short_page_text(monkeypatch):
    monkeypatch.setattr("app.analyses.views.run_analysis_task", _NoopTask())

    client = APIClient()
    payload = {
        "pageUrl": "https://example.com/article",
        "pageTitle": "Too short",
        "pageText": "short text",
        "tournamentId": "wc-2026",
    }

    response = client.post("/api/v1/analyses", payload, format="json")

    assert response.status_code == 400
    assert "pageText" in response.json()
