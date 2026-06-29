# Implementation Plan: World Cup Sentiment Analyzer Side Panel

**Branch**: `[001-world-cup-sentiment-analyzer]` | **Date**: 2026-06-26 | **Spec**: [spec.md](./spec.md)

**Input**: Feature specification from `/specs/001-world-cup-sentiment-analyzer/spec.md`

**Note**: This template is filled in by the `/speckit.plan` command. See `.specify/templates/plan-template.md` for the execution workflow.

## Summary

Build a Chrome Manifest V3 side panel extension using React that extracts readable article text from the active tab, sends it to a Django backend, and receives country-level World Cup sentiment with confidence and supporting quotes. The backend uses Django REST Framework for API contracts and an LLM integration with structured JSON outputs to generate explainable sentiment reports, including favored-country indication and failure-state messaging.

## Technical Context

**Language/Version**: Python 3.11 (backend), TypeScript + React 19 (extension UI), JavaScript (MV3 service worker/content scripts)

**Primary Dependencies**: Django 5.x, Django REST Framework, Celery + Redis (async analysis jobs), React, Chrome Extension Manifest V3 APIs, OpenAI Responses API (structured output)

**Storage**: PostgreSQL (analysis records), Redis (queue + short-lived cache), Chrome local storage (UI/session cache)

**Testing**: pytest + pytest-django (backend), DRF API tests, Playwright or Chrome extension integration harness (extension flows), contract validation for OpenAPI

**Target Platform**: Chrome desktop (side panel extension), Linux-hosted Django API

**Project Type**: Web application with browser extension frontend + API backend

**Performance Goals**: P95 analysis completion under 20 seconds for typical sports articles; side panel first meaningful render under 1.5 seconds; API availability 99% for MVP environment

**Constraints**: Must use Manifest V3; backend must be Django; no API keys in extension client; explicit low-confidence/no-result states instead of forced sentiment

**Scale/Scope**: MVP for early testers (up to 500 daily analyses, 1-2 concurrent workers), English-language articles, configured World Cup team list per tournament

## Constitution Check

*GATE: Must pass before Phase 0 research. Re-check after Phase 1 design.*

Constitution status: `.specify/memory/constitution.md` is still a placeholder template with no enforceable principles or active gates.

Pre-Phase 0 Gate Result: PASS (no codified constraints to violate).

Post-Phase 1 Re-Check Result: PASS (no constitution rules defined; design artifacts align with feature spec requirements).

## Project Structure

### Documentation (this feature)

```text
specs/[###-feature]/
├── plan.md              # This file (/speckit.plan command output)
├── research.md          # Phase 0 output (/speckit.plan command)
├── data-model.md        # Phase 1 output (/speckit.plan command)
├── quickstart.md        # Phase 1 output (/speckit.plan command)
├── contracts/           # Phase 1 output (/speckit.plan command)
└── tasks.md             # Phase 2 output (/speckit.tasks command - NOT created by /speckit.plan)
```

### Source Code (repository root)

```text
backend/
├── manage.py
├── config/
├── app/
│   ├── analyses/
│   │   ├── models.py
│   │   ├── serializers.py
│   │   ├── views.py
│   │   ├── services/
│   │   │   ├── extraction_normalizer.py
│   │   │   ├── llm_client.py
│   │   │   └── sentiment_pipeline.py
│   │   └── tasks.py
│   └── common/
└── tests/
    ├── contract/
    ├── integration/
    └── unit/

extension/
├── manifest.json
├── public/
├── src/
│   ├── sidepanel/
│   │   ├── App.tsx
│   │   └── components/
│   ├── background/
│   │   └── service-worker.ts
│   ├── content/
│   │   └── extract-article.ts
│   ├── api/
│   │   └── analyses.ts
│   └── types/
└── tests/
    ├── integration/
    └── unit/
```

**Structure Decision**: Use a two-part monorepo layout with `extension/` for React + MV3 client logic and `backend/` for Django API and analysis orchestration. This cleanly separates browser/runtime concerns from server-side LLM processing and supports independent testing/deployment pipelines.

## Complexity Tracking

> **Fill ONLY if Constitution Check has violations that must be justified**

| Violation | Why Needed | Simpler Alternative Rejected Because |
|-----------|------------|-------------------------------------|
| None | N/A | N/A |
