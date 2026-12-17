# ADR-003: Isolate Telemetry Ingestion Behind an Offline JSON/JSONL Wire Adapter

- **Status:** Accepted
- **Date:** 2026-12-17

## Context

Production AI platforms emit traces in heterogeneous vendor formats (OpenTelemetry spans,
LangSmith runs, Azure AI Foundry logs, or Bedrock invocation logs). Tightly coupling the audit
engine to any single SDK creates credential dependencies, network flakiness, and brittle tests.

## Decision

Define a strict offline wire contract in `src/ai_audit_gate/adapter.py` consuming normalized
`model_cards.json` and `agent_traces.jsonl` files. Validate every required field and JSON type at
the ingestion boundary, raising `ValueError` (mapped by `cli.py` to exit code `2`) on malformed
inputs before any evaluation runs.

## Consequences

- Core evaluation logic and all 83 unit tests run completely offline with zero API keys.
- Exit code `2` cleanly distinguishes broken telemetry ingestion ("the tool could not answer")
  from exit code `1` ("the tool answered no: silent violations exceeded policy").
- Integrating a new enterprise telemetry platform requires only a thin exporter that writes the
  documented JSONL schema.
