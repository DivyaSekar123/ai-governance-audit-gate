# ADR-005: Measurement Boundary and Synthetic Corpus Limits

- **Status:** Accepted
- **Date:** 2026-12-17

## Context

Portfolio and benchmark repositories frequently overclaim by treating synthetic fixture zeros as
universal guarantees. Auditors and lead engineers need an explicit statement of what the tool
proves versus what requires production telemetry and human legal/clinical review.

## Decision

Publish explicit measurement boundaries in both this ADR and the README:

1. **Resolution floor on sample size:** Across 120 static-passing traces, the minimum detectable
   non-zero rate is `1/120` (**0.83% resolution floor**). Across 83 benign traces, a measured `0`
   false-positive count only rules out rates above `1/83` (**1.2% benign FP floor**).
2. **Declared vs. observed inputs:** The `6.0` review minutes per flagged trace and per-control
   `incident_cost_units` in `configs/policy.json` are declared policy assumptions, not stopwatch
   field measurements. Ratios and violation counts are the machine-independent headline numbers.
3. **Out-of-band threats not visible in traces:** Compromised approval issuers (valid token signed
   by a hijacked account), unlogged shadow API calls that bypass the telemetry pipeline, and
   purely semantic hallucinations without structured PHI or forbidden tool calls cannot be caught
   from trace JSONL alone.

## Consequences

- Every claim in `README.md` is traceable to executed code and bounded by explicit sample-size
  resolution floors.
