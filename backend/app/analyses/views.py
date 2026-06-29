import time
import logging
import os

from django.utils import timezone
from rest_framework import status
from rest_framework.response import Response
from rest_framework.views import APIView

from app.analyses.logging import log_analysis_event
from app.analyses.models import SourcePageAnalysis
from app.analyses.serializers import AnalysisResponseSerializer, CreateAnalysisRequestSerializer
from app.analyses.tasks import run_analysis_task
from app.analyses.services.sentiment_pipeline import content_hash


MAX_PAGE_TEXT_CHARS = 50000
RATE_LIMIT_PER_MINUTE = 30
_RATE_LIMIT_BUCKET: dict[str, list[float]] = {}
logger = logging.getLogger(__name__)


def is_rate_limited(client_key: str, now_ts: float) -> bool:
    history = _RATE_LIMIT_BUCKET.setdefault(client_key, [])
    cutoff = now_ts - 60
    history[:] = [ts for ts in history if ts >= cutoff]
    if len(history) >= RATE_LIMIT_PER_MINUTE:
        return True
    history.append(now_ts)
    return False


class AnalysisCollectionView(APIView):
    def post(self, request):
        client_key = request.META.get("REMOTE_ADDR", "unknown")
        if is_rate_limited(client_key=client_key, now_ts=time.time()):
            return Response(
                {"detail": "Rate limit exceeded. Try again shortly."},
                status=status.HTTP_429_TOO_MANY_REQUESTS,
            )

        serializer = CreateAnalysisRequestSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        payload = serializer.validated_data
        if len(payload["pageText"]) > MAX_PAGE_TEXT_CHARS:
            return Response(
                {"detail": f"pageText exceeds {MAX_PAGE_TEXT_CHARS} characters"},
                status=status.HTTP_413_REQUEST_ENTITY_TOO_LARGE,
            )

        analysis = SourcePageAnalysis.objects.create(
            page_url=payload["pageUrl"],
            page_title=payload["pageTitle"],
            content_hash=content_hash(payload["pageText"]),
            tournament_id=payload["tournamentId"],
            status="pending",
        )
        log_analysis_event("analysis_queued", analysis_id=analysis.id, page_url=analysis.page_url)

        started_at_iso = timezone.now().isoformat()
        execution_mode = os.getenv("ANALYSIS_EXECUTION_MODE", "sync").strip().lower()

        if execution_mode == "async":
            try:
                run_analysis_task.delay(
                    str(analysis.id),
                    payload["pageText"],
                    payload["tournamentId"],
                    started_at_iso,
                )
            except Exception as exc:
                logger.warning("Celery queue unavailable; running analysis synchronously", exc_info=exc)
                run_analysis_task(
                    str(analysis.id),
                    payload["pageText"],
                    payload["tournamentId"],
                    started_at_iso,
                )
        else:
            run_analysis_task(
                str(analysis.id),
                payload["pageText"],
                payload["tournamentId"],
                started_at_iso,
            )

        return Response(
            {
                "analysisId": str(analysis.id),
                "status": "pending",
                "submittedAt": analysis.created_at,
            },
            status=status.HTTP_202_ACCEPTED,
        )


class AnalysisDetailView(APIView):
    def get(self, request, analysis_id):
        analysis = SourcePageAnalysis.objects.filter(id=analysis_id).first()
        if analysis is None:
            return Response({"detail": "Analysis not found"}, status=status.HTTP_404_NOT_FOUND)

        log_analysis_event("analysis_fetched", analysis_id=analysis.id, status=analysis.status)
        serializer = AnalysisResponseSerializer(analysis)
        return Response(serializer.data, status=status.HTTP_200_OK)
