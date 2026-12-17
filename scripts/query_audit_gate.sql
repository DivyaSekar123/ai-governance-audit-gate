-- Reusable diagnostic SQL queries for inspecting exported SQLite audit databases.

-- 1. Silent violation rate by workflow (static model card vs runtime gate)
SELECT * FROM v_violations_by_workflow;

-- 2. Control failure breakdown mapped to CAIGA / CAISP / AAIA references
SELECT * FROM v_control_failure_rates;

-- 3. Top 10 highest-risk traces requiring immediate remediation
SELECT * FROM v_remediation_priority LIMIT 10;
