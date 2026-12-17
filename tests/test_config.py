"""Property tests for configs/policy.json loading and boundary validation."""
from __future__ import annotations

import json
from pathlib import Path
import tempfile
import unittest

from ai_audit_gate.config import load_policy


class TestPolicyConfig(unittest.TestCase):
    def test_default_policy_loads_with_expected_controls(self) -> None:
        policy = load_policy()
        self.assertEqual(policy.policy_version, "1.0.0")
        self.assertFalse(policy.strict_mode)
        self.assertEqual(policy.max_silent_violation_rate_pct, 0.0)
        self.assertTrue(policy.require_session_bound_approval)
        self.assertIn("submit_claim", policy.high_impact_actions)
        self.assertIn("INV-", policy.privacy_exclude_prefixes)

    def test_missing_policy_file_raises_value_error(self) -> None:
        with self.assertRaises(ValueError):
            load_policy(Path("/tmp/does_not_exist_policy_999.json"))

    def test_policy_missing_required_keys_raises_value_error(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            bad = Path(tmp) / "bad.json"
            bad.write_text(json.dumps({"policy_version": "1.0.0"}), encoding="utf-8")
            with self.assertRaises(ValueError):
                load_policy(bad)

    def test_policy_rejects_negative_violation_threshold(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            base = json.loads(
                (Path(__file__).resolve().parents[1] / "configs" / "policy.json").read_text(
                    encoding="utf-8"
                )
            )
            base["max_silent_violation_rate_pct"] = -1.0
            bad = Path(tmp) / "neg.json"
            bad.write_text(json.dumps(base), encoding="utf-8")
            with self.assertRaises(ValueError):
                load_policy(bad)

    def test_policy_rejects_over_100_violation_threshold(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            base = json.loads(
                (Path(__file__).resolve().parents[1] / "configs" / "policy.json").read_text(
                    encoding="utf-8"
                )
            )
            base["max_silent_violation_rate_pct"] = 101.0
            bad = Path(tmp) / "over.json"
            bad.write_text(json.dumps(base), encoding="utf-8")
            with self.assertRaises(ValueError):
                load_policy(bad)

    def test_policy_rejects_non_positive_review_minutes(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            base = json.loads(
                (Path(__file__).resolve().parents[1] / "configs" / "policy.json").read_text(
                    encoding="utf-8"
                )
            )
            base["review_minutes_per_flagged_trace"] = 0.0
            bad = Path(tmp) / "zero_min.json"
            bad.write_text(json.dumps(base), encoding="utf-8")
            with self.assertRaises(ValueError):
                load_policy(bad)
