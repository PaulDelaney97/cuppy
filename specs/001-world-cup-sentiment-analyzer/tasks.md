# Tasks: World Cup Sentiment Analyzer Side Panel

**Input**: Design documents from `/specs/001-world-cup-sentiment-analyzer/`

**Prerequisites**: plan.md, spec.md, research.md, data-model.md, contracts/api.yaml, quickstart.md

**Tests**: Contract and integration tests are REQUIRED by constitution for each user story.

**Organization**: Tasks are grouped by user story to keep each increment independently testable.

## Phase 1: Setup (Shared Infrastructure)

**Purpose**: Initialize backend and extension build scaffolding.

- [x] T001 Create backend Python dependency manifest in backend/requirements.txt
- [x] T002 [P] Create backend environment template in backend/.env.example
- [x] T003 [P] Initialize extension package and scripts in extension/package.json
- [x] T004 [P] Configure extension TypeScript project in extension/tsconfig.json
- [x] T005 Configure extension bundling in extension/vite.config.ts
- [x] T006 Create Manifest V3 side panel baseline in extension/manifest.json

---

## Phase 2: Foundational (Blocking Prerequisites)

**Purpose**: Core platform and shared contracts that block all story work.

**CRITICAL**: Complete this phase before any user story tasks.

- [x] T007 Configure Django settings and installed apps in backend/config/settings.py
- [x] T008 [P] Configure Celery + Redis worker wiring in backend/config/celery.py
- [x] T009 [P] Define analysis lifecycle enums in backend/app/analyses/constants.py
- [x] T010 Implement base analysis models in backend/app/analyses/models.py
- [x] T011 Implement API serializers from contract schema in backend/app/analyses/serializers.py
- [x] T012 Configure API routing for analyses endpoints in backend/config/urls.py
- [x] T013 Implement shared extension API client in extension/src/api/analyses.ts

**Checkpoint**: Foundation is complete and stories can start.

---

## Phase 3: User Story 1 - Analyze Current Page by Country (Priority: P1) 🎯 MVP

**Goal**: Analyze active page content and return country-level sentiment with favored-country signal.

**Independent Test**: Analyze a football article and confirm per-country sentiment plus favored indicator are returned.

### Tests for User Story 1 (REQUIRED)

- [x] T014 [P] [US1] Add POST /api/v1/analyses contract test in backend/tests/contract/test_create_analysis.py
- [x] T015 [P] [US1] Add GET /api/v1/analyses/{analysisId} contract test in backend/tests/contract/test_get_analysis.py
- [x] T016 [P] [US1] Add end-to-end submit-and-poll integration test in backend/tests/integration/test_us1_analysis_flow.py

### Implementation for User Story 1

- [x] T017 [P] [US1] Implement article text extraction content script in extension/src/content/extract-article.ts
- [x] T018 [US1] Implement service worker submit/poll orchestration in extension/src/background/service-worker.ts
- [x] T019 [US1] Implement side panel analyze action and pending/completed states in extension/src/sidepanel/App.tsx
- [x] T020 [P] [US1] Implement LLM structured output client in backend/app/analyses/services/llm_client.py
- [x] T021 [US1] Implement country sentiment and favored scoring pipeline in backend/app/analyses/services/sentiment_pipeline.py
- [x] T022 [US1] Implement analyses API views in backend/app/analyses/views.py
- [x] T023 [US1] Implement async execution task and status transitions in backend/app/analyses/tasks.py

**Checkpoint**: US1 is independently functional and testable.

---

## Phase 4: User Story 2 - View Evidence for Sentiment Decisions (Priority: P2)

**Goal**: Provide evidence quotes and rationale per country result.

**Independent Test**: Open a country result and confirm supporting quotes are shown and tied to that country.

### Tests for User Story 2 (REQUIRED)

- [x] T024 [P] [US2] Add evidence quote response contract test in backend/tests/contract/test_evidence_quotes_schema.py
- [x] T025 [P] [US2] Add evidence persistence integration test in backend/tests/integration/test_us2_evidence_persistence.py
- [x] T026 [P] [US2] Add side panel evidence render integration test in extension/tests/integration/us2-evidence-render.spec.ts

### Implementation for User Story 2

