"""Tests for standings library + transparent win-delta / adjusted standings."""

from __future__ import annotations

import sys
import unittest
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[2]
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

from logic.redraft2020 import build_timeline_report_from_scenario, load_data_pack
from logic.redraft2020.win_delta import (
    STANDINGS_SEASONS,
    build_standings_delta_section,
    compute_team_season_deltas,
)
from logic.redraft2020.pipeline import build_draft_diff_from_scenario


SAMPLE = {
    "scenario_id": "standings-demo",
    "selections": [
        {"pick_number": 1, "player_id": "lamelo-ball"},
        {"pick_number": 2, "player_id": "anthony-edwards"},
        {"pick_number": 3, "player_id": "james-wiseman"},
    ],
}

REALITY = {
    "scenario_id": "standings-baseline",
    "selections": [
        {"pick_number": 1, "player_id": "anthony-edwards"},
        {"pick_number": 2, "player_id": "james-wiseman"},
        {"pick_number": 3, "player_id": "lamelo-ball"},
    ],
}


class TestStandingsData(unittest.TestCase):
    def test_standings_data_loads(self):
        pack = load_data_pack()
        self.assertEqual(list(pack.standings_meta.get("horizon_seasons")), list(STANDINGS_SEASONS))
        for season in STANDINGS_SEASONS:
            doc = pack.standings_for(season)
            self.assertEqual(len(doc["conferences"]["east"]), 15)
            self.assertEqual(len(doc["conferences"]["west"]), 15)
            self.assertTrue(pack.conference_for("minnesota-timberwolves") == "west")
            self.assertTrue(pack.conference_for("charlotte-hornets") == "east")


