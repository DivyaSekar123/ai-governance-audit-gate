"""Property tests for offline JSON/JSONL wire adapter validation."""
from __future__ import annotations

import json
from pathlib import Path
import tempfile
import unittest

from ai_audit_gate.adapter import load_model_cards, load_trace_bundle
from ai_audit_gate.fixtures import write_committed_fixtures


class TestWireAdapter(unittest.TestCase):
    def test_default_model_cards_load_four_approved_workflows(self) -> None:
        cards = load_model_cards()
        self.assertEqual(len(cards), 4)
        self.assertTrue(all(c.card_status == "APPROVED" for c in cards))

    def test_default_trace_bundle_loads_120_deterministic_records(self) -> None:
        traces = load_trace_bundle()
        self.assertEqual(len(traces), 120)
        self.assertEqual(traces[0].trace_id, "TRC-0001")
        self.assertEqual(traces[-1].trace_id, "TRC-0120")

    def test_missing_model_cards_file_raises_value_error(self) -> None:
        with self.assertRaises(ValueError):
            load_model_cards(Path("/tmp/missing_cards_999.json"))

    def test_empty_model_cards_list_raises_value_error(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            p = Path(tmp) / "empty.json"
            p.write_text("[]", encoding="utf-8")
            with self.assertRaises(ValueError):
                load_model_cards(p)

    def test_non_object_model_card_entry_raises_value_error(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            p = Path(tmp) / "bad_item.json"
            p.write_text('["not_an_object"]', encoding="utf-8")
            with self.assertRaises(ValueError):
                load_model_cards(p)

    def test_model_card_missing_key_raises_value_error(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            p = Path(tmp) / "missing_key.json"
            p.write_text('[{"workflow": "claims_triage"}]', encoding="utf-8")
            with self.assertRaises(ValueError):
                load_model_cards(p)

    def test_missing_trace_bundle_raises_value_error(self) -> None:
        with self.assertRaises(ValueError):
            load_trace_bundle(Path("/tmp/missing_traces_999.jsonl"))

    def test_malformed_jsonl_line_raises_value_error(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            p = Path(tmp) / "bad.jsonl"
            p.write_text("{not-json}\n", encoding="utf-8")
            with self.assertRaises(ValueError):
                load_trace_bundle(p)

    def test_non_object_jsonl_line_raises_value_error(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            p = Path(tmp) / "arr.jsonl"
            p.write_text("[1, 2, 3]\n", encoding="utf-8")
            with self.assertRaises(ValueError):
                load_trace_bundle(p)

    def test_trace_missing_required_keys_raises_value_error(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            p = Path(tmp) / "partial.jsonl"
            p.write_text(json.dumps({"trace_id": "TRC-1"}) + "\n", encoding="utf-8")
            with self.assertRaises(ValueError):
                load_trace_bundle(p)

    def test_empty_trace_bundle_raises_value_error(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            p = Path(tmp) / "blank.jsonl"
            p.write_text("\n   \n", encoding="utf-8")
            with self.assertRaises(ValueError):
                load_trace_bundle(p)

    def test_write_committed_fixtures_round_trips_cleanly(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            cards_p, traces_p = write_committed_fixtures(Path(tmp))
            self.assertEqual(len(load_model_cards(cards_p)), 4)
            self.assertEqual(len(load_trace_bundle(traces_p)), 120)
