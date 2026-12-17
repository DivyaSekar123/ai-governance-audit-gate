# ADR-002: Choose Deterministic Python Stdlib and SQLite Over LLM-as-a-Judge

- **Status:** Accepted
- **Date:** 2026-12-17
- **Category:** Boring-choice architectural decision

## Context

A common impulse in AI governance tooling is to deploy a second LLM ("LLM-as-a-judge") to grade
agent traces for policy violations, paired with a cloud warehouse or vector store. That introduces
three severe audit defects: non-deterministic verdicts across model updates, outbound PHI/PII
transmission to third-party inference APIs, and unexplainable pass/fail decisions during external
CAIGA/AAIA examinations.

## Decision

Implement the entire runtime audit engine in Python 3.11+ stdlib (`re`, `hashlib`, `json`,
`dataclasses`) with SQLite (`data/ai_audit_schema.sql`) for persisted analytical views
(`v_violations_by_workflow`, `v_control_failure_rates`, `v_remediation_priority`).

## Alternatives Rejected

- **LLM-as-a-judge:** Non-deterministic, costs per token, requires outbound network calls, and
  cannot guarantee identical audit verdicts across CI runs or regulatory re-examinations.
- **External graph or cloud OLAP warehouse:** Adds infrastructure dependencies that prevent an
  auditor from reproducing findings on an air-gapped laptop.

## Consequences

- Zero external runtime dependencies and 100% bit-for-bit reproducible verdicts across Python
  3.11, 3.12, and 3.13.
- Semantic policy nuances (for example, subtle medical advice drift without structured identifiers
  or forbidden tool calls) are intentionally outside scope and documented in ADR-005.
