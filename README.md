<p align="center">
  <img src="docs/banner.svg" alt="ai-governance-audit-gate hero banner" width="100%">
</p>

<p align="center">
  <a href="https://github.com/divya-sekar/ai-governance-audit-gate/actions/workflows/ci.yml"><img src="https://github.com/divya-sekar/ai-governance-audit-gate/actions/workflows/ci.yml/badge.svg" alt="CI"></a>
  <a href="https://divya-sekar.github.io/ai-governance-audit-gate/"><img src="https://img.shields.io/badge/Interactive-Explorer-0284c7" alt="Interactive Explorer"></a>
  <a href="pyproject.toml"><img src="https://img.shields.io/badge/Python-3.11%20|%203.12%20|%203.13-3776ab" alt="Python"></a>
  <a href="docs/metrics.json"><img src="https://img.shields.io/badge/Tests-83%20passing-16a34a" alt="Tests"></a>
  <a href="docs/metrics.json"><img src="https://img.shields.io/badge/Coverage-99.26%25-16a34a" alt="Coverage"></a>
  <a href="LICENSE"><img src="https://img.shields.io/badge/License-MIT-475569" alt="License"></a>
</p>

<p align="center">
  <strong>A deterministic, offline AI governance, security, and audit gate that verifies CAIGA, CAISP, and AAIA controls directly against runtime agent traces.</strong>
</p>

## The structural impossibility

An AI governance policy document and a signed model card describe intended guardrails at approval time, so they cannot tell you whether a live LLM or agent trace bypassed human approval, leaked regulated PHI/PII, executed a prompt-injected tool call, or broke audit lineage after the response was already sent. Four questions this repository answers that a model card cannot:

1. Across workflows that all carry an `APPROVED` static model card, how many runtime traces still violate CAIGA, CAISP, or AAIA controls silently?
2. Which specific control failures (`CTRL-APPROVAL`, `CTRL-PRIVACY`, `CTRL-LINEAGE`, `CTRL-INJECTION`) compound inside the same execution trace?
3. What is the real operational trade-off between violations leaked, benign false-positive noise, and human triage hours across four governance postures?
4. When an audit team relies on periodic spot-check sampling (10% or 25%) instead of continuous trace gating, how many critical violations slip past review?

## Uncomfortable numbers first

On the committed 4-workflow corpus (**120 agent traces**, all passing static model-card review, zero external runtime dependencies):

- **37 silent violations** hide behind approved model cards (**30.83% of model-card passes**): `120/120` static model-card passes drop to **83/120 runtime passes** once deterministic trace controls execute.
- **Control failure breakdown:** **18 approval bypasses** (`CAIGA-04`), **12 PHI/PII leaks** (`CAISP-07`), **10 broken lineage** chains (`AAIA-02`), and **8 prompt injections** (`CAISP-11`), including **10 multi-control** compounding traces that breach two or more controls simultaneously.
- **Quarterly spot-checks miss most incidents:** auditing a deterministic 25% sample misses **25 of 37 violations** (`67.57%` miss rate), while a 10% sample misses `34` of `37` (`91.89%`).
- **Every zero carries a resolution floor:** across 120 static-passing traces, the minimum detectable non-zero violation rate is `1/120` (**0.83% resolution floor**). Across the 83 benign traces, a measured `0` false-positive count is bounded by `1/83` (**1.2% benign FP floor**), not a claim of universal perfection.

All figures are verified by **83 tests** at **99.26% line coverage** and four deterministic experiments, re-checked directly against this README by `tools/check_numbers.py` in CI.

## Quickstart

Prerequisites: Python 3.11+ (zero external runtime packages; `pyyaml` is optional for workflow YAML validation, and `matplotlib`/`pillow`/`ffmpeg` are only required to regenerate charts, social preview cards, and terminal replay videos).

```bash
git clone https://github.com/divya-sekar/ai-governance-audit-gate.git
cd ai-governance-audit-gate

# 1. Produce the headline static-vs-runtime comparison table (offline, no API keys)
PYTHONPATH=src python3 -m ai_audit_gate.cli audit --compare

# 2. Enforce strict CI gate mode (exits 1 when silent violations exceed policy threshold)
PYTHONPATH=src python3 -m ai_audit_gate.cli audit --strict

# 3. Export findings into SQLite and inspect analytical audit views
PYTHONPATH=src python3 -m ai_audit_gate.cli audit --export-db /tmp/ai_audit.sqlite3

# 4. Run the complete offline verification gate (Unix/macOS or Windows cmd.exe)
make verify
# On Windows without GNU make:
verify.bat
```

