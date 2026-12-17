"""Property tests for CLI exit codes, JSON export, and SQLite analytical views."""
from __future__ import annotations

import io
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

from ai_audit_gate.adapter import load_model_cards, load_trace_bundle
from ai_audit_gate.cli import main
from ai_audit_gate.config import load_policy
from ai_audit_gate.engine import evaluate_corpus
from ai_audit_gate.store import export_audit_db, query_view


class TestCliAndStore(unittest.TestCase):
    def test_cli_compare_exits_zero_in_default_advisory_mode(self) -> None:
        buf = io.StringIO()
        with patch("sys.stdout", buf):
            code = main(["audit", "--compare"])
        self.assertEqual(code, 0)
        self.assertIn("TOTAL", buf.getvalue())
        self.assertIn("30.83%", buf.getvalue())

    def test_cli_strict_mode_exits_one_on_silent_violations(self) -> None:
        buf = io.StringIO()
        with patch("sys.stdout", buf):
            code = main(["audit", "--strict"])
        self.assertEqual(code, 1)

    def test_cli_unknown_workflow_exits_two(self) -> None:
        err = io.StringIO()
        with patch("sys.stderr", err):
            code = main(["audit", "--workflow", "nonexistent_wf"])
        self.assertEqual(code, 2)
        self.assertIn("ERROR:", err.getvalue())

    def test_cli_missing_traces_path_exits_two(self) -> None:
        err = io.StringIO()
        with patch("sys.stderr", err):
            code = main(["audit", "--traces", "/tmp/no_such_traces_999.jsonl"])
        self.assertEqual(code, 2)

    def test_cli_single_workflow_filter_reports_30_traces(self) -> None:
        buf = io.StringIO()
        with patch("sys.stdout", buf):
            code = main(["audit", "--workflow", "clinical_summary", "--compare"])
        self.assertEqual(code, 0)
        self.assertIn("clinical_summary", buf.getvalue())
        self.assertIn("36.67%", buf.getvalue())

    def test_cli_exports_json_report_and_sqlite_db(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            db_path = Path(tmp) / "audit.sqlite3"
            json_path = Path(tmp) / "report.json"
            buf = io.StringIO()
            with patch("sys.stdout", buf):
                code = main(
                    ["audit", "--export-db", str(db_path), "--export-json", str(json_path)]
                )
            self.assertEqual(code, 0)
            self.assertTrue(db_path.exists())
            self.assertTrue(json_path.exists())
            data = json.loads(json_path.read_text(encoding="utf-8"))
            self.assertEqual(data["summary"]["silent_violations"], 37)
            self.assertEqual(len(data["violated_traces"]), 37)

            wf_rows = query_view(db_path, "v_violations_by_workflow")
            self.assertEqual(len(wf_rows), 4)
            ctrl_rows = query_view(db_path, "v_control_failure_rates")
            self.assertEqual(len(ctrl_rows), 4)
            prio_rows = query_view(db_path, "v_remediation_priority")
            self.assertEqual(len(prio_rows), 37)

    def test_store_rejects_missing_schema_and_unsupported_view(self) -> None:
        policy = load_policy()
        cards = load_model_cards()
        traces = load_trace_bundle()
        evals, _ = evaluate_corpus(traces, policy)
        with tempfile.TemporaryDirectory() as tmp:
            db_path = Path(tmp) / "test.sqlite3"
            with self.assertRaises(ValueError):
                export_audit_db(db_path, cards, evals, schema_path=Path("/tmp/no_schema.sql"))
            export_audit_db(db_path, cards, evals)
            with self.assertRaises(ValueError):
                query_view(db_path, "v_injected_table; DROP TABLE model_cards;")
