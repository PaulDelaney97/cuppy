# Cuppy

Cuppy is a Chrome Extension side panel that analyzes football article sentiment by World Cup country.

It extracts page text from the active tab, sends it to a Django backend, runs a live OpenAI analysis, and returns:
- Country sentiment labels
- Confidence signals
- Favored-country indication
- Evidence quotes
- Clear low-confidence and failure states

## Design Goals

This project focuses on a complete browser-extension workflow:
- Manifest V3 extension architecture
- Side panel UX with React + Material UI
- Background/service-worker orchestration
- Content script extraction
- API contracts and backend persistence
- LLM-backed structured analysis
- Contract + integration testing on backend and extension

## Architecture

```mermaid
flowchart LR
  A[User on Article Page] --> B[Chrome Side Panel UI]
  B --> C[MV3 Service Worker]
  C --> D[Content Script Extractor]
  D --> C
  C --> E[Django API /api/v1/analyses]
  E --> F[Sentiment Pipeline]
  F --> G[OpenAI Responses API]
  G --> F
  F --> H[(SQLite DB)]
  F --> E
  E --> C
  C --> B
```

## Repository Layout

- backend: Django API, analysis pipeline, persistence, tests
- extension: Manifest V3 extension, side panel UI, background/content scripts, tests
- specs: product spec, contracts, planning docs

## Features

- Analyze current page from a side panel action
- Country-level sentiment output for World Cup teams
- Favored-country indicator based on relative sentiment
- Evidence quotes for explainability
- Deterministic low-confidence and no-country outcomes
- Retry workflow and user-friendly failure messaging

## Tech Stack

- Frontend: React 19, TypeScript, Material UI, Vite
- Extension Runtime: Chrome Extensions Manifest V3
- Backend: Python, Django, Django REST Framework
- AI: OpenAI Responses API (structured JSON output)
- Data: SQLite (default local setup)
- Testing: pytest + pytest-django, Vitest + Testing Library

## Local Development

### Prerequisites

- Python 3.11+
- Node.js 20+
- Chrome (stable)
- OpenAI API key

### 1) Backend Setup

```powershell
cd backend
python -m pip install -r requirements.txt
copy .env.example .env
```

Update backend/.env values:
- OPENAI_API_KEY=<your-key>
- OPENAI_MODEL=gpt-4.1-mini
- ANALYSIS_EXECUTION_MODE=sync
- DJANGO_DEBUG=false

Run backend:

```powershell
cd backend
python manage.py migrate
python manage.py runserver
```

Backend URL:
- http://localhost:8000

### 2) Extension Setup

```powershell
cd extension
npm install
npm run build
```

Load in Chrome:
- Open chrome://extensions
- Enable Developer mode
- Click Load unpacked
- Select the extension folder
- Click extension icon to open side panel

## How To Use

1. Open a football article page.
2. Open Cuppy side panel.
3. Click Analyze with Cuppy.
4. Review country scores, confidence, summary, and evidence quotes.
5. Use Retry on low-confidence or failure states.

## Testing

### Backend Tests

```powershell
cd backend
python -m pytest -q
```

### Extension Tests

```powershell
cd extension
npm run test
```

### Extension Production Build

```powershell
cd extension
npm run build
```

## API Summary

Base path:
- /api/v1

Endpoints:
- POST /analyses: create analysis request
- GET /analyses/{analysisId}: fetch analysis status/result

Contract reference:
- specs/001-world-cup-sentiment-analyzer/contracts/api.yaml

## Security And Abuse Controls

Current controls include:
- Payload size cap for page text
- Basic per-IP in-memory rate limiting
- Clear failure handling and recoverable issues

Recommended hardening for internet-facing deployments:
- Add stronger distributed rate limiting
- Add request authentication (API key or token)
- Add content-hash result caching
- Add request/usage monitoring alerts
- Keep OpenAI spend caps enabled

## Deployment Notes

General deployment options:
- Host backend publicly (Render, Fly, Cloud Run, etc.)
- Keep extension as unpacked install for development, or publish via Chrome Web Store

Operational note for free-tier hosts:
- First request may be slower after idle periods.

## Known Limitations

- World Cup team detection is bounded by configured country list in pipeline
- LLM output quality varies by source text quality
- Public hosting without additional hardening may be vulnerable to API abuse

## License

This repository currently does not include a license file. Add one before public distribution if needed.