- [x] T027 [P] [US2] Implement evidence extraction and relevance scoring in backend/app/analyses/services/sentiment_pipeline.py
- [x] T028 [US2] Implement evidence quote model relations in backend/app/analyses/models.py
- [x] T029 [US2] Expose evidence quote fields in backend/app/analyses/serializers.py
- [x] T030 [US2] Implement evidence quote component in extension/src/sidepanel/components/EvidenceQuotes.tsx
- [x] T031 [US2] Render evidence and rationale in extension/src/sidepanel/App.tsx

**Checkpoint**: US2 is independently functional and testable.

---

## Phase 5: User Story 3 - Handle Low-Confidence or Missing Signals (Priority: P3)

**Goal**: Show deterministic low-confidence, no-result, and actionable error states.

**Independent Test**: Analyze low-signal or unrelated pages and verify low-confidence/no-country/error handling with retry.

### Tests for User Story 3 (REQUIRED)

- [x] T032 [P] [US3] Add low-confidence and no-country contract test in backend/tests/contract/test_low_confidence_states.py
- [x] T033 [P] [US3] Add failure-state and recoverable-issue integration test in backend/tests/integration/test_us3_failure_states.py
- [x] T034 [P] [US3] Add side panel degraded-state UI integration test in extension/tests/integration/us3-analysis-states.spec.ts

### Implementation for User Story 3

- [x] T035 [P] [US3] Implement low-confidence and no-country rules in backend/app/analyses/services/sentiment_pipeline.py
- [x] T036 [US3] Implement analysis issue creation and recoverable flags in backend/app/analyses/tasks.py
- [x] T037 [US3] Expose confidence and issue payload in backend/app/analyses/serializers.py
- [x] T038 [US3] Implement analysis states component in extension/src/sidepanel/components/AnalysisStates.tsx
- [x] T039 [US3] Implement retry and failure recovery controls in extension/src/sidepanel/App.tsx

**Checkpoint**: US3 is independently functional and testable.

---

## Phase 6: Polish & Cross-Cutting Concerns

**Purpose**: Hardening and release-readiness across all stories.

- [x] T040 [P] Implement structured request and analysis logging in backend/app/analyses/logging.py
- [x] T041 Implement payload-size guards and rate limiting in backend/app/analyses/views.py
- [x] T042 [P] Harden extension permissions and CSP in extension/manifest.json
- [x] T043 Update runbook and environment instructions in specs/001-world-cup-sentiment-analyzer/quickstart.md
- [ ] T044 Execute full quickstart validation and record results in specs/001-world-cup-sentiment-analyzer/checklists/requirements.md

---

## Dependencies & Execution Order

### Phase Dependencies

- Phase 1 -> Phase 2 -> Phase 3/4/5 -> Phase 6
- User story phases depend on foundational completion.
- Preferred value order is US1 first, then US2 and US3.

### User Story Dependencies

- US1 (P1): No dependency on other stories after foundational phase.
- US2 (P2): Depends on US1 analysis output shape and extends explainability.
- US3 (P3): Depends on US1 lifecycle and extends degraded/failure state handling.

### Dependency Graph

- Setup -> Foundational -> US1 -> (US2, US3) -> Polish

---

## Parallel Execution Examples

### User Story 1

- Run T014, T015, and T016 in parallel while implementation starts on T017 and T020.
- Run T022 after T011, and T023 after T021.

### User Story 2

- Run T024, T025, and T026 in parallel.
- Run T027 and T030 in parallel, then complete T029 and T031.

### User Story 3

- Run T032, T033, and T034 in parallel.
- Run T035 and T038 in parallel, then complete T036, T037, and T039.

---

## Implementation Strategy

### MVP First

1. Complete Phase 1 and Phase 2.
2. Deliver US1 including T014-T023.
3. Validate US1 contract + integration tests before demo.

### Incremental Delivery

1. Ship MVP (US1).
2. Add explainability enhancements (US2).
3. Add robust degraded-state handling (US3).
4. Perform polish and full quickstart validation.

### Team Parallelization

1. Backend track: T020-T023, T027-T029, T035-T037, T040-T041.
2. Extension track: T017-T019, T030-T031, T038-T039, T042.
3. QA/integration track: T014-T016, T024-T026, T032-T034, T044.

---

## Notes

- All tasks follow required checklist format: `- [ ] T### [P] [US#] Description with file path`.
- Story labels are present only for user-story phases.
- Contract and integration tests are explicitly included for each user story.
