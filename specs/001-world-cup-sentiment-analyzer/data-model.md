# Data Model: World Cup Sentiment Analyzer Side Panel

## 1) SourcePageAnalysis
- Purpose: Represents one analysis run for a specific page.
- Fields:
  - id (UUID)
  - page_url (string, required, max 2048)
  - page_title (string, optional, max 512)
  - content_hash (string, required) - dedup/debug support
  - tournament_id (string, required) - e.g., wc-2026
  - status (enum: pending, completed, low_confidence, failed)
  - overall_summary (string, optional)
  - processing_time_ms (integer, optional)
  - created_at (datetime)
- Relationships:
  - 1-to-many CountrySentimentResult
  - 1-to-many AnalysisIssue
- Validation:
  - page_url must be valid URL
  - status=completed requires at least one CountrySentimentResult or explicit no-country issue

## 2) CountrySentimentResult
- Purpose: Sentiment result for one tournament country in one analysis.
- Fields:
  - id (UUID)
  - analysis_id (FK -> SourcePageAnalysis)
  - country_code (string, ISO-3166 alpha-3 preferred)
  - country_name (string)
  - sentiment_label (enum: positive, neutral, negative)
  - sentiment_score (number, range -1.0 to 1.0)
  - confidence_score (number, range 0.0 to 1.0)
  - favored_indicator (boolean)
  - rationale (string, optional)
- Relationships:
  - 1-to-many EvidenceQuote
- Validation:
  - confidence_score must be >= 0 and <= 1
  - sentiment_score must be >= -1 and <= 1

## 3) EvidenceQuote
- Purpose: Verbatim snippet supporting a country sentiment result.
- Fields:
  - id (UUID)
  - result_id (FK -> CountrySentimentResult)
  - quote_text (string, required, max 500)
  - start_offset (integer, optional)
  - end_offset (integer, optional)
  - relevance_score (number, range 0.0 to 1.0)
- Validation:
  - quote_text must be non-empty
  - if offsets exist: 0 <= start_offset < end_offset

## 4) AnalysisIssue
- Purpose: Captures warnings/errors for user-visible handling and diagnostics.
- Fields:
  - id (UUID)
  - analysis_id (FK -> SourcePageAnalysis)
  - issue_type (enum: extraction_error, timeout, no_country_detected, low_confidence, model_error, validation_error)
  - message (string, required)
  - recoverable (boolean)
- Validation:
  - message must be non-empty

## State Transitions
- pending -> completed
- pending -> low_confidence
- pending -> failed
- completed/low_confidence/failed are terminal for v1
