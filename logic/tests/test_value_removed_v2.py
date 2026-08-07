"""Ripple Effects / Value Removed v2 — data shape, report output, honesty."""

from __future__ import annotations

import json
import sys
import unittest
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[2]
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

from logic.redraft2020 import (  # noqa: E402
    build_timeline_report_from_scenario,
    load_data_pack,
    validate_timeline_report,
)
from logic.redraft2020.displacement import (  # noqa: E402
    DIRECT_OR_DOWNSTREAM,
    DISPLACEMENT_MODEL,
    VALUE_TYPES,
    build_displacement_section,
)
from logic.redraft2020.pipeline import build_draft_diff_from_scenario  # noqa: E402

REQUIRED_NOTE_FIELDS = (
    "player_id",
    "original_team_id",
    "original_team_name",
    "original_pick",
    "eventual_team_id",
    "eventual_team_name",
    "real_world_team_id",
    "real_world_team_name",
    "real_world_role",
    "value_type",
    "lost_value_tier",
    "value_lost_tier",
    "direct_or_downstream",
    "path_removed_summary",
    "value_lost_summary",
    "why_it_mattered",
    "basketball_value_tags",
    "confidence",
    "confidence_note",
    "input_kind",
    "verified",
    "source_notes",
)

BANNED = (
    "would have won",
    "title odds",
    "guaranteed",
    "this proves",
    "simulation says",
    "would definitely",
)


class ValueRemovedDataTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.pack = load_data_pack()
        cls.doc = json.loads(
            (REPO_ROOT / "data/players/2020/displacement.json").read_text(
                encoding="utf-8"
            )
        )

    def test_displacement_rows_cover_outside_top3_board_players(self) -> None:
        outside = {
            pid
            for pid, row in self.pack.curated_players.items()
            if int(row.get("original_pick") or 0) > 3
        }
        missing = sorted(outside - set(self.pack.displacement))
        self.assertEqual(missing, [], f"displacement notes missing {missing}")

    def test_required_fields_and_enums(self) -> None:
        known_teams = set(self.pack.franchise_by_id)
        for pid, row in self.pack.displacement.items():
            for key in REQUIRED_NOTE_FIELDS:
                self.assertIn(key, row, f"{pid} missing {key}")
            self.assertFalse(row.get("verified"), pid)
            self.assertEqual(row.get("input_kind"), "mixed_fact_and_assumption", pid)
            self.assertIn(row.get("value_type"), VALUE_TYPES, pid)
            self.assertIn(row.get("direct_or_downstream"), DIRECT_OR_DOWNSTREAM, pid)
            self.assertEqual(row.get("lost_value_tier"), row.get("value_lost_tier"), pid)
            self.assertIn(row.get("lost_value_tier"), {"high", "medium", "low"}, pid)
            self.assertIn(row.get("confidence"), {"Medium", "Low"}, pid)
            self.assertIn(row["original_team_id"], known_teams, pid)
            self.assertIn(row["eventual_team_id"], known_teams, pid)
            self.assertIn(row["real_world_team_id"], known_teams, pid)
            self.assertTrue(row["basketball_value_tags"], pid)
            blob = " ".join(
                [
                    row.get("path_removed_summary") or "",
                    row.get("value_lost_summary") or "",
                    row.get("why_it_mattered") or "",
                ]
            ).lower()
            for phrase in BANNED:
                self.assertNotIn(phrase, blob, f"{pid} contains {phrase!r}")

    def test_model_version_is_v2(self) -> None:
        self.assertEqual(self.doc.get("model_version"), "displacement_notes_v2")


class ValueRemovedReportTest(unittest.TestCase):
    def test_baseline_has_empty_value_removed_entries(self) -> None:
        envelope = build_timeline_report_from_scenario(
            {
                "scenario_id": "vr-baseline",
                "mode": "top3",
                "year": 2020,
                "selections": [
                    {"pick_number": 1, "player_id": "anthony-edwards"},
                    {"pick_number": 2, "player_id": "james-wiseman"},
                    {"pick_number": 3, "player_id": "lamelo-ball"},
                ],
            }
        )
        self.assertTrue(envelope["ok"], envelope.get("validation"))
        report = envelope["report"]
        self.assertEqual(report["displacement"]["entries"], [])
        self.assertEqual(
            report["league_fallout"]["value_removed_elsewhere"]["entries"], []
        )
        self.assertEqual(report["displacement"]["model"], DISPLACEMENT_MODEL)

    def test_material_outside_pick_emits_rich_value_removed_entry(self) -> None:
        envelope = build_timeline_report_from_scenario(
            {
                "scenario_id": "vr-bane",
                "mode": "top3",
                "year": 2020,
                "selections": [
                    {"pick_number": 1, "player_id": "desmond-bane"},
                    {"pick_number": 2, "player_id": "james-wiseman"},
                    {"pick_number": 3, "player_id": "lamelo-ball"},
                ],
            }
        )
        self.assertTrue(envelope["ok"], envelope.get("validation"))
        ok, errors = validate_timeline_report(envelope["report"])
        self.assertTrue(ok, errors)
        entry = envelope["report"]["displacement"]["entries"][0]
        self.assertEqual(entry["player_id"], "desmond-bane")
        self.assertEqual(entry["real_world_team_id"], "memphis-grizzlies")
        self.assertIn("Memphis", entry["path_removed_summary"])
        self.assertIn("Bane", entry["path_removed_summary"])
        self.assertEqual(entry["value_type"], "playoff-fit shooting")
        self.assertEqual(entry["direct_or_downstream"], "downstream")
        self.assertEqual(entry["trust_label"], "Internal model assumption")
        self.assertTrue(entry["why_it_mattered"])
        block = envelope["report"]["league_fallout"]["value_removed_elsewhere"]
        self.assertEqual(block["entries"][0]["path_removed_summary"], entry["path_removed_summary"])
        self.assertEqual(block["trust_label"], "Internal model assumption")

    def test_top3_only_shuffle_stays_clean(self) -> None:
        diff = build_draft_diff_from_scenario(
            {
                "scenario_id": "vr-shuffle",
                "mode": "top3",
                "year": 2020,
                "selections": [
                    {"pick_number": 1, "player_id": "lamelo-ball"},
                    {"pick_number": 2, "player_id": "anthony-edwards"},
                    {"pick_number": 3, "player_id": "james-wiseman"},
                ],
            }
        )
        disp = build_displacement_section(diff, load_data_pack())
        self.assertEqual(disp["entries"], [])
        self.assertIn("Nobody was pulled out", disp["summary"])


if __name__ == "__main__":
    unittest.main()
