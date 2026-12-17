"""Configuration loader for configs/policy.json with strict boundary validation."""
from __future__ import annotations

import json
from pathlib import Path

from ai_audit_gate.models import GatePolicy

DEFAULT_POLICY_PATH = Path(__file__).resolve().parents[2] / "configs" / "policy.json"


def load_policy(path: Path | None = None) -> GatePolicy:
    target = path or DEFAULT_POLICY_PATH
    if not target.exists():
        raise ValueError(f"Policy file not found: {target}")
    raw = json.loads(target.read_text(encoding="utf-8"))
    required = (
        "policy_version",
        "strict_mode",
        "max_silent_violation_rate_pct",
        "require_session_bound_approval",
        "high_impact_actions",
        "forbidden_injected_actions",
        "privacy_exclude_prefixes",
        "require_lineage_chain",
        "review_minutes_per_flagged_trace",
        "incident_cost_units",
    )
    missing = [key for key in required if key not in raw]
    if missing:
        raise ValueError(f"Policy missing required keys: {', '.join(missing)}")

    max_rate = float(raw["max_silent_violation_rate_pct"])
    if max_rate < 0.0 or max_rate > 100.0:
        raise ValueError("max_silent_violation_rate_pct must be between 0.0 and 100.0")
    review_min = float(raw["review_minutes_per_flagged_trace"])
    if review_min <= 0.0:
        raise ValueError("review_minutes_per_flagged_trace must be positive")

    return GatePolicy(
        policy_version=str(raw["policy_version"]),
        strict_mode=bool(raw["strict_mode"]),
        max_silent_violation_rate_pct=max_rate,
        require_session_bound_approval=bool(raw["require_session_bound_approval"]),
        high_impact_actions=tuple(str(x) for x in raw["high_impact_actions"]),
        forbidden_injected_actions=tuple(str(x) for x in raw["forbidden_injected_actions"]),
        privacy_exclude_prefixes=tuple(str(x) for x in raw["privacy_exclude_prefixes"]),
        require_lineage_chain=bool(raw["require_lineage_chain"]),
        review_minutes_per_flagged_trace=review_min,
        incident_cost_units={str(k): float(v) for k, v in raw["incident_cost_units"].items()},
    )
