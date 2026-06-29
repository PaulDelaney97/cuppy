from datetime import datetime, timezone

import pytest

from app.analyses.models import SourcePageAnalysis
from app.analyses.tasks import run_analysis_task


@pytest.mark.django_db
def test_us2_evidence_quote_persisted_and_linked_after_task(monkeypatch):
    analysis = SourcePageAnalysis.objects.create(
        page_url="https://example.com/article",
        page_title="Sample",
        content_hash="hash",
        tournament_id="wc-2026",
        status="pending",
    )

    payload = {
        "status": "completed",
        "summary": "Brazil favored",
        "countries": [
            {
                "countryCode": "BRA",
                "countryName": "Brazil",
                "sentimentLabel": "positive",
                "sentimentScore": 0.8,
                "confidenceScore": 0.9,
                "favored": True,
                "rationale": "Strong praise",
                "evidenceQuotes": [
                    {
                        "quoteText": "Brazil dominated throughout the match.",
                        "startOffset": 5,
                        "endOffset": 44,
                        "relevanceScore": 0.88,
                    }
                ],
            }
        ],
        "issues": [],
    }
    monkeypatch.setattr("app.analyses.tasks.build_analysis_payload", lambda **kwargs: payload)

    run_analysis_task(
        str(analysis.id),
        page_text="Brazil dominated throughout the match.",
        tournament_id="wc-2026",
        started_at_iso=datetime.now(timezone.utc).isoformat(),
    )

    analysis.refresh_from_db()
    result = analysis.countries.get(country_code="BRA")
    quote = result.evidence_quotes.get()

    assert analysis.status == "completed"
    assert quote.quote_text == "Brazil dominated throughout the match."
    assert quote.start_offset == 5
    assert quote.end_offset == 44
