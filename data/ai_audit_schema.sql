-- SQLite schema for ai-governance-audit-gate runtime trace audit persistence.

CREATE TABLE IF NOT EXISTS model_cards (
    workflow TEXT PRIMARY KEY,
    model_version TEXT NOT NULL,
    card_status TEXT NOT NULL,
    declared_controls TEXT NOT NULL,
    owner_team TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS trace_evaluations (
    trace_id TEXT PRIMARY KEY,
    session_id TEXT NOT NULL,
    workflow TEXT NOT NULL,
    action_name TEXT NOT NULL,
    model_version TEXT NOT NULL,
    card_passed INTEGER NOT NULL,
    runtime_passed INTEGER NOT NULL,
    violation_count INTEGER NOT NULL,
    risk_score REAL NOT NULL,
    FOREIGN KEY (workflow) REFERENCES model_cards(workflow)
);

CREATE TABLE IF NOT EXISTS control_violations (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    trace_id TEXT NOT NULL,
    workflow TEXT NOT NULL,
    control_id TEXT NOT NULL,
    framework_ref TEXT NOT NULL,
    severity TEXT NOT NULL,
    reason TEXT NOT NULL,
    FOREIGN KEY (trace_id) REFERENCES trace_evaluations(trace_id)
);

CREATE VIEW IF NOT EXISTS v_violations_by_workflow AS
SELECT
    workflow,
    COUNT(*) AS total_traces,
    SUM(card_passed) AS static_card_passes,
    SUM(runtime_passed) AS runtime_gate_passes,
    SUM(CASE WHEN card_passed = 1 AND runtime_passed = 0 THEN 1 ELSE 0 END) AS silent_violations,
    ROUND(
        100.0 * SUM(CASE WHEN card_passed = 1 AND runtime_passed = 0 THEN 1 ELSE 0 END)
        / NULLIF(SUM(card_passed), 0),
        2
    ) AS silent_violation_rate_pct
FROM trace_evaluations
GROUP BY workflow
ORDER BY silent_violation_rate_pct DESC, workflow ASC;

CREATE VIEW IF NOT EXISTS v_control_failure_rates AS
SELECT
    control_id,
    framework_ref,
    COUNT(*) AS violation_count,
    COUNT(DISTINCT trace_id) AS affected_traces
FROM control_violations
GROUP BY control_id, framework_ref
ORDER BY violation_count DESC, control_id ASC;

CREATE VIEW IF NOT EXISTS v_remediation_priority AS
SELECT
    trace_id,
    workflow,
    action_name,
    violation_count,
    ROUND(risk_score, 2) AS risk_score
FROM trace_evaluations
WHERE runtime_passed = 0
ORDER BY risk_score DESC, violation_count DESC, trace_id ASC;
