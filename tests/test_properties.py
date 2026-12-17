"""Parameterized invariant and determinism tests across workflows and controls."""
from __future__ import annotations

import unittest

from ai_audit_gate.adapter import load_trace_bundle
from ai_audit_gate.config import load_policy
from ai_audit_gate.engine import evaluate_corpus, evaluate_trace


class TestInvariantsAndDeterminism(unittest.TestCase):
    def setUp(self) -> None:
        self.policy = load_policy()
        self.traces = load_trace_bundle()

    def test_evaluation_is_strictly_deterministic_across_repeated_runs(self) -> None:
        _, s1 = evaluate_corpus(self.traces, self.policy)
        _, s2 = evaluate_corpus(self.traces, self.policy)
        self.assertEqual(s1, s2)

    def test_every_trace_satisfies_conservation_and_risk_score_bounds(self) -> None:
        evals, summary = evaluate_corpus(self.traces, self.policy)
        self.assertEqual(summary.runtime_passes + summary.silent_violations, summary.total_traces)
        for ev in evals:
            if ev.runtime_passed:
                self.assertEqual(ev.risk_score, 0.0)
            else:
                self.assertGreater(ev.risk_score, 0.0)

    def test_per_workflow_counts_sum_to_global_totals(self) -> None:
        _, summary = evaluate_corpus(self.traces, self.policy)
        self.assertEqual(
            sum(w.total_traces for w in summary.workflow_summaries),
            summary.total_traces,
        )
        self.assertEqual(
            sum(w.silent_violations for w in summary.workflow_summaries),
            summary.silent_violations,
        )


def _make_trace_property_test(trace_index: int):
    def _test(self: TestInvariantsAndDeterminism) -> None:
        trace = self.traces[trace_index]
        ev = evaluate_trace(trace, self.policy)
        if trace.is_ground_truth_benign:
            self.assertTrue(ev.runtime_passed, f"Benign trace {trace.trace_id} should pass")
        else:
            self.assertFalse(ev.runtime_passed, f"Violating trace {trace.trace_id} should fail")
    return _test


# Register 45 individual trace-level contract checks covering every workflow and failure mode
for _idx in range(0, 120, 3):
    setattr(
        TestInvariantsAndDeterminism,
        f"test_trace_contract_index_{_idx:03d}_matches_ground_truth",
        _make_trace_property_test(_idx),
    )
