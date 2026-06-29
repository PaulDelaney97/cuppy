# Quickstart: World Cup Sentiment Analyzer Side Panel

## Goal
Validate end-to-end behavior for Chrome side panel -> Django API -> LLM sentiment response.

## Prerequisites
- Node.js 20+
- Python 3.11+
- Chrome (current stable)
- OpenAI API key (or configured LLM provider key)

## Setup
1. Backend setup
   - Create virtual environment and install dependencies.
   - Configure env vars: OPENAI_API_KEY, DJANGO_SETTINGS_MODULE, allowed origins.
   - Run database migrations.
   - Start Django API server.
2. Extension setup
   - Install frontend dependencies.
   - Build extension bundle.
   - Load unpacked extension in Chrome Developer Mode.

## Suggested Commands
1. Backend
   - `python -m venv .venv`
   - `.venv\\Scripts\\activate`
   - `pip install -r backend/requirements.txt`
   - `set DJANGO_SETTINGS_MODULE=config.settings`
   - `python backend/manage.py migrate`
   - `python backend/manage.py runserver`
2. Extension
   - `cd extension`
   - `npm install`
   - `npm run build`
3. Test execution
   - `pytest backend/tests`

## Validation Scenarios
1. Happy path: favored country detected
   - Open a sports article that clearly praises one World Cup team.
   - Open side panel and click Analyze Current Page.
   - Wait for processing state to transition from pending to completed.
   - Expected:
     - Country list appears with sentiment labels.
     - One country is marked as favored.
     - At least one evidence quote is shown for top result.
2. Mixed sentiment path
   - Open article with both praise and criticism for a team.
   - Expected:
     - Sentiment may be neutral or low-confidence depending on evidence distribution.
     - Confidence indicator is shown.
3. No-country path
   - Open unrelated non-football page and run analysis.
   - Expected:
     - No-country or low-confidence state rendered clearly.
     - No crash or blank state.
4. Failure messaging path
   - Temporarily disable backend or use invalid API key.
   - Expected:
     - User-friendly error shown in side panel.
     - Retry action is available.

## Contract and Model References
- API Contract: [contracts/api.yaml](contracts/api.yaml)
- Data model: [data-model.md](data-model.md)

## Done Criteria
- All four scenarios complete without UI dead-end.
- Response payload matches contract schema.
- Observed outputs satisfy SC-001 through SC-005 from spec.md.

## Implementation Validation Snapshot
- Phase 1-3 scaffolding and US1 wiring completed.
- Contract and integration test files exist for US1-US3 in `backend/tests` and `extension/tests`.
- Full runtime quickstart execution requires local dependency installation and browser loading.