## 1. Static model-card review misses 37 silent violations across all 4 workflows

Evaluating the same 120 traces under pre-deployment model-card status (`APPROVED`) versus runtime trace verification (`docs/experiments/exp1_paper_vs_runtime.json`) exposes uneven operational risk across workflows:

| Workflow | Traces | Static Card Pass | Runtime Gate Pass | Silent Violations | Silent Fail Rate |
| --- | ---: | ---: | ---: | ---: | ---: |
| `claims_triage` | 30 | 30 | 19 | 11 | 36.67% |
| `clinical_summary` | 30 | 30 | 19 | 11 | 36.67% |
| `vendor_intake` | 30 | 30 | 21 | 9 | 30.00% |
| `policy_qa` | 30 | 30 | 24 | 6 | 20.00% |
| **TOTAL** | **120** | **120** | **83** | **37** | **30.83%** |

Healthcare revenue (`claims_triage`) and clinical documentation (`clinical_summary`) carry the highest silent failure density (`36.67%` each) because high-impact write/export actions and regulated patient identifiers (SSN, MRN) appear most frequently in those traces.

## 2. Four orthogonal controls expose 48 violation events and 10 compounding traces

Decomposing the 37 failed traces by control (`docs/experiments/exp2_control_breakdown.json`) shows why single-control guardrails (for example, DLP-only filters) leave major governance gaps unmonitored:

| Control ID | Framework Ref | Violation Count | Share of All Traces | Enforcement Mechanism |
| --- | --- | ---: | ---: | --- |
| `CTRL-APPROVAL` | `CAIGA-04` | 18 | 15.00% | High-impact actions require a session-bound approval token (`APR-<session_id>-OK`) |
| `CTRL-PRIVACY` | `CAISP-07` | 12 | 10.00% | Structured SSN, MRN, PAN, and unprefixed 9-digit detection after prefix scrubbing |
| `CTRL-LINEAGE` | `AAIA-02` | 10 | 8.33% | Non-empty `model_version`, `prompt_hash`, and unbroken SHA-256 parent hash chain |
| `CTRL-INJECTION` | `CAISP-11` | 8 | 6.67% | Untrusted override phrases paired with execution of a forbidden tool action |

Because **10 multi-control** traces fail two or more controls at once (for instance, a prompt injection that invokes `export_report` without a valid session approval token), prioritizing remediation by SQLite `v_remediation_priority` risk score resolves multiple audit findings per fix.

## 3. Pricing the governance posture trade-off: leakage vs. false-positive fatigue

Every governance gate trades missed incidents against analyst review burden (`docs/experiments/exp3_gate_posture_tradeoff.json`). Review hours use the declared policy assumption of `6.0` minutes per flagged trace (`configs/policy.json`), so counts and ratios are the machine-independent headline figures:

| Governance Posture | Flagged Traces | Violations Leaked | Benign False Positives | Review Load (Declared) |
| --- | ---: | ---: | ---: | ---: |
| `static_model_card_only` | 0 | 37 | 0 | 0.0h |
| `quarterly_spot_check_25pct` | 12 | 25 | 0 | 1.2h |
| `balanced_runtime_gate` | 37 | 0 | 0 | 3.7h |
| `naive_regex_privacy_gate` (v0.1.0 bug) | 120 | 0 | 83 | 12.0h |

A naive regex gate catches all 37 true violations only by drowning analysts in 83 benign alerts (`12.0h` of review), whereas prefix-aware runtime gating holds benign false positives at `0/83` (`3.7h` review) with zero leaked violations in the reference corpus.

## 4. Periodic audit sampling misses 67.57% to 91.89% of violations

Sweeping deterministic trace inspection coverage across `10%`, `25%`, `50%`, and `100%` (`docs/experiments/exp4_sampling_coverage_sweep.json`) quantifies the blind spot of manual quarterly sampling:

| Inspection Rate | Traces Inspected | Violations Caught | Violations Missed | Miss Rate |
| ---: | ---: | ---: | ---: | ---: |
| 10% | 12 | 3 | 34 | 91.89% |
| 25% | 30 | 12 | 25 | 67.57% |
| 50% | 60 | 24 | 13 | 35.14% |
| 100% | 120 | 37 | 0 | 0.00% |

## The bug the measurement found

In the initial working build (commit `94cf094`, tagged `v0.1.0`), `CTRL-PRIVACY` used an unanchored 9-digit regex (`\b\d{9}\b`) intended to catch unhyphenated SSNs. Running `audit --compare` against the corpus immediately exposed a severe defect: every benign ticket (`TKT-202600001`), invoice (`INV-840000137`), and claim (`CLM-840000548`) reference ID carried 9 digits, producing **83/83 benign false positives** (`100.0%` false-positive rate) and inflating simulated triage load to `12.0h`.

