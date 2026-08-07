"""Tests for displacement context and the 2025 League Fallout Dashboard payload."""

from __future__ import annotations

import sys
import unittest
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[2]
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

from logic.redraft2020 import build_timeline_report_from_scenario, load_data_pack
from logic.redraft2020.displacement import build_displacement_section
from logic.redraft2020.league_fallout import build_league_fallout
from logic.redraft2020.pipeline import build_draft_diff_from_scenario
from logic.redraft2020.win_delta import build_standings_delta_section

# Haliburton (real #12) into Golden State: pulls a player off the path that
# eventually mattered, which is the case the displacement model exists for.
HALIBURTON_TO_GSW = {
    "scenario_id": "fallout-haliburton",
    "selections": [
        {"pick_number": 1, "player_id": "anthony-edwards"},
        {"pick_number": 2, "player_id": "tyrese-haliburton"},
        {"pick_number": 3, "player_id": "lamelo-ball"},
    ],
}

SHUFFLE_TOP3 = {
    "scenario_id": "fallout-shuffle",
    "selections": [
        {"pick_number": 1, "player_id": "lamelo-ball"},
        {"pick_number": 2, "player_id": "anthony-edwards"},
        {"pick_number": 3, "player_id": "james-wiseman"},
    ],
}

REALITY = {
    "scenario_id": "fallout-baseline",
    "selections": [
        {"pick_number": 1, "player_id": "anthony-edwards"},
        {"pick_number": 2, "player_id": "james-wiseman"},
        {"pick_number": 3, "player_id": "lamelo-ball"},
    ],
}


def sections(scenario):
    pack = load_data_pack()
    diff = build_draft_diff_from_scenario(scenario)
    standings = build_standings_delta_section(diff, pack)
    displacement = build_displacement_section(diff, pack)
    fallout = build_league_fallout(diff, pack, standings, displacement)
    return pack, diff, standings, displacement, fallout


class DisplacementTest(unittest.TestCase):
    def test_top3_only_shuffle_removes_no_outside_value(self) -> None:
        _, _, _, disp, _ = sections(SHUFFLE_TOP3)
        self.assertEqual(disp["entries"], [])
        self.assertIn("Nobody was pulled out", disp["summary"])
        self.assertFalse(disp["conference_landscape_changes"])

    def test_pulling_a_later_pick_names_the_destination_that_loses_him(self) -> None:
        _, _, _, disp, _ = sections(HALIBURTON_TO_GSW)
        self.assertEqual(len(disp["entries"]), 1)
        entry = disp["entries"][0]
        self.assertEqual(entry["player_id"], "tyrese-haliburton")
        self.assertEqual(entry["to_team_id"], "golden-state-warriors")
        self.assertEqual(entry["original_team_id"], "sacramento-kings")
        self.assertEqual(entry["eventual_team_id"], "indiana-pacers")
        self.assertEqual(entry["real_world_team_id"], "indiana-pacers")
        self.assertEqual(entry["direct_or_downstream"], "downstream")
        self.assertEqual(entry["trust_label"], "Internal model assumption")
        self.assertTrue(entry["modeled"])
        self.assertTrue(entry["real_world_path"])
        self.assertTrue(entry["path_removed_summary"])
        self.assertTrue(entry["why_it_mattered"])
        self.assertTrue(entry["confidence_note"])
        self.assertTrue(entry["basketball_value_tags"])
        self.assertIn(entry["value_lost_tier"], {"low", "medium", "high"})
        self.assertEqual(entry["lost_value_tier"], entry["value_lost_tier"])

    def test_headline_names_the_erased_real_world_path(self) -> None:
        _, _, _, disp, _ = sections(HALIBURTON_TO_GSW)
        entry = disp["entries"][0]
        headline = entry["headline"]
        path = entry["path_removed_summary"]
        self.assertIn("Indiana", path)
        self.assertIn("Haliburton", path)
        self.assertIn("Indiana", headline)
        self.assertNotIn("would have won", headline.lower())
        self.assertNotIn("title odds", headline.lower())

    def test_scope_note_refuses_to_claim_a_full_draft_simulation(self) -> None:
        _, _, _, disp, _ = sections(HALIBURTON_TO_GSW)
        self.assertIn("not re-simulated", disp["scope_note"])
        self.assertEqual(disp["confidence"], "Low")
        self.assertEqual(disp["model"], "displacement_context_v2")


