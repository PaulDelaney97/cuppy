import pytest
from rest_framework.test import APIClient

from app.analyses.models import CountrySentimentResult, SourcePageAnalysis


class _SuccessfulTask:
    def __call__(self, analysis_id: str, page_text: str, tournament_id: str, started_at_iso: str) -> None:
        analysis = SourcePageAnalysis.objects.get(id=analysis_id)
        analysis.status = "completed"
        analysis.overall_summary = "Brazil is strongly favored."
        analysis.processing_time_ms = 45
        analysis.save(update_fields=["status", "overall_summary", "processing_time_ms"])
        CountrySentimentResult.objects.create(
            analysis=analysis,
            country_code="BRA",
            country_name="Brazil",
            sentiment_label="positive",
            sentiment_score=0.92,
            confidence_score=0.91,
            favored_indicator=True,
            rationale="Consistent praise in article.",
        )


@pytest.mark.django_db
def test_us1_submit_then_poll_returns_country_sentiment_and_favored(monkeypatch):
    monkeypatch.setattr("app.analyses.views.run_analysis_task", _SuccessfulTask())

    client = APIClient()
    create_payload = {
        "pageUrl": "https://example.com/article",
        "pageTitle": "Brazil dominates",
        "pageText": "Brazil played brilliantly and controlled the game. " * 10,
        "tournamentId": "wc-2026",
    }

    submit = client.post("/api/v1/analyses", create_payload, format="json")
    assert submit.status_code == 202

    analysis_id = submit.json()["analysisId"]
    detail = client.get(f"/api/v1/analyses/{analysis_id}")
    assert detail.status_code == 200

    body = detail.json()
    assert body["status"] == "completed"
    assert body["countries"]
    assert body["countries"][0]["countryCode"] == "BRA"
    assert body["countries"][0]["favored"] is True
