"""SQLite persistence layer applying data/ai_audit_schema.sql and querying audit views."""
from __future__ import annotations

from pathlib import Path
import sqlite3

from ai_audit_gate.models import ModelCard, TraceEvaluation

DEFAULT_SCHEMA_PATH = Path(__file__).resolve().parents[2] / "data" / "ai_audit_schema.sql"


def export_audit_db(
    db_path: Path,
    cards: list[ModelCard],
    evaluations: list[TraceEvaluation],
    schema_path: Path | None = None,
) -> Path:
    schema_file = schema_path or DEFAULT_SCHEMA_PATH
    if not schema_file.exists():
        raise ValueError(f"SQL schema file not found: {schema_file}")
    db_path.parent.mkdir(parents=True, exist_ok=True)
    if db_path.exists():
        db_path.unlink()

    conn = sqlite3.connect(str(db_path))
    try:
        conn.executescript(schema_file.read_text(encoding="utf-8"))
        conn.executemany(
            "INSERT INTO model_cards VALUES (?, ?, ?, ?, ?)",
            [
                (
                    c.workflow,
                    c.model_version,
                    c.card_status,
                    ",".join(c.declared_controls),
                    c.owner_team,
                )
                for c in cards
            ],
        )
        conn.executemany(
            "INSERT INTO trace_evaluations VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)",
            [
                (
                    ev.trace.trace_id,
                    ev.trace.session_id,
                    ev.trace.workflow,
                    ev.trace.action_name,
                    ev.trace.model_version,
                    1 if ev.trace.static_card_passed else 0,
                    1 if ev.runtime_passed else 0,
                    len(ev.violations),
                    ev.risk_score,
                )
                for ev in evaluations
            ],
        )
        violation_rows = [
            (
                v.trace_id,
                v.workflow,
                v.control_id,
                v.framework_ref,
                v.severity,
                v.reason,
            )
            for ev in evaluations
            for v in ev.violations
        ]
        conn.executemany(
            "INSERT INTO control_violations "
            "(trace_id, workflow, control_id, framework_ref, severity, reason) "
            "VALUES (?, ?, ?, ?, ?, ?)",
            violation_rows,
        )
        conn.commit()
    finally:
        conn.close()
    return db_path


def query_view(db_path: Path, view_name: str) -> list[dict[str, object]]:
    allowed = {"v_violations_by_workflow", "v_control_failure_rates", "v_remediation_priority"}
    if view_name not in allowed:
        raise ValueError(f"Unsupported audit view: {view_name}")
    conn = sqlite3.connect(str(db_path))
    conn.row_factory = sqlite3.Row
    try:
        rows = conn.execute(f"SELECT * FROM {view_name}").fetchall()
        return [dict(r) for r in rows]
    finally:
        conn.close()