class LeagueFalloutTest(unittest.TestCase):
    def test_baseline_board_reports_no_fallout(self) -> None:
        _, _, _, _, lf = sections(REALITY)
        self.assertEqual(lf["result_kind"], "baseline")
        self.assertEqual(lf["headline"], "Reality holds")
        self.assertIsNone(lf["biggest_winner"])
        self.assertIsNone(lf["biggest_loser"])
        self.assertFalse(lf["conference_fallout"]["east"]["has_movement"])
        self.assertFalse(lf["conference_fallout"]["west"]["has_movement"])

    def test_material_change_produces_a_winner_and_a_loser(self) -> None:
        _, _, _, _, lf = sections(SHUFFLE_TOP3)
        self.assertEqual(lf["result_kind"], "material")
        self.assertTrue(lf["headline"])
        winner = lf["biggest_winner"]
        loser = lf["biggest_loser"]
        self.assertIsNotNone(winner)
        self.assertIsNotNone(loser)
        self.assertGreater(winner["peak_win_delta"], 0)
        self.assertLess(loser["peak_win_delta"], 0)
        self.assertNotEqual(winner["team_id"], loser["team_id"])

    def test_spotlights_explain_themselves(self) -> None:
        _, _, _, _, lf = sections(SHUFFLE_TOP3)
        for key in ("biggest_winner", "biggest_loser", "most_changed_identity"):
            spot = lf[key]
            if spot is None:
                continue
            self.assertTrue(spot["player_line"])
            self.assertTrue(spot["why"])
            self.assertTrue(spot["short_name"])
            self.assertIn(spot["confidence"], {"Low", "Medium"})

    def test_identity_spotlight_does_not_duplicate_a_win_spotlight(self) -> None:
        _, _, _, _, lf = sections(SHUFFLE_TOP3)
        identity = lf["most_changed_identity"]
        if identity is None:
            self.skipTest("no third franchise in this scenario")
        claimed = {
            lf["biggest_winner"]["team_id"],
            lf["biggest_loser"]["team_id"],
        }
        if identity["team_id"] in claimed:
            self.assertEqual(identity["peak_win_delta"], 0)

    def test_conference_fallout_carries_bands_and_real_lines(self) -> None:
        _, _, sd, _, lf = sections(SHUFFLE_TOP3)
        conf = lf["conference_fallout"]
        self.assertTrue(conf["balance_note"])
        for side in ("east", "west"):
            block = conf[side]
            self.assertTrue(block["summary"])
            self.assertIsNotNone(block["playoff_line"])
            self.assertIsNotNone(block["home_court_line"])
            for mover in block["movers"]:
                self.assertTrue(mover["row_note"])
                self.assertIn(mover["direction"], {"up", "down"})

    def test_key_metrics_are_compact_and_labeled(self) -> None:
        _, _, _, _, lf = sections(SHUFFLE_TOP3)
        metrics = lf["key_metrics"]
        self.assertEqual(len(metrics), 6)
        labels = [m["label"] for m in metrics]
        self.assertIn("Franchises changed", labels)
        self.assertIn("Value removed elsewhere", labels)
        for metric in metrics:
            self.assertTrue(metric["value"])
            self.assertLessEqual(len(metric["value"]), 12)

    def test_displacement_surfaces_in_the_dashboard(self) -> None:
        _, _, _, disp, lf = sections(HALIBURTON_TO_GSW)
        block = lf["value_removed_elsewhere"]
        self.assertEqual(len(block["entries"]), len(disp["entries"]))
        self.assertTrue(block["summary"])
        self.assertIn("Haliburton", block["summary"])

    def test_language_stays_directional(self) -> None:
        _, _, _, _, lf = sections(SHUFFLE_TOP3)
        blob = " ".join(
            str(v)
            for v in (
                lf["headline"],
                lf["subhead"],
                lf["result_line"],
                lf["language_note"],
            )
        ).lower()
        for banned in (
            "would have won the title",
            "guaranteed title",
            "we simulated",
            "trade for",
        ):
            self.assertNotIn(banned, blob)
        self.assertIn("directional model, not a prediction", blob)


