"""Reality vs Rewrite Board v1 — Top 3 comparison cues and honesty."""

from __future__ import annotations

import sys
import unittest
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[2]
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

from logic.redraft2020 import (  # noqa: E402
    build_timeline_report_from_scenario,
    validate_timeline_report,
)
from logic.redraft2020.displacement import build_displacement_section  # noqa: E402
from logic.redraft2020.pipeline import build_draft_diff_from_scenario  # noqa: E402
from logic.redraft2020.reality_vs_rewrite import (  # noqa: E402
    BOARD_MODEL,
    MOVEMENT_DISPLACED,
    MOVEMENT_PULLED,
    MOVEMENT_STAYED,
    MOVEMENT_WITHIN,
    build_reality_vs_rewrite,
)
from logic.redraft2020 import load_data_pack  # noqa: E402

BANNED = (
    "full alternate draft",
    "shadow draft",
    "new lottery",
    "re-simulated draft",
    "projected draft order",
)


class RealityVsRewriteTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.pack = load_data_pack()

    def test_baseline_rows_are_unchanged_and_calm(self) -> None:
        envelope = build_timeline_report_from_scenario(
            {
                "scenario_id": "rvr-baseline",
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
        board = envelope["report"]["reality_vs_rewrite"]
        self.assertEqual(board["model"], BOARD_MODEL)
        self.assertEqual(len(board["rows"]), 3)
        self.assertEqual(board["changed_count"], 0)
        for row in board["rows"]:
            self.assertFalse(row["changed"])
            self.assertEqual(row["status_label"], "Unchanged")
            self.assertEqual(row["movement_cue"], MOVEMENT_STAYED)
            self.assertIsNone(row["real_player_cue"])
            self.assertEqual(row["real_player_id"], row["alt_player_id"])
        self.assertIn("4", board["context_note"])
        self.assertIn("cascade", board["context_note"].lower())
        blob = " ".join(
            [
                board["summary"],
                board["context_note"],
                *[row["movement_cue"] for row in board["rows"]],
            ]
        ).lower()
        for phrase in BANNED:
            self.assertNotIn(phrase, blob)

    def test_pulled_into_top3_and_displaced_cues(self) -> None:
        envelope = build_timeline_report_from_scenario(
            {
                "scenario_id": "rvr-haliburton",
                "mode": "top3",
                "year": 2020,
                "selections": [
                    {"pick_number": 1, "player_id": "anthony-edwards"},
                    {"pick_number": 2, "player_id": "tyrese-haliburton"},
                    {"pick_number": 3, "player_id": "lamelo-ball"},
                ],
            }
        )
        self.assertTrue(envelope["ok"], envelope.get("validation"))
        ok, errors = validate_timeline_report(envelope["report"])
        self.assertTrue(ok, errors)
        board = envelope["report"]["reality_vs_rewrite"]
        rows = {row["pick_number"]: row for row in board["rows"]}
        self.assertFalse(rows[1]["changed"])
        self.assertEqual(rows[1]["movement_cue"], MOVEMENT_STAYED)
        self.assertTrue(rows[2]["changed"])
        self.assertEqual(rows[2]["alt_player_id"], "tyrese-haliburton")
        self.assertEqual(rows[2]["movement_cue"], MOVEMENT_PULLED)
        self.assertEqual(rows[2]["real_player_cue"], MOVEMENT_DISPLACED)
        self.assertTrue(rows[2]["ripple_cue"])
        self.assertIn("path removed", rows[2]["ripple_cue"].lower())
        self.assertTrue(
            "Indiana" in rows[2]["ripple_cue"] or "Pacers" in rows[2]["ripple_cue"]
        )

    def test_moved_within_top3(self) -> None:
        envelope = build_timeline_report_from_scenario(
            {
                "scenario_id": "rvr-shuffle",
                "mode": "top3",
                "year": 2020,
                "selections": [
                    {"pick_number": 1, "player_id": "lamelo-ball"},
                    {"pick_number": 2, "player_id": "anthony-edwards"},
                    {"pick_number": 3, "player_id": "james-wiseman"},
                ],
            }
        )
        self.assertTrue(envelope["ok"], envelope.get("validation"))
        board = envelope["report"]["reality_vs_rewrite"]
        for row in board["rows"]:
            self.assertTrue(row["changed"])
            self.assertEqual(row["movement_cue"], MOVEMENT_WITHIN)
            self.assertEqual(row["real_player_cue"], MOVEMENT_WITHIN)
            self.assertIsNone(row["ripple_cue"])

    def test_builder_uses_diff_not_schema_filtered_changes(self) -> None:
        diff = build_draft_diff_from_scenario(
            {
                "scenario_id": "rvr-diff",
                "mode": "top3",
                "year": 2020,
                "selections": [
                    {"pick_number": 1, "player_id": "anthony-edwards"},
                    {"pick_number": 2, "player_id": "james-wiseman"},
                    {"pick_number": 3, "player_id": "lamelo-ball"},
                ],
            }
        )
        disp = build_displacement_section(diff, self.pack)
        board = build_reality_vs_rewrite(diff, self.pack, disp)
        self.assertEqual(len(board["rows"]), 3)
        self.assertEqual(board["unchanged_count"], 3)


if __name__ == "__main__":
    unittest.main()
