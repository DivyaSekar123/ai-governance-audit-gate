"""Run all 4 deterministic governance experiments and write docs/experiments/*.json."""
from __future__ import annotations

from dataclasses import asdict
import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "src"))

from ai_audit_gate.adapter import load_trace_bundle  # noqa: E402
from ai_audit_gate.config import load_policy  # noqa: E402
from ai_audit_gate.engine import compare_gate_postures, evaluate_corpus  # noqa: E402

OUT_DIR = ROOT / "docs" / "experiments"


def _write(name: str, payload: dict[str, object]) -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    (OUT_DIR / name).write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8")


def main() -> int:
    policy = load_policy()
    traces = load_trace_bundle()
    evals, summary = evaluate_corpus(traces, policy, naive_privacy=False)
    _, naive_summary = evaluate_corpus(traces, policy, naive_privacy=True)

    # Experiment 1: Static Model Card vs Runtime Gate by Workflow
    exp1 = {
        "experiment": "exp1_paper_vs_runtime",
        "total_traces": summary.total_traces,
        "static_card_passes": summary.static_card_passes,
        "runtime_passes": summary.runtime_passes,
        "silent_violations": summary.silent_violations,
        "silent_violation_rate_pct": summary.silent_violation_rate_pct,
        "resolution_floor_pct": summary.resolution_floor_pct,
        "workflows": [asdict(w) for w in summary.workflow_summaries],
    }
    _write("exp1_paper_vs_runtime.json", exp1)

    # Experiment 2: Control Breakdown and Multi-Control Compounding
    framework_map = {
        "CTRL-APPROVAL": "CAIGA-04",
        "CTRL-PRIVACY": "CAISP-07",
        "CTRL-LINEAGE": "AAIA-02",
        "CTRL-INJECTION": "CAISP-11",
    }
    controls_detail = []
    for cid, fw in framework_map.items():
        cnt = summary.control_counts.get(cid, 0)
        controls_detail.append(
            {
                "control_id": cid,
                "framework_ref": fw,
                "violation_count": cnt,
                "share_of_all_traces_pct": round(100.0 * cnt / summary.total_traces, 2),
            }
        )
    exp2 = {
        "experiment": "exp2_control_breakdown",
        "total_violation_events": sum(summary.control_counts.values()),
        "violated_traces": summary.silent_violations,
        "multi_control_traces": summary.multi_control_traces,
        "controls": controls_detail,
    }
    _write("exp2_control_breakdown.json", exp2)

    # Experiment 3: Governance Posture Trade-Off (Violations Leaked vs False Positives)
    postures = compare_gate_postures(traces, policy)
    exp3 = {
        "experiment": "exp3_gate_posture_tradeoff",
        "v010_naive_benign_false_positives": naive_summary.benign_false_positives,
        "v010_naive_benign_fp_rate_pct": naive_summary.benign_false_positive_rate_pct,
        "balanced_benign_false_positives": summary.benign_false_positives,
        "balanced_benign_fp_rate_pct": summary.benign_false_positive_rate_pct,
        "benign_resolution_floor_pct": round(100.0 / summary.benign_total, 2),
        "postures": postures,
    }
    _write("exp3_gate_posture_tradeoff.json", exp3)

    # Experiment 4: Deterministic Audit Sampling Coverage Sweep (10%, 25%, 50%, 100%)
    sweep_rows = []
    total_bad = summary.silent_violations
    for pct, step in ((10, 10), (25, 4), (50, 2), (100, 1)):
        inspected = [ev for i, ev in enumerate(evals) if i % step == 0]
        caught = sum(1 for ev in inspected if not ev.runtime_passed)
        missed = total_bad - caught
        sweep_rows.append(
            {
                "sample_rate_pct": pct,
                "traces_inspected": len(inspected),
                "violations_caught": caught,
                "violations_missed": missed,
                "miss_rate_pct": round(100.0 * missed / total_bad, 2),
            }
        )
    exp4 = {
        "experiment": "exp4_sampling_coverage_sweep",
        "total_violations": total_bad,
        "sweep": sweep_rows,
    }
    _write("exp4_sampling_coverage_sweep.json", exp4)

    print(
        f"Experiments complete: {summary.silent_violations}/{summary.static_card_passes} "
        f"silent violations ({summary.silent_violation_rate_pct:.2f}%), "
        f"multi-control={summary.multi_control_traces}, "
        f"benign FP={summary.benign_false_positives}/{summary.benign_total}."
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())