class StandingsRowNotesTest(unittest.TestCase):
    def test_rows_carry_bands_and_concise_notes(self) -> None:
        _, _, sd, _, _ = sections(SHUFFLE_TOP3)
        horizon = sd["final_horizon_standings"]
        for conf in ("east", "west"):
            rows = horizon[conf]
            self.assertEqual(len(rows), 15)
            for row in rows:
                self.assertIn(row["band"], {"home", "playoff", "playin", "lottery"})
                self.assertIn(row["note_kind"], {"none", "direct", "relative"})
                if row["note_kind"] == "none":
                    self.assertEqual(row["row_note"], "")
                else:
                    self.assertTrue(row["row_note"])

    def test_direct_row_note_reads_like_the_product_spec(self) -> None:
        """e.g. `7→2 +4W` for a directly affected team."""
        _, _, sd, _, _ = sections(SHUFFLE_TOP3)
        rows = sd["final_horizon_standings"]["west"] + sd["final_horizon_standings"]["east"]
        direct = [r for r in rows if r["note_kind"] == "direct" and "→" in r["row_note"]]
        self.assertTrue(direct, "expected at least one direct seed move")
        for row in direct:
            self.assertRegex(row["row_note"], r"^\d+→\d+ [+-]\d+W$")
            self.assertTrue(row["movement_line"].startswith(row["team_name"].split()[-1]))

    def test_relative_movers_are_labeled_as_reshuffle_not_impact(self) -> None:
        _, _, sd, _, _ = sections(SHUFFLE_TOP3)
        rows = sd["final_horizon_standings"]["west"] + sd["final_horizon_standings"]["east"]
        for row in rows:
            if row["note_kind"] == "relative":
                self.assertIn("relative reshuffle", row["row_note"])
                self.assertEqual(row["win_delta"], 0)

    def test_unchanged_teams_keep_their_real_record(self) -> None:
        _, _, sd, _, _ = sections(SHUFFLE_TOP3)
        rows = sd["final_horizon_standings"]["west"] + sd["final_horizon_standings"]["east"]
        for row in rows:
            if not row["directly_affected"]:
                self.assertEqual(row["wins"], row["actual_wins"])


class ReportIntegrationTest(unittest.TestCase):
    def test_full_report_includes_fallout_and_displacement(self) -> None:
        envelope = build_timeline_report_from_scenario(HALIBURTON_TO_GSW)
        self.assertTrue(envelope["ok"], envelope["validation"]["errors"])
        report = envelope["report"]
        self.assertIn("league_fallout", report)
        self.assertIn("displacement", report)
        self.assertIn("knowledge_status", report)
        self.assertEqual(report["league_fallout"]["result_kind"], "material")
        self.assertTrue(report["displacement"]["entries"])

    def test_appendix_records_the_removed_value_as_speculation(self) -> None:
        envelope = build_timeline_report_from_scenario(HALIBURTON_TO_GSW)
        speculation = " ".join(envelope["report"]["appendix"]["speculation"])
        self.assertIn("Value removed elsewhere", speculation)

    def test_baseline_report_still_validates(self) -> None:
        envelope = build_timeline_report_from_scenario(REALITY)
        self.assertTrue(envelope["ok"], envelope["validation"]["errors"])
        self.assertEqual(
            envelope["report"]["league_fallout"]["result_kind"], "baseline"
        )


if __name__ == "__main__":
    unittest.main()
