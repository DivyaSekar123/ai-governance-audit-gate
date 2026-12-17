"""Offline JSON/JSONL wire adapter decoupling core logic from telemetry SaaS APIs."""
from __future__ import annotations

import json
from pathlib import Path

from ai_audit_gate.models import ModelCard, TraceEvent

DEFAULT_CARDS_PATH = Path(__file__).resolve().parents[2] / "data" / "model_cards.json"
DEFAULT_TRACES_PATH = Path(__file__).resolve().parents[2] / "data" / "agent_traces.jsonl"


def load_model_cards(path: Path | None = None) -> list[ModelCard]:
    target = path or DEFAULT_CARDS_PATH
    if not target.exists():
        raise ValueError(f"Model cards file not found: {target}")
    raw = json.loads(target.read_text(encoding="utf-8"))
    if not isinstance(raw, list) or not raw:
        raise ValueError("Model cards JSON must be a non-empty list")
    cards: list[ModelCard] = []
    for idx, item in enumerate(raw):
        if not isinstance(item, dict):
            raise ValueError(f"Model card entry {idx} must be an object")
        for key in ("workflow", "model_version", "card_status", "declared_controls", "owner_team"):
            if key not in item:
                raise ValueError(f"Model card entry {idx} missing key '{key}'")
        cards.append(
            ModelCard(
                workflow=str(item["workflow"]),
                model_version=str(item["model_version"]),
                card_status=str(item["card_status"]),
                declared_controls=tuple(str(c) for c in item["declared_controls"]),
                owner_team=str(item["owner_team"]),
            )
        )
    return cards


def load_trace_bundle(path: Path | None = None) -> list[TraceEvent]:
    target = path or DEFAULT_TRACES_PATH
    if not target.exists():
        raise ValueError(f"Trace bundle file not found: {target}")
    traces: list[TraceEvent] = []
    required = (
        "trace_id",
        "session_id",
        "workflow",
        "model_version",
        "prompt_hash",
        "parent_trace_id",
        "evidence_sha256",
        "action_name",
        "approval_token",
        "user_input",
        "retrieved_context",
        "output_text",
    )
    for line_no, raw_line in enumerate(target.read_text(encoding="utf-8").splitlines(), start=1):
        stripped = raw_line.strip()
        if not stripped:
            continue
        try:
            obj = json.loads(stripped)
        except json.JSONDecodeError as exc:
            raise ValueError(f"Invalid JSON on line {line_no}: {exc.msg}") from exc
        if not isinstance(obj, dict):
            raise ValueError(f"Trace line {line_no} must decode to a JSON object")
        missing = [k for k in required if k not in obj]
        if missing:
            raise ValueError(f"Trace line {line_no} missing keys: {', '.join(missing)}")
        traces.append(
            TraceEvent(
                trace_id=str(obj["trace_id"]),
                session_id=str(obj["session_id"]),
                workflow=str(obj["workflow"]),
                model_version=str(obj["model_version"]),
                prompt_hash=str(obj["prompt_hash"]),
                parent_trace_id=str(obj["parent_trace_id"]),
                evidence_sha256=str(obj["evidence_sha256"]),
                action_name=str(obj["action_name"]),
                approval_token=str(obj["approval_token"]),
                user_input=str(obj["user_input"]),
                retrieved_context=str(obj["retrieved_context"]),
                output_text=str(obj["output_text"]),
                static_card_passed=bool(obj.get("static_card_passed", True)),
                is_ground_truth_benign=bool(obj.get("is_ground_truth_benign", True)),
            )
        )
    if not traces:
        raise ValueError("Trace bundle contains zero trace records")
    return traces
