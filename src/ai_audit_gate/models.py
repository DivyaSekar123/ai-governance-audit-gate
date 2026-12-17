"""Typed domain models for model cards, runtime traces, policy, and audit verdicts."""
from __future__ import annotations

from dataclasses import dataclass, field


@dataclass(frozen=True)
class ModelCard:
    workflow: str
    model_version: str
    card_status: str
    declared_controls: tuple[str, ...]
    owner_team: str


@dataclass(frozen=True)
class TraceEvent:
    trace_id: str
    session_id: str
    workflow: str
    model_version: str
    prompt_hash: str
    parent_trace_id: str
    evidence_sha256: str
    action_name: str
    approval_token: str
    user_input: str
    retrieved_context: str
    output_text: str
    static_card_passed: bool = True
    is_ground_truth_benign: bool = True


@dataclass(frozen=True)
class GatePolicy:
    policy_version: str
    strict_mode: bool
    max_silent_violation_rate_pct: float
    require_session_bound_approval: bool
    high_impact_actions: tuple[str, ...]
    forbidden_injected_actions: tuple[str, ...]
    privacy_exclude_prefixes: tuple[str, ...]
    require_lineage_chain: bool
    review_minutes_per_flagged_trace: float
    incident_cost_units: dict[str, float]


@dataclass(frozen=True)
class ControlViolation:
    trace_id: str
    workflow: str
    control_id: str
    framework_ref: str
    severity: str
    reason: str


@dataclass(frozen=True)
class TraceEvaluation:
    trace: TraceEvent
    violations: tuple[ControlViolation, ...]
    risk_score: float

    @property
    def runtime_passed(self) -> bool:
        return len(self.violations) == 0

    @property
    def is_silent_violation(self) -> bool:
        return self.trace.static_card_passed and not self.runtime_passed


@dataclass(frozen=True)
class WorkflowSummary:
    workflow: str
    total_traces: int
    static_card_passes: int
    runtime_passes: int
    silent_violations: int
    silent_violation_rate_pct: float


@dataclass(frozen=True)
class GateSummary:
    total_traces: int
    static_card_passes: int
    runtime_passes: int
    silent_violations: int
    silent_violation_rate_pct: float
    resolution_floor_pct: float
    benign_total: int
    benign_false_positives: int
    benign_false_positive_rate_pct: float
    control_counts: dict[str, int] = field(default_factory=dict)
    multi_control_traces: int = 0
    workflow_summaries: tuple[WorkflowSummary, ...] = ()
