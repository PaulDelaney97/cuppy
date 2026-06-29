import uuid

from django.db import models

from app.analyses.constants import ANALYSIS_STATUSES, ISSUE_TYPES, SENTIMENT_LABELS


class SourcePageAnalysis(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    page_url = models.URLField(max_length=2048)
    page_title = models.CharField(max_length=512, blank=True)
    content_hash = models.CharField(max_length=128)
    tournament_id = models.CharField(max_length=64)
    status = models.CharField(max_length=32, choices=ANALYSIS_STATUSES, default="pending")
    overall_summary = models.TextField(blank=True)
    processing_time_ms = models.PositiveIntegerField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)


class CountrySentimentResult(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    analysis = models.ForeignKey(SourcePageAnalysis, on_delete=models.CASCADE, related_name="countries")
    country_code = models.CharField(max_length=8)
    country_name = models.CharField(max_length=128)
    sentiment_label = models.CharField(max_length=16, choices=SENTIMENT_LABELS)
    sentiment_score = models.FloatField()
    confidence_score = models.FloatField()
    favored_indicator = models.BooleanField(default=False)
    rationale = models.TextField(blank=True)

    class Meta:
        constraints = [
            models.CheckConstraint(
                check=models.Q(confidence_score__gte=0) & models.Q(confidence_score__lte=1),
                name="country_confidence_between_0_and_1",
            ),
            models.CheckConstraint(
                check=models.Q(sentiment_score__gte=-1) & models.Q(sentiment_score__lte=1),
                name="country_sentiment_between_neg1_and_1",
            ),
        ]


class EvidenceQuote(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    result = models.ForeignKey(CountrySentimentResult, on_delete=models.CASCADE, related_name="evidence_quotes")
    quote_text = models.CharField(max_length=500)
    start_offset = models.PositiveIntegerField(null=True, blank=True)
    end_offset = models.PositiveIntegerField(null=True, blank=True)
    relevance_score = models.FloatField()

    class Meta:
        constraints = [
            models.CheckConstraint(
                check=models.Q(relevance_score__gte=0) & models.Q(relevance_score__lte=1),
                name="evidence_relevance_between_0_and_1",
            ),
            models.CheckConstraint(
                check=models.Q(end_offset__isnull=True)
                | models.Q(start_offset__isnull=True)
                | models.Q(end_offset__gt=models.F("start_offset")),
                name="evidence_offsets_ordered",
            ),
        ]


class AnalysisIssue(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    analysis = models.ForeignKey(SourcePageAnalysis, on_delete=models.CASCADE, related_name="issues")
    issue_type = models.CharField(max_length=32, choices=ISSUE_TYPES)
    message = models.TextField()
    recoverable = models.BooleanField(default=False)
