import pytest
from rest_framework.test import APIClient

from app.analyses.models import AnalysisIssue, CountrySentimentResult, EvidenceQuote, SourcePageAnalysis


@pytest.mark.django_db
def test_get_analysis_contract_includes_countries_evidence_and_issues():
    analysis = SourcePageAnalysis.objects.create(
        page_url="https://example.com/article",
        page_title="Brazil dominates",
        content_hash="hash",
        tournament_id="wc-2026",
        status="completed",
        overall_summary="Brazil favored in narrative.",
        processing_time_ms=123,
    )
    country = CountrySentimentResult.objects.create(
        analysis=analysis,
        country_code="BRA",
        country_name="Brazil",
        sentiment_label="positive",
        sentiment_score=0.8,
        confidence_score=0.9,
        favored_indicator=True,
        rationale="Strong praise throughout article.",
    )
    EvidenceQuote.objects.create(
        result=country,
        quote_text="Brazil dominated from kickoff to full time.",
        relevance_score=0.9,
    )
    AnalysisIssue.objects.create(
        analysis=analysis,
        issue_type="low_confidence",
        message="One secondary country had low confidence.",
        recoverable=True,
    )

    client = APIClient()
    response = client.get(f"/api/v1/analyses/{analysis.id}")

    assert response.status_code == 200
    body = response.json()
    assert set(body.keys()) == {"analysisId", "status", "pageUrl", "summary", "processingTimeMs", "countries", "issues"}
    assert body["status"] == "completed"
    assert body["countries"][0]["countryCode"] == "BRA"
    assert body["countries"][0]["evidenceQuotes"][0]["quoteText"].startswith("Brazil dominated")
    assert body["issues"][0]["issueType"] == "low_confidence"