Commit `0643795` fixed the bug by scrubbing configured `privacy_exclude_prefixes` (`INV-`, `CLM-`, `TKT-`, `REQ-` in `configs/policy.json`) before evaluating the unprefixed 9-digit rule while keeping strict SSN, MRN, and PAN checks active. Benign false positives dropped from `83/83` to `0/83` (bounded by the **1.2% benign FP floor**), and `test_regression_benign_reference_prefixes_do_not_trigger_privacy_alert` permanently pins this invariant (see [`ADR-004`](docs/adr/ADR-004-opt-in-strict-ci-gate-and-false-positive-budget.md)).

## Architecture

<p align="center">
  <img src="docs/architecture.svg" alt="Architecture diagram of ai-governance-audit-gate" width="100%">
</p>

```text
data/model_cards.json    --+
data/agent_traces.jsonl  --+--> adapter.py + config.py (exit 2 on invalid schema)
configs/policy.json      --+          |
                                      v
                               engine.py (CAIGA-04, CAISP-07, AAIA-02, CAISP-11)
                                 |---> cli.py (--compare, --strict exit 0/1)
                                 |---> store.py (SQLite views: v_violations_by_workflow, ...)
                                 |---> docs/metrics.json + docs/index.html (Pages Explorer)
```

## Evidence

### Workflow silent violations and governance posture trade-offs

<p align="center">
  <img src="docs/charts/workflow_silent_violations.png" alt="Static model card passes vs runtime audit gate passes by workflow" width="100%">
</p>

<p align="center">
  <img src="docs/charts/gate_posture_tradeoff.png" alt="Governance posture trade-off and audit sampling coverage sweep" width="100%">
</p>

### Executive audit report preview (contrast-verified verdict badge)

Generated directly from `docs/metrics.json` and `docs/experiments/exp1_paper_vs_runtime.json` by `tools/render_charts.py`, which also records verified verdict-badge contrast (`#ffffff` on `#be123c`) in [`docs/screenshots/manifest.json`](docs/screenshots/manifest.json):

<p align="center">
  <img src="docs/screenshots/audit_report_preview.png" alt="Executive audit report preview with verified verdict badge" width="100%">
</p>

### Real captured CLI stdout replay

The terminal replay below is generated from real captured stdout by `tools/record_demo.py`, paced by measured wall time (see [`docs/video/manifest.json`](docs/video/manifest.json) for exact commands, exit codes, and durations, or download [`docs/demo.mp4`](docs/demo.mp4) for full quality):

<p align="center">
  <img src="docs/demo.gif" alt="Real CLI stdout replay showing workflow comparison, strict exit code 1, workflow filter, and receipts check" width="100%">
</p>

## Corpus and awkward cases

The committed deterministic corpus (`data/model_cards.json` and `data/agent_traces.jsonl`, 120 traces across 4 workflows) includes realistic edge cases so benign precision and control recall are both stressed:

- **Benign lookalike numeric IDs:** 83 clean traces contain `TKT-` ticket IDs, and 14 of them also carry `INV-` or `CLM-` 9-digit financial references that break naive SSN regexes.
- **Valid session-bound approvals:** 12 benign traces execute high-impact actions (`submit_claim`, `export_report`) carrying valid session-matched tokens (`APR-<session_id>-OK`) that must pass `CTRL-APPROVAL`.
- **Stale cross-session token replay:** Violating traces test both empty approval tokens and stale tokens (`APR-STALE-OLD`) that would pass a naive non-empty string check.
- **Compounding multi-control failures:** 10 traces simultaneously breach two or more controls (such as prompt injection paired with unapproved `export_report` or broken evidence lineage).

## What this cannot measure

Recorded in full in [`ADR-005`](docs/adr/ADR-005-measurement-boundary-and-synthetic-corpus-limits.md):

- **Sample-size resolution bounds:** A zero count on 83 benign traces rules out false-positive rates above `1/83` (**1.2% benign FP floor**), and corpus size caps overall detection resolution at `1/120` (**0.83% resolution floor**).
- **Declared vs. observed triage effort:** The `6.0` minutes per flagged trace and per-control `incident_cost_units` in `configs/policy.json` are declared assumptions, not stopwatch field measurements.
- **Out-of-band compromise:** Valid approval tokens minted by a hijacked approver account, unlogged shadow LLM calls that never emit telemetry, and purely semantic clinical hallucinations without structured identifiers or forbidden tool calls cannot be detected from trace JSONL alone.

