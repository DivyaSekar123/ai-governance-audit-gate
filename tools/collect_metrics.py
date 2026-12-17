"""Collect verified measurements from coverage.json and docs/experiments into docs/metrics.json."""
from __future__ import annotations

import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parent.parent


def main() -> int:
    cov = json.loads((ROOT / "coverage.json").read_text(encoding="utf-8"))
    exp1 = json.loads((ROOT / "docs/experiments/exp1_paper_vs_runtime.json").read_text("utf-8"))
    exp2 = json.loads((ROOT / "docs/experiments/exp2_control_breakdown.json").read_text("utf-8"))
    exp3_p = ROOT / "docs/experiments/exp3_gate_posture_tradeoff.json"
    exp3 = json.loads(exp3_p.read_text("utf-8"))
    exp4_p = ROOT / "docs/experiments/exp4_sampling_coverage_sweep.json"
    exp4 = json.loads(exp4_p.read_text("utf-8"))

    ctrl_by_id = {c["control_id"]: c["violation_count"] for c in exp2["controls"]}
    sweep_by_pct = {s["sample_rate_pct"]: s for s in exp4["sweep"]}
    posture_by_name = {p["posture"]: p for p in exp3["postures"]}

    metrics = {
        "repository": "ai-governance-audit-gate",
        "tests_run": cov["tests_run"],
        "line_coverage_pct": cov["line_coverage_pct"],
        "total_traces": exp1["total_traces"],
        "static_card_passes": exp1["static_card_passes"],
        "runtime_passes": exp1["runtime_passes"],
        "silent_violations": exp1["silent_violations"],
        "silent_violation_rate_pct": exp1["silent_violation_rate_pct"],
        "resolution_floor_pct": exp1["resolution_floor_pct"],
        "ctrl_approval_count": ctrl_by_id["CTRL-APPROVAL"],
        "ctrl_privacy_count": ctrl_by_id["CTRL-PRIVACY"],
        "ctrl_lineage_count": ctrl_by_id["CTRL-LINEAGE"],
        "ctrl_injection_count": ctrl_by_id["CTRL-INJECTION"],
        "multi_control_traces": exp2["multi_control_traces"],
        "v010_naive_benign_fp": exp3["v010_naive_benign_false_positives"],
        "v010_naive_benign_fp_rate_pct": exp3["v010_naive_benign_fp_rate_pct"],
        "balanced_benign_fp": exp3["balanced_benign_false_positives"],
        "benign_resolution_floor_pct": exp3["benign_resolution_floor_pct"],
        "spot_25_missed": sweep_by_pct[25]["violations_missed"],
        "spot_25_miss_rate_pct": sweep_by_pct[25]["miss_rate_pct"],
        "spot_10_missed": sweep_by_pct[10]["violations_missed"],
        "balanced_review_hours": posture_by_name["balanced_runtime_gate"]["review_hours"],
        "naive_review_hours": posture_by_name["naive_regex_privacy_gate"]["review_hours"],
        "readme_anchors": [
            f"{exp1['total_traces']} agent traces",
            f"{exp1['silent_violations']} silent violations",
            f"{exp1['silent_violation_rate_pct']}% of model-card passes",
            f"{exp1['runtime_passes']}/{exp1['static_card_passes']} runtime passes",
            f"{ctrl_by_id['CTRL-APPROVAL']} approval bypasses",
            f"{ctrl_by_id['CTRL-PRIVACY']} PHI/PII leaks",
            f"{ctrl_by_id['CTRL-LINEAGE']} broken lineage",
            f"{ctrl_by_id['CTRL-INJECTION']} prompt injections",
            f"{exp2['multi_control_traces']} multi-control",
            f"{exp1['resolution_floor_pct']}% resolution floor",
            f"{exp3['benign_resolution_floor_pct']}% benign FP floor",
            f"{exp3['v010_naive_benign_false_positives']}/83 benign false positives",
            f"{sweep_by_pct[25]['violations_missed']} of {exp1['silent_violations']} violations",
            f"{cov['tests_run']} tests",
            f"{cov['line_coverage_pct']}% line coverage",
        ],
    }
    (ROOT / "docs" / "metrics.json").write_text(json.dumps(metrics, indent=2) + "\n", "utf-8")
    print(f"Collected {len(metrics['readme_anchors'])} anchored metrics into docs/metrics.json.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
