from rest_framework import serializers

from app.analyses.models import AnalysisIssue, CountrySentimentResult, EvidenceQuote, SourcePageAnalysis


class EvidenceQuoteSerializer(serializers.ModelSerializer):
    quoteText = serializers.CharField(source="quote_text")
    startOffset = serializers.IntegerField(source="start_offset", allow_null=True, required=False)
    endOffset = serializers.IntegerField(source="end_offset", allow_null=True, required=False)
    relevanceScore = serializers.FloatField(source="relevance_score")

    class Meta:
        model = EvidenceQuote
        fields = ["quoteText", "startOffset", "endOffset", "relevanceScore"]

    def validate(self, attrs):
        start_offset = attrs.get("start_offset")
        end_offset = attrs.get("end_offset")
        if start_offset is not None and end_offset is not None and end_offset <= start_offset:
            raise serializers.ValidationError("endOffset must be greater than startOffset")
        return attrs


class CountrySentimentResultSerializer(serializers.ModelSerializer):
    countryCode = serializers.CharField(source="country_code")
    countryName = serializers.CharField(source="country_name")
    sentimentLabel = serializers.CharField(source="sentiment_label")
    sentimentScore = serializers.FloatField(source="sentiment_score")
    confidenceScore = serializers.FloatField(source="confidence_score")
    favored = serializers.BooleanField(source="favored_indicator")
    evidenceQuotes = EvidenceQuoteSerializer(source="evidence_quotes", many=True, required=False)

    class Meta:
        model = CountrySentimentResult
        fields = [
            "countryCode",
            "countryName",
            "sentimentLabel",
            "sentimentScore",
            "confidenceScore",
            "favored",
            "rationale",
            "evidenceQuotes",
        ]

    def validate_confidenceScore(self, value):
        if value < 0 or value > 1:
            raise serializers.ValidationError("confidenceScore must be between 0 and 1")
        return value


class AnalysisIssueSerializer(serializers.ModelSerializer):
    issueType = serializers.CharField(source="issue_type")

    class Meta:
        model = AnalysisIssue
        fields = ["issueType", "message", "recoverable"]


class CreateAnalysisRequestSerializer(serializers.Serializer):
    pageUrl = serializers.URLField(max_length=2048)
    pageTitle = serializers.CharField(max_length=512)
    pageText = serializers.CharField(min_length=200)
    tournamentId = serializers.CharField()
    language = serializers.CharField(required=False)


class CreateAnalysisResponseSerializer(serializers.Serializer):
    analysisId = serializers.UUIDField()
    status = serializers.ChoiceField(choices=["pending"])
    submittedAt = serializers.DateTimeField(required=False)


class AnalysisResponseSerializer(serializers.ModelSerializer):
    analysisId = serializers.UUIDField(source="id")
    pageUrl = serializers.URLField(source="page_url")
    processingTimeMs = serializers.IntegerField(source="processing_time_ms", allow_null=True)
    countries = CountrySentimentResultSerializer(many=True)
    issues = AnalysisIssueSerializer(many=True)
    summary = serializers.CharField(source="overall_summary", allow_blank=True)

    class Meta:
        model = SourcePageAnalysis
        fields = [
            "analysisId",
            "status",
            "pageUrl",
            "summary",
            "processingTimeMs",
            "countries",
            "issues",
        ]