class TestWinDeltaAndAdjusted(unittest.TestCase):
    def test_affected_teams_receive_deltas(self):
        pack = load_data_pack()
        diff = build_draft_diff_from_scenario(SAMPLE)
        deltas = compute_team_season_deltas(diff, pack)
        self.assertEqual(len(deltas), 3)
        team_ids = {d["team_id"] for d in deltas}
        self.assertEqual(
            team_ids,
            {
                "minnesota-timberwolves",
                "golden-state-warriors",
                "charlotte-hornets",
            },
        )
        for d in deltas:
            self.assertEqual(len(d["by_season"]), 5)
            for row in d["by_season"]:
                self.assertIn(row["season_id"], STANDINGS_SEASONS)
                self.assertIsInstance(row["win_delta"], int)

    def test_adjusted_standings_preserve_conferences(self):
        pack = load_data_pack()
        diff = build_draft_diff_from_scenario(SAMPLE)
        section = build_standings_delta_section(diff, pack)
        self.assertTrue(section["material_standings_shift"])
        projected = section["projected_adjusted_standings"]
        for season in STANDINGS_SEASONS:
            east_ids = {r["team_id"] for r in projected[season]["east"]}
            west_ids = {r["team_id"] for r in projected[season]["west"]}
            self.assertEqual(len(east_ids), 15)
            self.assertEqual(len(west_ids), 15)
            self.assertTrue(east_ids.isdisjoint(west_ids))
            self.assertIn("charlotte-hornets", east_ids)
            self.assertIn("minnesota-timberwolves", west_ids)
            self.assertIn("golden-state-warriors", west_ids)
            self.assertEqual(
                sorted(r["seed"] for r in projected[season]["east"]),
                list(range(1, 16)),
            )

    def test_unchanged_scenario_no_standings_shift(self):
        pack = load_data_pack()
        diff = build_draft_diff_from_scenario(REALITY)
        section = build_standings_delta_section(diff, pack)
        self.assertFalse(section["material_standings_shift"])
        self.assertEqual(section["affected_team_win_deltas"], [])
        self.assertEqual(section["impact_cards"], [])
        self.assertIsNone(section["projected_adjusted_standings"])
        self.assertTrue(len(section["how_this_estimate_works"]) >= 1)

    def test_impact_cards_shape(self):
        pack = load_data_pack()
        diff = build_draft_diff_from_scenario(SAMPLE)
        section = build_standings_delta_section(diff, pack)
        cards = section["impact_cards"]
        self.assertEqual(len(cards), 3)
        for card in cards:
            for key in (
                "team_id",
                "team_name",
                "conference",
                "peak_season",
                "peak_win_delta",
                "total_win_delta",
                "season_path",
                "impact_score",
                "primary_factor",
                "headline",
                "story_line",
                "actual_seed",
                "adjusted_seed",
                "final_seed",
                "confidence",
                "uncertainty_note",
            ):
                self.assertIn(key, card)
            self.assertIn(card["peak_season"], STANDINGS_SEASONS)
            self.assertIn(card["confidence"], ("Medium", "Low"))
            self.assertTrue(card["uncertainty_note"])
            self.assertEqual(len(card["season_path"]), 5)
            self.assertIsInstance(card["impact_score"], int)
            self.assertTrue(card["headline"])
        self.assertIn("standings_implications", section)
        self.assertIn("summary", section["standings_implications"])
        self.assertTrue(any("not a full season simulation" in x.lower() for x in section["how_this_estimate_works"]))

    def test_final_horizon_standings_2024_25(self):
        pack = load_data_pack()
        diff = build_draft_diff_from_scenario(SAMPLE)
        section = build_standings_delta_section(diff, pack)
        fh = section["final_horizon_standings"]
        self.assertEqual(fh["season_id"], "2024-25")
        self.assertIn("simplified win deltas", fh["note"].lower())
        self.assertEqual(len(fh["east"]), 15)
        self.assertEqual(len(fh["west"]), 15)
        self.assertTrue(any(r["affected"] for r in fh["east"] + fh["west"]))
        # Matches projected 2024-25 rows
        projected = section["projected_adjusted_standings"]["2024-25"]
        self.assertEqual(
            [r["team_id"] for r in fh["west"]],
            [r["team_id"] for r in projected["west"]],
        )

        baseline = build_standings_delta_section(
            build_draft_diff_from_scenario(REALITY), pack
        )
        bfh = baseline["final_horizon_standings"]
        self.assertEqual(bfh["season_id"], "2024-25")
        self.assertFalse(any(r["affected"] for r in bfh["east"] + bfh["west"]))
        self.assertTrue(all(r["seed"] == r["actual_seed"] for r in bfh["east"]))


    def test_seed_movers_are_marked_affected(self):
        pack = load_data_pack()
        diff = build_draft_diff_from_scenario(SAMPLE)
        section = build_standings_delta_section(diff, pack)
        rows = section["final_horizon_standings"]["east"] + section["final_horizon_standings"]["west"]
        seed_movers = [row for row in rows if row.get("seed_mover")]
        self.assertTrue(seed_movers)
        self.assertTrue(all(row.get("affected") for row in seed_movers))

    def test_report_remains_schema_valid_with_standings(self):
        envelope = build_timeline_report_from_scenario(SAMPLE)
        self.assertTrue(envelope["ok"], envelope["validation"]["errors"])
        report = envelope["report"]
        self.assertIn("standings_delta", report)
        sd = report["standings_delta"]
        self.assertTrue(sd["material_standings_shift"])
        self.assertTrue(sd["impact_cards"])
        self.assertTrue(sd["how_this_estimate_works"])
        self.assertTrue(
            any(
                "playoff-path" in b["text"].lower()
                or "seed" in b["text"].lower()
                or "butterfly" in b["text"].lower()
                for b in report["butterfly_effects"]
            )
        )
        # Compelling angles should show up in butterfly prose
        joined = " ".join(b["text"].lower() for b in report["butterfly_effects"])
        self.assertTrue(
            "home-court" in joined
            or "bracket" in joined
            or "franchise-direction" in joined
            or "fan/media" in joined
            or "uncertainty" in joined
        )

        baseline = build_timeline_report_from_scenario(REALITY)
        self.assertTrue(baseline["ok"], baseline["validation"]["errors"])
        self.assertFalse(baseline["report"]["standings_delta"]["material_standings_shift"])
        self.assertEqual(baseline["report"]["standings_delta"]["impact_cards"], [])


if __name__ == "__main__":
    unittest.main()
