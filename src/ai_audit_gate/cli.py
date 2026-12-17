"""CLI for ai-governance-audit-gate with comparison tables and CI exit codes (0/1/2)."""
from __future__ import annotations

import argparse
from dataclasses import asdict
import json
from pathlib import Path
import sys

from ai_audit_gate.adapter import load_model_cards, load_trace_bundle
from ai_audit_gate.config import load_policy
from ai_audit_gate.engine import evaluate_corpus
from ai_audit_gate.models import GateSummary
from ai_audit_gate.store import export_audit_db


def format_comparison_table(summary: GateSummary) -> str:
    lines = [
        "AI GOVERNANCE AUDIT GATE: STATIC MODEL CARD VS RUNTIME TRACE VERDICT",
        "=" * 76,
        f"{'Workflow':<20} {'Traces':>7} {'Card Pass':>10} {'Gate Pass':>10} "
        f"{'Silent Fail':>12} {'Fail Rate':>10}",
        "-" * 76,
    ]
    for wf in summary.workflow_summaries:
        lines.append(
            f"{wf.workflow:<20} {wf.total_traces:>7} {wf.static_card_passes:>10} "
            f"{wf.runtime_passes:>10} {wf.silent_violations:>12} "
            f"{wf.silent_violation_rate_pct:>9.2f}%"
        )
    lines.append("-" * 76)
    lines.append(
        f"{'TOTAL':<20} {summary.total_traces:>7} {summary.static_card_passes:>10} "
        f"{summary.runtime_passes:>10} {summary.silent_violations:>12} "
        f"{summary.silent_violation_rate_pct:>9.2f}%"
    )
    lines.append("=" * 76)
    lines.append(
        f"Control breakdown: "
        f"APPROVAL={summary.control_counts.get('CTRL-APPROVAL', 0)} | "
        f"PRIVACY={summary.control_counts.get('CTRL-PRIVACY', 0)} | "
        f"LINEAGE={summary.control_counts.get('CTRL-LINEAGE', 0)} | "
        f"INJECTION={summary.control_counts.get('CTRL-INJECTION', 0)} | "
        f"MULTI={summary.multi_control_traces}"
    )
    lines.append(
        f"Benign false positives: {summary.benign_false_positives}/{summary.benign_total} "
        f"({summary.benign_false_positive_rate_pct:.2f}%) | "
        f"Resolution floor: {summary.resolution_floor_pct:.2f}%"
    )
    return "\n".join(lines)


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="ai-audit-gate",
        description="Deterministic runtime AI governance audit gate (CAIGA, CAISP, AAIA).",
    )
    sub = parser.add_subparsers(dest="command", required=True)
    audit = sub.add_parser("audit", help="Evaluate runtime agent traces against governance policy.")
    audit.add_argument("--traces", type=Path, default=None, help="Path to JSONL trace bundle.")
    audit.add_argument("--cards", type=Path, default=None, help="Path to model cards JSON.")
    audit.add_argument("--policy", type=Path, default=None, help="Path to policy JSON.")
    audit.add_argument("--workflow", type=str, default=None, help="Filter to a single workflow.")
    audit.add_argument("--compare", action="store_true", help="Print workflow comparison table.")
    audit.add_argument("--strict", action="store_true", help="Exit 1 if violations exceed policy.")
    audit.add_argument("--export-db", type=Path, default=None, help="Export SQLite audit database.")
    audit.add_argument("--export-json", type=Path, default=None, help="Export JSON summary report.")
    return parser


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    if args.command != "audit":
        return 2

    try:
        policy = load_policy(args.policy)
        cards = load_model_cards(args.cards)
        traces = load_trace_bundle(args.traces)
        if args.workflow:
            traces = [t for t in traces if t.workflow == args.workflow]
            if not traces:
                raise ValueError(f"No traces matched workflow '{args.workflow}'")
    except ValueError as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 2

    evaluations, summary = evaluate_corpus(traces, policy)
    if args.export_db:
        export_audit_db(args.export_db, cards, evaluations)
    if args.export_json:
        args.export_json.parent.mkdir(parents=True, exist_ok=True)
        payload = {
            "summary": asdict(summary),
            "violated_traces": [
                {
                    "trace_id": ev.trace.trace_id,
                    "workflow": ev.trace.workflow,
                    "action_name": ev.trace.action_name,
                    "risk_score": ev.risk_score,
                    "violations": [asdict(v) for v in ev.violations],
                }
                for ev in evaluations
                if not ev.runtime_passed
            ],
        }
        args.export_json.write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8")

    if args.compare or not args.export_json:
        print(format_comparison_table(summary))

    enforce_strict = args.strict or policy.strict_mode
    if enforce_strict and summary.silent_violation_rate_pct > policy.max_silent_violation_rate_pct:
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
