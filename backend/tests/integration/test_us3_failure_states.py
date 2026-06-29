from datetime import datetime, timezone

import pytest

from app.analyses.models import SourcePageAnalysis
from app.analyses.tasks import run_analysis_task


@pytest.mark.django_db
def test_us3_failure_state_creates_recoverable_issue(monkeypatch):
    analysis = SourcePageAnalysis.objects.create(
        page_url="https://example.com/article",
        page_title="Sample",
        content_hash="hash",
        tournament_id="wc-2026",
        status="pending",
    )

    def _raise_failure(**kwargs):
        raise RuntimeError("Timeout")

    monkeypatch.setattr("app.analyses.tasks.build_analysis_payload", _raise_failure)

    run_analysis_task(
        str(analysis.id),
        page_text="Sample page text",
        tournament_id="wc-2026",
        started_at_iso=datetime.now(timezone.utc).isoformat(),
    )

    analysis.refresh_from_db()
    issue = analysis.issues.get()

    assert analysis.status == "failed"
    assert issue.issue_type == "model_error"
    assert issue.recoverable is True


@pytest.mark.django_db
def test_us3_low_confidence_generates_recoverable_issue(monkeypatch):
    analysis = SourcePageAnalysis.objects.create(
        page_url="https://example.com/article",
        page_title="Sample",
        content_hash="hash",
        tournament_id="wc-2026",
        status="pending",
    )

    low_confidence_payload = {
        "status": "low_confidence",
        "summary": "Weak signal",
        "countries": [
            {
                "countryCode": "BRA",
                "countryName": "Brazil",
                "sentimentLabel": "neutral",
                "sentimentScore": 0.1,
                "confidenceScore": 0.2,
                "favored": False,
                "rationale": "Ambiguous wording",
                "evidenceQuotes": [],
            }
        ],
        "issues": [],
    }
    monkeypatch.setattr("app.analyses.tasks.build_analysis_payload", lambda **kwargs: low_confidence_payload)

    run_analysis_task(
        str(analysis.id),
        page_text="Sample page text",
        tournament_id="wc-2026",
        started_at_iso=datetime.now(timezone.utc).isoformat(),
    )

    analysis.refresh_from_db()
    issue = analysis.issues.get()

    assert analysis.status == "low_confidence"
    assert issue.issue_type == "low_confidence"
    assert issue.recoverable is True
