<!--
Sync Impact Report
- Version change: N/A -> 1.0.0
- Modified principles:
	- [PRINCIPLE_1_NAME] -> I. User Value by Independent Story Slices
	- [PRINCIPLE_2_NAME] -> II. Explainable AI Outputs
	- [PRINCIPLE_3_NAME] -> III. Security and Privacy by Default
	- [PRINCIPLE_4_NAME] -> IV. Contract and Integration Testing Required
	- [PRINCIPLE_5_NAME] -> V. Observable, Deterministic Operations
- Added sections:
	- Technical and Delivery Constraints
	- Workflow and Quality Gates
- Removed sections:
	- None
- Templates requiring updates:
	- ✅ updated: .specify/templates/plan-template.md
	- ✅ updated: .specify/templates/spec-template.md
	- ✅ updated: .specify/templates/tasks-template.md
	- ✅ checked (no change required): .specify/templates/checklist-template.md
	- ⚠ pending: .specify/templates/commands/ (directory not present)
- Runtime guidance updates:
	- ✅ updated: .github/copilot-instructions.md
- Deferred TODOs:
	- None
-->

# Cuppy Constitution

## Core Principles

### I. User Value by Independent Story Slices
Every feature MUST be decomposed into independently testable user stories ordered by business priority. The team MUST be able to deliver User Story 1 as a standalone MVP without requiring unfinished lower-priority stories. Rationale: this enforces incremental value delivery and reduces integration risk.

### II. Explainable AI Outputs
Any AI-generated analysis MUST include traceable evidence and confidence. Sentiment or ranking outputs MUST be accompanied by source-grounded snippets or quotes when available, plus explicit confidence metadata and clear low-confidence behavior. Rationale: explainability is essential for user trust and auditability.

### III. Security and Privacy by Default
Secrets MUST never be embedded in client-side browser extension code. Backend services MUST handle model credentials server-side and MUST avoid logging raw page content unless explicitly redacted for operational need. Network calls MUST use authenticated, least-privilege configurations and enforce CORS policies appropriate to extension origins. Rationale: the product processes user browsing content and must minimize exposure risk.

### IV. Contract and Integration Testing Required
Each feature MUST define and maintain API contract tests for externally consumed endpoints and integration tests for primary user journeys. A story is not complete until its contract and integration checks pass for that slice or an explicit, approved exception is documented in the plan. Rationale: this prevents regressions across extension-backend boundaries.

### V. Observable, Deterministic Operations
Analysis workflows MUST produce deterministic terminal states (`completed`, `low_confidence`, `failed`) and structured logs for request lifecycle observability. Timeouts, retries, and user-facing error states MUST be explicit and actionable. Rationale: asynchronous AI workflows are failure-prone without clear operational controls.

## Technical and Delivery Constraints

- Browser client implementations MUST target Chrome Extension Manifest V3 and side panel interaction patterns.
- Frontend UI implementations MUST use React unless an amendment is approved.
- Backend service implementations MUST use Python with Django and Django REST Framework unless an amendment is approved.
- AI processing MUST use structured output contracts (schema-validated JSON) between model layer and application layer.
- Major architecture deviations from approved spec/plan documents MUST be justified in the implementation plan's constitution check.

## Workflow and Quality Gates

- Work MUST flow through `spec.md` -> `plan.md` -> `tasks.md` before implementation begins.
- `plan.md` MUST include a constitution check section with pass/fail status against all core principles.
- `tasks.md` MUST include explicit tasks for contract and integration validation for each implemented user story.
- Pull requests MUST cite which user story slice they complete and which tests validate that slice.
- Release readiness MUST include quickstart scenario verification and confirmation of deterministic terminal states.

## Governance

This constitution supersedes conflicting local practices in this repository.

Amendment procedure:
- Amendments MUST include a rationale, impacted principles/sections, and migration impact.
- Amendments MUST be reflected in related templates and runtime guidance files in the same change set.
- Amendments are approved when repository maintainers accept the update pull request.

Versioning policy:
- MAJOR: Backward-incompatible governance changes or principle removals/redefinitions.
- MINOR: New principle/section or materially expanded guidance.
- PATCH: Clarifications, typo fixes, or wording refinements without semantic change.

Compliance review expectations:
- Every plan and task generation cycle MUST include a constitution alignment check.
- Reviewers MUST block merges when mandatory principles are not satisfied or not explicitly waived.

**Version**: 1.0.0 | **Ratified**: 2026-06-26 | **Last Amended**: 2026-06-26
