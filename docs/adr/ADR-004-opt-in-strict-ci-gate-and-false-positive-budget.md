# ADR-004: Opt-In Strict CI Blocking Paired With a Zero-Noise False-Positive Budget

- **Status:** Accepted
- **Date:** 2026-12-17

## Context

During the `v0.1.0` build (commit `94cf094`), an overly broad 9-digit privacy regex flagged every
benign `TKT-`, `INV-`, and `CLM-` reference ID, generating **83/83 benign false positives
(100.0%)** and inflating human review load from 3.7h to 12.0h. If a blocking CI gate ships with
high false-positive noise, engineering teams bypass it within a week.

## Decision

1. Default `strict_mode` to `false` in `configs/policy.json` so teams can baseline silent
   violations in advisory mode (`exit 0`) before flipping `--strict` (`exit 1`) in CI.
2. Require explicit prefix exclusion (`privacy_exclude_prefixes` in `configs/policy.json`) and a
   pinned regression test (`test_regression_benign_reference_prefixes_do_not_trigger_privacy_alert`)
   so benign enterprise IDs produce 0 false positives on the reference corpus.

## Consequences

- Balanced runtime gating catches all 37 true violations while keeping benign false positives at
  0/83 (bounded by the 1.20% benign resolution floor).
- Teams can tune `max_silent_violation_rate_pct` downward incrementally during rollout instead of
  choosing between total blindness and immediate build breakage.
