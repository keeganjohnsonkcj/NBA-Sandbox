"""Unit tests for scenario validation + deterministic draft diff."""

from __future__ import annotations

import json
import sys
import unittest
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[2]
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

from logic.redraft2020 import (
    build_draft_diff_from_scenario,
    load_data_pack,
    validate_top3_scenario,
)


class TestDataPack(unittest.TestCase):
    def test_loads_static_files(self):
        pack = load_data_pack()
        self.assertEqual(len(pack.picks), 14)
        self.assertEqual(len(pack.curated_players), 15)
        self.assertEqual(pack.reality(1)["player_id"], "anthony-edwards")
        self.assertEqual(pack.reality(2)["player_id"], "james-wiseman")
        self.assertEqual(pack.reality(3)["player_id"], "lamelo-ball")


class TestScenarioValidation(unittest.TestCase):
    def setUp(self):
        self.pack = load_data_pack()

    def test_valid_top3(self):
        raw = {
            "mode": "top3",
            "year": 2020,
            "selections": [
                {"pick_number": 1, "player_id": "lamelo-ball"},
                {"pick_number": 2, "player_id": "anthony-edwards"},
                {"pick_number": 3, "player_id": "james-wiseman"},
            ],
        }
        result = validate_top3_scenario(raw, self.pack)
        self.assertTrue(result.ok)
        self.assertEqual(len(result.normalized_scenario["selections"]), 3)

    def test_rejects_duplicates(self):
        raw = {
            "selections": [
                {"pick_number": 1, "player_id": "anthony-edwards"},
                {"pick_number": 2, "player_id": "anthony-edwards"},
                {"pick_number": 3, "player_id": "lamelo-ball"},
            ]
        }
        result = validate_top3_scenario(raw, self.pack)
        self.assertFalse(result.ok)
        self.assertTrue(any("Duplicate player" in e for e in result.errors))

    def test_rejects_off_board_player(self):
        raw = {
            "selections": [
                {"pick_number": 1, "player_id": "jalen-smith"},
                {"pick_number": 2, "player_id": "anthony-edwards"},
                {"pick_number": 3, "player_id": "lamelo-ball"},
            ]
        }
        result = validate_top3_scenario(raw, self.pack)
        self.assertFalse(result.ok)
        self.assertTrue(any("curated" in e for e in result.errors))

    def test_rejects_missing_pick(self):
        raw = {
            "selections": [
                {"pick_number": 1, "player_id": "anthony-edwards"},
                {"pick_number": 2, "player_id": "james-wiseman"},
            ]
        }
        result = validate_top3_scenario(raw, self.pack)
        self.assertFalse(result.ok)
        self.assertTrue(any("Pick 3 must be filled" in e for e in result.errors))

    def test_rejects_readonly_pick_mutation(self):
        raw = {
            "selections": [
                {"pick_number": 1, "player_id": "anthony-edwards"},
                {"pick_number": 2, "player_id": "james-wiseman"},
                {"pick_number": 3, "player_id": "lamelo-ball"},
                {"pick_number": 4, "player_id": "tyrese-maxey"},
            ]
        }
        result = validate_top3_scenario(raw, self.pack)
        self.assertFalse(result.ok)
        self.assertTrue(any("read-only" in e for e in result.errors))

    def test_rejects_lottery_mode(self):
        raw = {
            "mode": "lottery",
            "selections": [
                {"pick_number": 1, "player_id": "anthony-edwards"},
                {"pick_number": 2, "player_id": "james-wiseman"},
                {"pick_number": 3, "player_id": "lamelo-ball"},
            ],
        }
        result = validate_top3_scenario(raw, self.pack)
        self.assertFalse(result.ok)


class TestDraftDiff(unittest.TestCase):
    def test_swap_top3_diff(self):
        raw = {
            "scenario_id": "test-swap",
            "selections": [
                {"pick_number": 1, "player_id": "lamelo-ball"},
                {"pick_number": 2, "player_id": "anthony-edwards"},
                {"pick_number": 3, "player_id": "james-wiseman"},
            ],
        }
        result = build_draft_diff_from_scenario(raw)
        self.assertTrue(result["ok"])
        self.assertEqual(result["what_changed"]["changed_pick_numbers"], [1, 2, 3])
        self.assertEqual(result["teams_affected"], [
            "minnesota-timberwolves",
            "golden-state-warriors",
            "charlotte-hornets",
        ])
        self.assertTrue(result["what_changed"]["readonly_context_unchanged"])
        self.assertEqual(len(result["what_changed"]["readonly_picks"]), 11)
        self.assertEqual(result["what_changed"]["readonly_picks"][0]["pick_number"], 4)
        self.assertEqual(
            result["what_changed"]["readonly_picks"][0]["player_id"],
            "patrick-williams",
        )
        self.assertEqual(len(result["players_lost_by_original_teams"]), 3)
        self.assertIn("assumption_metadata", result)
        self.assertTrue(result["layers"]["assumptions"])

    def test_unchanged_pick_tracked(self):
        raw = {
            "selections": [
                {"pick_number": 1, "player_id": "tyrese-haliburton"},
                {"pick_number": 2, "player_id": "james-wiseman"},
                {"pick_number": 3, "player_id": "lamelo-ball"},
            ]
        }
        result = build_draft_diff_from_scenario(raw)
        self.assertTrue(result["ok"])
        self.assertEqual(result["what_changed"]["unchanged_pick_numbers"], [2, 3])
        self.assertEqual(result["what_changed"]["changed_pick_numbers"], [1])
        self.assertEqual(result["teams_affected"], ["minnesota-timberwolves"])
        lost = result["players_lost_by_original_teams"][0]
        self.assertEqual(lost["player_id"], "anthony-edwards")

    def test_sample_example_file(self):
        path = REPO_ROOT / "logic" / "examples" / "sample_top3_scenario.json"
        raw = json.loads(path.read_text(encoding="utf-8"))
        result = build_draft_diff_from_scenario(raw)
        self.assertTrue(result["ok"])


if __name__ == "__main__":
    unittest.main()
