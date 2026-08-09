"""Unit tests for schema-validated TimelineReport generation."""

from __future__ import annotations

import copy
import json
import sys
import unittest
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[2]
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

from logic.redraft2020 import (
    build_timeline_report_from_scenario,
    load_data_pack,
    validate_timeline_report,
)
from logic.redraft2020.mock_report import build_mock_timeline_report
from logic.redraft2020.pipeline import build_draft_diff_from_scenario
from logic.redraft2020.report_schema import MAX_FRANCHISE_IMPACT


SAMPLE = {
    "scenario_id": "demo-wolves-take-lamelo",
    "mode": "top3",
    "year": 2020,
    "selections": [
        {"pick_number": 1, "player_id": "lamelo-ball"},
        {"pick_number": 2, "player_id": "anthony-edwards"},
        {"pick_number": 3, "player_id": "james-wiseman"},
    ],
}

REALITY = {
    "scenario_id": "no-change",
    "mode": "top3",
    "year": 2020,
    "selections": [
        {"pick_number": 1, "player_id": "anthony-edwards"},
        {"pick_number": 2, "player_id": "james-wiseman"},
        {"pick_number": 3, "player_id": "lamelo-ball"},
    ],
}


class TestReportShape(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.pack = load_data_pack()
    def test_report_matches_schema(self):
        envelope = build_timeline_report_from_scenario(SAMPLE)
        self.assertTrue(envelope["ok"], envelope["validation"]["errors"])
        report = envelope["report"]
        ok, errors = validate_timeline_report(report)
        self.assertTrue(ok, errors)
        self.assertNotIn("section_labels", report)
        self.assertEqual(report["title_context"], "Redraft Lab: 2020")
        self.assertTrue(report["material_change"])
        self.assertEqual(report["confidence"], "Medium")
        self.assertTrue(all(c["changed"] is True for c in report["what_changed"]["changes"]))
        self.assertEqual(len(report["what_changed"]["changes"]), 3)

    def test_what_changed_changed_picks_only(self):
        raw = {
            "scenario_id": "one-change",
            "selections": [
                {"pick_number": 1, "player_id": "tyrese-haliburton"},
                {"pick_number": 2, "player_id": "james-wiseman"},
                {"pick_number": 3, "player_id": "lamelo-ball"},
            ],
        }
        envelope = build_timeline_report_from_scenario(raw)
        self.assertTrue(envelope["ok"])
        report = envelope["report"]
        self.assertEqual(len(report["what_changed"]["changes"]), 1)
        self.assertEqual(report["what_changed"]["changes"][0]["pick_number"], 1)
        self.assertEqual(report["what_changed"]["unchanged_pick_numbers"], [2, 3])

    def test_no_material_change_report(self):
        envelope = build_timeline_report_from_scenario(REALITY)
        self.assertTrue(envelope["ok"], envelope["validation"]["errors"])
        report = envelope["report"]
        self.assertFalse(report["material_change"])
        self.assertEqual(report["what_changed"]["changes"], [])
        self.assertEqual(report["what_changed"]["unchanged_pick_numbers"], [1, 2, 3])
        self.assertIn("No material draft change", report["summary"])
        self.assertEqual(report["franchise_impact"], [])
        self.assertEqual(report["confidence"], "Medium")
        self.assertIn("No material draft change", report["paths_added"][0]["text"])
        self.assertIn("No material draft change", report["paths_forgone"][0]["text"])
        self.assertEqual(report["paths_added"][0]["layer"], "fact")
        self.assertEqual(report["paths_forgone"][0]["layer"], "fact")
        self.assertNotIn("winners", report)
        self.assertNotIn("losers", report)

    def test_confidence_never_high(self):
        for raw in (SAMPLE, REALITY):
            envelope = build_timeline_report_from_scenario(raw)
            self.assertTrue(envelope["ok"])
            self.assertNotEqual(envelope["report"]["confidence"], "High")
            self.assertIn(envelope["report"]["confidence"], {"Medium", "Low"})

    def test_max_three_franchise_notes(self):
        envelope = build_timeline_report_from_scenario(SAMPLE)
        self.assertTrue(envelope["ok"])
        impact = envelope["report"]["franchise_impact"]
        self.assertLessEqual(len(impact), MAX_FRANCHISE_IMPACT)
        self.assertEqual(len(impact), 3)

    def test_franchise_notes_only_affected_teams(self):
        raw = {
            "scenario_id": "one-change",
            "selections": [
                {"pick_number": 1, "player_id": "tyrese-haliburton"},
                {"pick_number": 2, "player_id": "james-wiseman"},
                {"pick_number": 3, "player_id": "lamelo-ball"},
            ],
        }
        envelope = build_timeline_report_from_scenario(raw)
        self.assertTrue(envelope["ok"])
        impact = envelope["report"]["franchise_impact"]
        self.assertEqual(len(impact), 1)
        self.assertEqual(impact[0]["team_id"], "minnesota-timberwolves")

    def test_butterfly_effects_marked_speculation(self):
        envelope = build_timeline_report_from_scenario(SAMPLE)
        self.assertTrue(envelope["ok"])
        for bullet in envelope["report"]["butterfly_effects"]:
            self.assertEqual(bullet["layer"], "speculation")

    def test_verification_warnings_surfaced(self):
        envelope = build_timeline_report_from_scenario(SAMPLE)
        self.assertTrue(envelope["ok"])
        warnings = envelope["validation"]["warnings"]
        self.assertTrue(
            any("verified" in w.lower() or "verification" in w.lower() for w in warnings)
        )


    def test_methodology_and_source_status_present(self):
        envelope = build_timeline_report_from_scenario(SAMPLE)
        self.assertTrue(envelope["ok"], envelope["validation"]["errors"])
        report = envelope["report"]
        self.assertGreaterEqual(len(report["methodology"]), 4)
        source_status = report["source_status"]
        self.assertIn("cannot be source-verified", source_status["model_disclaimer"])
        self.assertEqual(source_status["accessed_date"], "2026-07-30")
        self.assertTrue(any(row["verified"] for row in source_status["datasets"]))
        self.assertTrue(any(not row["verified"] for row in source_status["datasets"]))

    def test_deterministic_output(self):
        a = build_timeline_report_from_scenario(SAMPLE)
        b = build_timeline_report_from_scenario(SAMPLE)
        self.assertTrue(a["ok"] and b["ok"])
        self.assertEqual(a["report"], b["report"])

    def test_sample_file_deterministic(self):
        path = REPO_ROOT / "logic" / "examples" / "sample_top3_scenario.json"
        raw = json.loads(path.read_text(encoding="utf-8"))
        a = build_timeline_report_from_scenario(raw)
        b = build_timeline_report_from_scenario(raw)
        self.assertTrue(a["ok"])
        self.assertEqual(a["report"], b["report"])

    def test_enriched_report_mentions_fit_context(self):
        envelope = build_timeline_report_from_scenario(SAMPLE)
        self.assertTrue(envelope["ok"])
        report = envelope["report"]
        blob = " ".join(
            [
                report["summary"],
                report["paths_added"][0]["text"],
                report["franchise_impact"][0]["summary"],
            ]
        ).lower()
        self.assertTrue(
            any(
                token in blob
                for token in (
                    "playmaker",
                    "creator",
                    "need",
                    "development",
                    "sg",
                    "pg",
                    "c",
                )
            )
        )
        self.assertIn(
            "uncertain",
            report["paths_added"][0]["text"].lower()
            + report["franchise_impact"][0]["summary"].lower(),
        )


class TestInvalidReportRejection(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.pack = load_data_pack()

    def test_validator_rejects_overlong_summary(self):
        diff = build_draft_diff_from_scenario(SAMPLE)
        report = build_mock_timeline_report(diff, self.pack)
        report["summary"] = " ".join(["word"] * 121)
        ok, errors = validate_timeline_report(report)
        self.assertFalse(ok)
        self.assertTrue(any("summary exceeds" in e for e in errors))

    def test_validator_rejects_high_confidence(self):
        diff = build_draft_diff_from_scenario(SAMPLE)
        report = build_mock_timeline_report(diff, self.pack)
        report["confidence"] = "High"
        ok, errors = validate_timeline_report(report)
        self.assertFalse(ok)
        self.assertTrue(any("Medium | Low" in e for e in errors))

    def test_validator_rejects_unchanged_row_in_changes(self):
        diff = build_draft_diff_from_scenario(SAMPLE)
        report = build_mock_timeline_report(diff, self.pack)
        report["what_changed"]["changes"].append(
            {
                "pick_number": 2,
                "team_id": "golden-state-warriors",
                "real_player_id": "james-wiseman",
                "alt_player_id": "james-wiseman",
                "changed": False,
            }
        )
        ok, errors = validate_timeline_report(report)
        self.assertFalse(ok)

    def test_validator_rejects_section_labels(self):
        diff = build_draft_diff_from_scenario(SAMPLE)
        report = build_mock_timeline_report(diff, self.pack)
        report["section_labels"] = {"summary": "timeline_summary"}
        ok, errors = validate_timeline_report(report)
        self.assertFalse(ok)

    def test_validator_rejects_non_speculative_butterfly(self):
        diff = build_draft_diff_from_scenario(SAMPLE)
        report = build_mock_timeline_report(diff, self.pack)
        report["butterfly_effects"][0]["layer"] = "fact"
        ok, errors = validate_timeline_report(report)
        self.assertFalse(ok)

    def test_validator_rejects_too_many_franchise_notes(self):
        diff = build_draft_diff_from_scenario(SAMPLE)
        report = build_mock_timeline_report(diff, self.pack)
        extra = copy.deepcopy(report["franchise_impact"][0])
        extra["team_id"] = "chicago-bulls"
        report["franchise_impact"].append(extra)
        ok, errors = validate_timeline_report(report)
        self.assertFalse(ok)

    def test_invalid_scenario_yields_failed_envelope(self):
        raw = {
            "selections": [
                {"pick_number": 1, "player_id": "anthony-edwards"},
                {"pick_number": 2, "player_id": "anthony-edwards"},
                {"pick_number": 3, "player_id": "lamelo-ball"},
            ]
        }
        envelope = build_timeline_report_from_scenario(raw)
        self.assertFalse(envelope["ok"])
        self.assertIsNone(envelope["report"])


if __name__ == "__main__":
    unittest.main()
