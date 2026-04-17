# Product Requirements — MAIN

<!--
Location: /requirements/MAIN.md
Purpose: High-level, single-source overview of product requirements and structure.
-->

## Table of contents
- Purpose & scope
- Vision statement
- Target audience & stakeholders
- Goals & success metrics
- High-level features / epics
- Non-functional requirements
- Assumptions & constraints
```markdown
# Argus — Product Requirements (MAIN)

<!--
Location: /requirements/MAIN.md
Purpose: Project-level single-source overview of product requirements and structure for Argus — the AI Platform Health Monitoring Service.
-->

## Table of contents
- Purpose & scope
- Vision statement
- Target audience & stakeholders
- Goals & success metrics
- High-level features / epics
- Non-functional requirements
- Assumptions & constraints
- Dependencies
- Out of scope
- Document structure & maintenance
- Revision history
- Glossary

## Purpose & scope
Purpose: Provide a concise, authoritative main page for Argus requirements that orients contributors, links to detailed requirement artifacts, and sets project-level priorities.

Scope:
- Product intent and priorities for Argus as a platform health monitoring system
- Top-level epics, acceptance criteria expectations and owners
- Organizational rules and file conventions for requirements in this directory

## Vision statement
Deliver a reliable, auditable, and safety-first monitoring service that detects platform health regressions, correlates them with provider outages, and guides humans through safe remediation steps using deterministic scoring + AI-assisted context and recommendations.

## Target audience & stakeholders
- Primary users: SREs, On-call engineers, Platform owners
- Product manager: (owner TBD)
- Engineering lead: (owner TBD)
- Design lead: (if UI design work is required)
- QA lead: (owner TBD)
- Integrations/ops: Cloud platform team, Security/Compliance

Notes: Replace (owner TBD) with actual names in each REQ/EPIC file.

## Goals & success metrics
- Goal A — Reliable detection: reliably detect actionable incidents.
    - Metric: Precision >= 90% for incidents above the 'Degraded' threshold; false positive rate < 10% in production validation.
- Goal B — Safe automation: prevent unsafe automated actions without human approval.
    - Metric: 100% of traffic-flip actions require an explicit approval token; 0 unauthorized flips in audits.
- Goal C — Fast time-to-awareness: reduce median time-to-detect and time-to-acknowledge incidents.
    - Metric: median time-to-detect < 2 minutes for critical alarms; median time-to-acknowledge < 10 minutes after escalation.
- Goal D — Useful AI context: AI-generated summaries must improve operator triage speed.
    - Metric: operator-rated usefulness >= 4/5 in initial user studies.

Progress measurement: instrumented analytics, incident audit records, and periodic operator surveys.

## High-level features / epics
Each epic MUST include: purpose, acceptance criteria, owner, success metrics, and implementation milestones. Create one file per epic (e.g., EPIC-001-core-onboarding.md).

- EPIC-001 — Core monitoring engine
    - Summary: Runnable, configurable monitoring engine that executes health checks, computes deterministic health scores, persists incidents, and exposes a CLI/HTTP status endpoint.
    - Key outcomes: deterministic scoring implementation, single-cycle and continuous modes, configuration validation, lightweight status API.

- EPIC-002 — Data ingestion & dependency correlation
    - Summary: ingest metrics/logs/alarm signals and correlate with cloud provider outage feeds (AWS) and service dependency graphs.
    - Key outcomes: robust ingestion abstraction, retries/backoff, mapping of dependency impact to score.

- EPIC-003 — Notification & escalation flows
    - Summary: configurable channel integrations (Teams webhooks, Twilio SMS/voice), staged escalations, and approval workflow for remediation actions.
    - Key outcomes: teams/webhook integration, SMS/voice escalation (dry-run when creds missing), approval token lifecycle, audit trails.

- EPIC-004 — AI context & summarization
    - Summary: generate concise incident summaries, remediation recommendations, and confidence metadata using an LLM with safety controls and deterministic guardrails.
    - Key outcomes: deterministic score remains source-of-truth; LLM used only for summarization and suggested next steps; input redaction and cost controls.

- EPIC-005 — Portal & dashboard
    - Summary: simple web portal to view incidents, acknowledge, approve actions, and view historical trends.
    - Key outcomes: incident list, per-incident timeline, approve endpoint, basic authentication.

- EPIC-006 — Security & compliance
    - Summary: secrets handling, encryption-at-rest, role-based access for approve actions, and audit logging.

For each EPIC: create REQ/acceptance artifacts, list owners, and add test scenarios under `requirements/tests/`.

## Non-functional requirements
- Reliability: SLO for monitoring pipeline; target 99.9% availability for control-plane endpoints.
- Performance: single-cycle execution should complete within configured window (default: 30s) for average monitored footprint.
- Scalability: support multi-app and multi-region monitoring; engine designed for modest horizontal scaling.
- Security: secrets via env or vault; TLS for any network endpoints; role-based approvals.
- Observability: structured logs (structlog), metrics, and tracing hooks to measure detection and notification latencies.
- Privacy: redact sensitive environment values from AI prompts and logs.

Concrete platform constraints:
- Python >= 3.11 (see pyproject.toml)
- Primary runtime libraries: OpenAI (for summarization), Twilio (notifications), FastAPI (portal), aiosqlite (persistence).

## Assumptions & constraints
- Assumptions:
    - Target operators have access to Teams/Twilio or equivalent channels.
    - AWS outage feeds or an equivalent incident feed will be available for correlation.
    - Operators will run Argus in an environment with network access to monitored services and cloud provider APIs.
- Constraints:
    - No automated destructive actions without explicit approval.
    - Cost constraints for LLM usage; rate-limiting and sampling are required.

## Dependencies
- Internal: shared telemetry, platform auth service (if present)
- External:
    - OpenAI (LLM summarization)
    - Twilio (SMS/voice)
    - Teams (webhook)
    - AWS status feeds / APIs for outage correlation
    - SQLite (local audit store) via `aiosqlite`

## Out of scope
- Mobile client app
- Large-scale analytics pipelines and long-term metrics storage (beyond lightweight trends)
- Autonomous remediation without human approval

## Document structure & maintenance
- File convention: <TYPE>-<ID>-<short-title>.md (e.g., EPIC-001-core-monitoring.md, REQ-123-approval-workflow.md)
- Each requirement file MUST include:
    - Overview and motivation
    - Acceptance criteria (scenarios + pass/fail)
    - Test plan or QA checklist
    - Owner and reviewer(s)
    - Links to designs, config schema, and related technical notes
- Review cadence: track changes via PR; critical requirements require review by Eng lead and QA; annual review minimum.
- Owner of this MAIN doc: repo maintainers (update with an explicit name once product ownership is assigned).

## Revision history
- v0.1 — Argus-specific MAIN created (2026-04-11) — author: repo maintainer

## Glossary
- Deterministic score — the numeric health score computed from availability, error rate, latency, alarms, and dependency health. This is the source of truth for automation.
- Dry-run — operational mode where actions are logged but not executed (default for destructive actions).
- Approval token — single-use token required to execute protected remediation actions (e.g., traffic flip).

Notes:
- Link each epic and requirement from this MAIN page.
- Keep this page high-level; move detailed requirements into their own files and add linking references from the EPICs.

```