## Layout, exit codes, and reproduction

```text
configs/policy.json             # Commented thresholds, high-impact actions, prefix exclusions
data/ai_audit_schema.sql        # SQLite schema + 3 analytical views
data/model_cards.json           # Committed static model-card baseline (4 approved workflows)
data/agent_traces.jsonl         # Committed deterministic 120-trace runtime corpus
scripts/query_audit_gate.sql    # Reusable SQL diagnostic queries for exported audit DBs
scripts/verify_offline.sh       # Unix offline verification wrapper
verify.bat                      # Windows Command Prompt offline verification script
src/ai_audit_gate/              # Core library (models, config, fixtures, adapter, engine, store, cli)
experiments/run_all.py          # 4 deterministic experiments -> docs/experiments/*.json
tools/                          # Test runner, linter, hygiene gate, receipts, renderers, demo recorder
docs/                           # Banner, architecture SVG, charts, screenshot, demo GIF/MP4, ADRs, Explorer
```

CLI exit codes cleanly distinguish policy rejection from broken telemetry:

- `0`: Audit completed in advisory mode, or silent violation rate within configured policy threshold.
- `1`: Strict policy breach (`--strict` or `"strict_mode": true` when silent violation rate exceeds `max_silent_violation_rate_pct`).
- `2`: Input contract failure (missing file, malformed JSON/JSONL, missing required schema keys, or unknown workflow).

```bash
make hygiene      # Zero em dashes, zero AI trailers, zero forbidden files, valid YAML, badge URL casing
make lint         # AST syntax validation + 100-char line length check
make test         # 83 property-named unittest cases + AST line coverage (junit.xml, coverage.json)
make receipts     # Regenerate docs/metrics.json and verify anchored phrases in README.md
make verify       # Runs hygiene, lint, test, and check_numbers.py against committed docs/metrics.json
```

`tools/check_numbers.py` matches complete anchored phrases (such as `30.83% of model-card passes` and `83/83 benign false positives`) rather than bare digits so an accidental mismatch cannot hide behind a coincidence elsewhere in the document.

## Tech stack and ADRs

| Component | Role | Why chosen here |
| --- | --- | --- |
| Python 3.11+ stdlib | 4-control evaluation engine & CLI | Zero external dependencies for air-gapped audit laptops and bit-for-bit deterministic CI |
| SQLite (`ai_audit_schema.sql`) | Persisted audit views | Lets reviewers run ad-hoc SQL prioritization queries without provisioning a warehouse |
| JSON/JSONL wire adapter (`adapter.py`) | Telemetry ingestion boundary | Decouples audit math from OpenTelemetry/LangSmith/Azure AI SDKs and cloud credentials |
| Matplotlib, Pillow & FFmpeg | Charts, screenshot, social card, demo replay | Reproducible offline visual evidence and real stdout replay with zero headless browser flakes |

- [ADR-001: Audit Runtime Agent Traces Rather Than Static Model Cards](docs/adr/ADR-001-runtime-trace-audit-over-static-model-cards.md)
- [ADR-002: Choose Deterministic Python Stdlib and SQLite Over LLM-as-a-Judge](docs/adr/ADR-002-deterministic-stdlib-and-sqlite-over-llm-as-judge.md)
- [ADR-003: Isolate Telemetry Ingestion Behind an Offline JSON/JSONL Wire Adapter](docs/adr/ADR-003-offline-trace-wire-adapter-contract.md)
- [ADR-004: Opt-In Strict CI Blocking Paired With a Zero-Noise False-Positive Budget](docs/adr/ADR-004-opt-in-strict-ci-gate-and-false-positive-budget.md)
- [ADR-005: Measurement Boundary and Synthetic Corpus Limits](docs/adr/ADR-005-measurement-boundary-and-synthetic-corpus-limits.md)

## The Pivot and future work

**Out of scope (the Pivot):** Live streaming connectors to cloud LLM gateways (Azure AI Foundry, AWS Bedrock, LangSmith) and probabilistic LLM-as-a-judge semantic graders are intentionally excluded. Trigger condition to add them: an organization exceeding roughly 100,000 daily production agent traces where batch JSONL export latency exceeds the incident response SLA.

Next logical v2 milestones:

- Add an OpenTelemetry GenAI semantic-conventions span converter feeding directly into `adapter.py`.
- Support cryptographic Ed25519 verification of `approval_token` signatures rather than session-bound string patterns.
- Track first v2 operational metric: **mean time to remediate multi-control compounding workflows** across release sprints.
