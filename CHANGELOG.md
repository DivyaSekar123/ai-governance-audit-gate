# Changelog

All notable changes to `ai-governance-audit-gate` are documented in this file.

## [1.0.0] - 2026-12-17

### Added
- Full flagship `README.md` with 15 machine-checked anchored receipts (`tools/check_numbers.py`).
- Interactive zero-CDN GitHub Pages explorer (`docs/index.html` + `docs/.nojekyll`).
- Custom 1280x640 OpenGraph social preview (`assets/social-preview.png`).
- Real captured CLI stdout replay (`docs/demo.gif`, `docs/demo.mp4`, `docs/video/manifest.json`).
- High-DPI workflow and posture trade-off charts (`docs/charts/*.png`) plus contrast-verified
  executive report screenshot (`docs/screenshots/audit_report_preview.png`).
- Five Architecture Decision Records (`docs/adr/ADR-001` through `ADR-005`).
- Cross-version GitHub Actions CI matrix across Python 3.11, 3.12, and 3.13.

## [0.2.0] - 2026-12-17

### Added
- 83 property-named unit tests across 5 modules achieving 99.26% AST line coverage.
- Pinned regression test `test_regression_benign_reference_prefixes_do_not_trigger_privacy_alert`.
- Four deterministic governance experiments (`experiments/run_all.py` -> `docs/experiments/*.json`).
- Strict phrase-anchored receipts tooling (`tools/collect_metrics.py`, `tools/check_numbers.py`).

## [0.1.1] - 2026-12-17

### Fixed
- Excluded configured enterprise reference prefixes (`TKT-`, `INV-`, `CLM-`, `REQ-`) before
  running the unprefixed 9-digit privacy check, dropping benign false positives from 83/83
  (100.0%) to 0/83 (0.00%, bounded by the 1.2% benign FP floor).
- Added `compare_gate_postures()` to price violations leaked vs. benign false-positive review load.

## [0.1.0] - 2026-12-17

### Added
- Core 4-control runtime governance engine (`CTRL-APPROVAL`, `CTRL-PRIVACY`, `CTRL-LINEAGE`,
  `CTRL-INJECTION`) mapped to CAIGA-04, CAISP-07, AAIA-02, and CAISP-11.
- Offline JSON/JSONL wire adapter (`adapter.py`), SQLite persistence views (`store.py`),
  deterministic 120-trace corpus (`fixtures.py`), and CLI (`cli.py`) with exit codes 0/1/2.
