# Research: World Cup Sentiment Analyzer Side Panel

## Decision 1: Use Django + Django REST Framework as the backend API
- Decision: Build a Django service with Django REST Framework (DRF) for sentiment analysis ingestion and results APIs.
- Rationale: DRF provides fast, testable API development with strong serializer validation and a mature ecosystem; it fits the requested Python + Django stack.
- Alternatives considered:
  - FastAPI: very fast iteration, but rejected because the requested backend stack is Django.
  - Flask: lighter weight, but requires more manual structure for validation, auth, and admin tooling.

## Decision 2: Use OpenAI Responses API with structured JSON output for analysis generation
- Decision: Use OpenAI Responses API with a cost-efficient model (for example, GPT-4.1-mini) and strict JSON schema output for country sentiment + quote evidence.
- Rationale: High quality extraction/summarization, deterministic contract outputs via schema constraints, and strong developer ergonomics for iterative prompt tuning.
- Alternatives considered:
  - Anthropic Claude models: strong quality but adds ecosystem/tooling variance for this first version.
  - Google Gemini models: capable, but team likely needs one provider first for delivery speed.
  - Self-hosted open models (Llama/Mistral via Ollama/vLLM): lower variable cost, but additional hosting + ops complexity for v1.

## Decision 3: Restrict country detection to official World Cup team list per tournament
- Decision: Analyze sentiment only for a configured tournament team list, suppressing unrelated country mentions.
- Rationale: Reduces false positives from geopolitical/irrelevant country mentions and improves perceived precision for sports analysis.
- Alternatives considered:
  - Analyze all country mentions: broad but noisy.
  - Analyze all then filter in UI: still increases backend noise and quote confusion.

## Decision 4: Extract page content in extension using Readability before backend submission
- Decision: Use content script extraction plus Readability-style cleaning before sending text to backend.
- Rationale: Cleaner article text improves LLM output quality and lowers token usage/cost.
- Alternatives considered:
  - Raw DOM text submission: higher noise, worse relevance.
  - Backend crawling/fetching URLs directly: CORS/auth/anti-bot issues and less control over rendered content.

## Decision 5: Return confidence and evidence quote spans in one response contract
- Decision: API response includes per-country sentiment label, numeric confidence, favored flag, and evidence quotes with start/end offsets when available.
- Rationale: Supports explainable UI rendering and measurable success criteria.
- Alternatives considered:
  - Sentiment only with no evidence: lower trust.
  - Separate evidence endpoint: unnecessary round-trips for MVP.

## Decision 6: Use async analysis jobs with Celery/Redis and polling retrieval
- Decision: Accept analysis submissions immediately and process with Celery workers; side panel polls by analysis ID until terminal status.
- Rationale: Better resilience for variable LLM latency, cleaner timeout handling, and easier scaling without blocking client request lifecycle.
- Alternatives considered:
  - Fully synchronous endpoint: simpler, but less reliable for long articles or transient model delays.

## Clarifications Resolved
- LLM tool selection: OpenAI Responses API (structured JSON output).
- Country scope behavior: explicit World Cup team list.
- Processing mode: asynchronous queued processing with pending/completed/low-confidence/failed statuses.
