from datetime import datetime, timezone
import logging

from celery import shared_task

from app.analyses.logging import log_analysis_event
from app.analyses.models import AnalysisIssue, CountrySentimentResult, EvidenceQuote, SourcePageAnalysis
from app.analyses.services.llm_client import LLMClient
from app.analyses.services.sentiment_pipeline import build_analysis_payload


logger = logging.getLogger(__name__)


@shared_task(name="app.analyses.run_analysis_task")
def run_analysis_task(analysis_id: str, page_text: str, tournament_id: str, started_at_iso: str) -> None:
    analysis = SourcePageAnalysis.objects.filter(id=analysis_id).first()
    if analysis is None:
        return

    started_at = datetime.fromisoformat(started_at_iso)
    log_analysis_event("analysis_started", analysis_id=analysis_id, tournament_id=tournament_id)

    try:
        payload = build_analysis_payload(page_text=page_text, tournament_id=tournament_id, llm_client=LLMClient())
        analysis.status = payload["status"]
        analysis.overall_summary = payload.get("summary", "")
        analysis.save(update_fields=["status", "overall_summary"])

        CountrySentimentResult.objects.filter(analysis=analysis).delete()
        AnalysisIssue.objects.filter(analysis=analysis).delete()

        for country in payload.get("countries", []):
            if not isinstance(country, dict):
                continue

            result = CountrySentimentResult.objects.create(
                analysis=analysis,
                country_code=country.get("countryCode", ""),
                country_name=country.get("countryName", ""),
                sentiment_label=country.get("sentimentLabel", "neutral"),
                sentiment_score=country.get("sentimentScore", 0.0),
                confidence_score=country.get("confidenceScore", 0.0),
                favored_indicator=country.get("favored", False),
                rationale=country.get("rationale", ""),
            )

            for quote in country.get("evidenceQuotes", []):
                if not isinstance(quote, dict):
                    continue

                EvidenceQuote.objects.create(
                    result=result,
                    quote_text=quote.get("quoteText", ""),
                    start_offset=quote.get("startOffset"),
                    end_offset=quote.get("endOffset"),
                    relevance_score=quote.get("relevanceScore", 0.0),
                )

        for issue in payload.get("issues", []):
            if not isinstance(issue, dict):
                continue

            AnalysisIssue.objects.create(
                analysis=analysis,
                issue_type=issue.get("issueType", "validation_error"),
                message=issue.get("message", "Unknown issue"),
                recoverable=issue.get("recoverable", False),
            )

        if payload.get("status") == "low_confidence" and not payload.get("issues"):
            AnalysisIssue.objects.create(
                analysis=analysis,
                issue_type="low_confidence",
                message="Analysis returned low-confidence result.",
                recoverable=True,
            )

    except Exception as exc:
        analysis.status = "failed"
        analysis.overall_summary = "Analysis failed."
        analysis.save(update_fields=["status", "overall_summary"])
        AnalysisIssue.objects.create(
            analysis=analysis,
            issue_type="model_error",
            message=str(exc),
            recoverable=True,
        )
        log_analysis_event("analysis_failed", analysis_id=analysis_id, error=str(exc))
        log_analysis_event("analysis_failed_trace", analysis_id=analysis_id)
        logger.exception("analysis task failed", extra={"analysis_id": analysis_id})

    finally:
        duration_ms = int((datetime.now(timezone.utc) - started_at).total_seconds() * 1000)
        analysis.processing_time_ms = max(duration_ms, 0)
        analysis.save(update_fields=["processing_time_ms"])
        log_analysis_event("analysis_finished", analysis_id=analysis_id, status=analysis.status, duration_ms=analysis.processing_time_ms)
