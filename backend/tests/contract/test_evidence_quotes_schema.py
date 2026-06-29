import pytest

from app.analyses.models import CountrySentimentResult, EvidenceQuote, SourcePageAnalysis
from app.analyses.serializers import CountrySentimentResultSerializer


@pytest.mark.django_db
def test_evidence_quotes_schema_exposes_expected_fields_and_offsets():
    analysis = SourcePageAnalysis.objects.create(
        page_url="https://example.com/article",
        page_title="Sample",
        content_hash="hash",
        tournament_id="wc-2026",
        status="completed",
    )
    result = CountrySentimentResult.objects.create(
        analysis=analysis,
        country_code="BRA",
        country_name="Brazil",
        sentiment_label="positive",
        sentiment_score=0.8,
        confidence_score=0.9,
        favored_indicator=True,
        rationale="Strong praise",
    )
    EvidenceQuote.objects.create(
        result=result,
        quote_text="Brazil looked unstoppable.",
        start_offset=10,
        end_offset=36,
        relevance_score=0.88,
    )

    body = CountrySentimentResultSerializer(result).data

    assert "evidenceQuotes" in body
    assert body["evidenceQuotes"][0] == {
        "quoteText": "Brazil looked unstoppable.",
        "startOffset": 10,
        "endOffset": 36,
        "relevanceScore": 0.88,
    }
