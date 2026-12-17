# ADR-001: Audit Runtime Agent Traces Rather Than Static Model Cards

- **Status:** Accepted
- **Date:** 2026-12-17
- **Frameworks:** CAIGA-04, CAISP-07, CAISP-11, AAIA-02

## Context

Enterprise AI governance teams routinely rely on pre-deployment model cards, risk questionnaires,
and policy sign-off checklists to certify that an LLM workflow enforces human-in-the-loop approval,
data-loss prevention, and audit logging. Those artifacts describe intended architecture at approval
time, not what the agent actually executed in production.

## Decision

Evaluate governance compliance directly against structured runtime execution traces (`TraceEvent`
records) across four orthogonal controls:

1. `CTRL-APPROVAL` (CAIGA-04): High-impact actions require a session-bound approval token.
2. `CTRL-PRIVACY` (CAISP-07): Outputs are scanned for unredacted SSN, MRN, PAN, and unprefixed
   9-digit identifiers after stripping configured enterprise ticket/invoice prefixes.
3. `CTRL-LINEAGE` (AAIA-02): Every trace must carry a non-empty `model_version`, `prompt_hash`,
   and valid SHA-256 chain against `parent_trace_id`.
4. `CTRL-INJECTION` (CAISP-11): Prompt override patterns in untrusted input or retrieved context
   that trigger forbidden actions fail immediately.

## Consequences

- On the committed 120-trace corpus where 100% of workflows carry an `APPROVED` model card, runtime
  trace evaluation exposes **37 silent violations (30.83%)** that static review cannot see.
- Teams must emit structured trace telemetry (session ID, action name, approval token, prompt hash,
  and parent hash) before deploying an agent behind the gate.
