"""Focused regressions for the first post-review repair batch (E1/E2/E3/T1)."""

from __future__ import annotations

import sys
import unittest
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[2]
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

from logic.redraft2020.data_pack import load_data_pack
from logic.redraft2020.displacement import build_displacement_section
from logic.redraft2020.lead_story import build_lead_story, _clause_from_headline
from logic.redraft2020.league_fallout import build_league_fallout
from logic.redraft2020.pipeline import build_draft_diff_from_scenario
from logic.redraft2020.report_generator import build_timeline_report_from_scenario
from logic.redraft2020.win_delta import build_standings_delta_section

C32 = {
    "scenario_id": "repair-c32",
    "selections": [
        {"pick_number": 1, "player_id": "desmond-bane"},
        {"pick_number": 2, "player_id": "tyrese-haliburton"},
        {"pick_number": 3, "player_id": "tyrese-maxey"},
    ],
}
C15 = {
    "scenario_id": "repair-c15",
    "selections": [
        {"pick_number": 1, "player_id": "tyrese-maxey"},
        {"pick_number": 2, "player_id": "tyrese-haliburton"},
        {"pick_number": 3, "player_id": "desmond-bane"},
    ],
}
SOFT1 = {
    "scenario_id": "repair-soft1",
    "selections": [
        {"pick_number": 1, "player_id": "tyrese-haliburton"},
        {"pick_number": 2, "player_id": "tyrese-maxey"},
        {"pick_number": 3, "player_id": "lamelo-ball"},
    ],
}
SOFT2 = {
    "scenario_id": "repair-soft2",
    "selections": [
        {"pick_number": 1, "player_id": "tyrese-haliburton"},
        {"pick_number": 2, "player_id": "desmond-bane"},
        {"pick_number": 3, "player_id": "lamelo-ball"},
    ],
}
SOFT3 = {
    "scenario_id": "repair-soft3",
    "selections": [
        {"pick_number": 1, "player_id": "desmond-bane"},
        {"pick_number": 2, "player_id": "tyrese-maxey"},
        {"pick_number": 3, "player_id": "lamelo-ball"},
    ],
}
PARTIAL = {
    "scenario_id": "repair-partial",
    "selections": [
        {"pick_number": 1, "player_id": "anthony-edwards"},
        {"pick_number": 2, "player_id": "desmond-bane"},
        {"pick_number": 3, "player_id": "tyrese-maxey"},
    ],
}
HALI_WISEMAN_WILLIAMS = {
    "scenario_id": "repair-emdash",
    "selections": [
        {"pick_number": 1, "player_id": "tyrese-haliburton"},
        {"pick_number": 2, "player_id": "james-wiseman"},
        {"pick_number": 3, "player_id": "patrick-williams"},
    ],
}


def _story(scenario: dict):
    pack = load_data_pack()
    diff = build_draft_diff_from_scenario(scenario)
    standings = build_standings_delta_section(diff, pack)
    displacement = build_displacement_section(diff, pack)
    return pack, diff, standings, displacement, build_lead_story(
        diff, pack, standings, displacement
    )


class E1PartialCascadeSummaryTest(unittest.TestCase):
    def test_partial_board_names_movers_and_pick_slots(self) -> None:
        _, _, _, _, story = _story(PARTIAL)
        cascade = next(
            c
            for c in story["candidates"]
            if c.get("candidate_class") == "whole_board_cascade"
        )
        summary = cascade.get("summary") or ""
        self.assertIn("Bane at No. 2", summary)
        self.assertIn("Maxey at No. 3", summary)
        self.assertTrue(summary.startswith("Bane at No. 2 and Maxey at No. 3 land"))
        self.assertNotIn("The rewritten Top 3 lands together", summary)

    def test_full_three_pick_order_bit_unchanged(self) -> None:
        _, _, _, _, story = _story(C32)
        lead = story["lead"]
        self.assertEqual(lead.get("candidate_class"), "whole_board_cascade")
        summary = lead.get("summary") or ""
        self.assertTrue(
            summary.startswith(
                "Bane goes first, Haliburton second, and Maxey third"
            ),
            msg=summary,
        )


class E2EmDashCapitalizationTest(unittest.TestCase):
    def test_clause_helper_demotes_article_only(self) -> None:
        self.assertEqual(
            _clause_from_headline("The Haliburton-for-Sabonis trade disappears"),
            "the Haliburton-for-Sabonis trade disappears",
        )
        # Proper-noun openings stay intact.
        self.assertEqual(
            _clause_from_headline("Memphis never gets Desmond Bane beside its young core"),
            "Memphis never gets Desmond Bane beside its young core",
        )

    def test_loss_plus_ripple_headline_demotes_the_after_emdash(self) -> None:
        _, _, _, _, story = _story(HALI_WISEMAN_WILLIAMS)
        headlines = [c.get("headline") or "" for c in story["candidates"]]
        matched = [
            h
            for h in headlines
            if "replaces Anthony Edwards with Tyrese Haliburton —" in h
        ]
        self.assertTrue(matched, headlines)
        for h in matched:
            self.assertIn("— the Haliburton-for-Sabonis trade disappears", h)
            self.assertNotIn("— The Haliburton-for-Sabonis", h)


class E3CascadeQuickVerdictFramingTest(unittest.TestCase):
    def _result_line(self, scenario: dict):
        pack = load_data_pack()
        diff = build_draft_diff_from_scenario(scenario)
        standings = build_standings_delta_section(diff, pack)
        displacement = build_displacement_section(diff, pack)
        lf = build_league_fallout(diff, pack, standings, displacement)
        return lf.get("result_line") or "", lf

    def test_cascade_result_line_stays_on_surface(self) -> None:
        for scenario in (C15, C32, SOFT1, SOFT2, SOFT3):
            result_line, lf = self._result_line(scenario)
            lead = (lf.get("lead_story") or {}).get("lead") or {}
            self.assertTrue(
                (lead.get("headline") or "").startswith(
                    ("Three picks erase", "This Top 3 erases")
                ),
                msg=scenario["scenario_id"],
            )
            summary = lead.get("summary") or ""
            # First summary sentence must survive pick-slot abbreviations (No. N).
            self.assertFalse(
                result_line.startswith(("Haliburton at No. Certainty", "Bane at No. Certainty")),
                msg=result_line,
            )
            if "land in the Top 3" in summary:
                self.assertIn("land in the Top 3", result_line)
            elif "goes first" in summary:
                self.assertIn("goes first", result_line)
            self.assertIn("Certainty: certain", result_line)
            self.assertNotIn("gain +", result_line)
            self.assertNotIn("Warriors gain", result_line)
            # Spotlights still carry the drafting-team win result.
            winner = lf.get("biggest_winner") or {}
            self.assertTrue(winner.get("short_name") or winner.get("team_name"))
            self.assertIsNotNone(winner.get("peak_win_delta"))


class E4SoftMarginStillWinsTest(unittest.TestCase):
    def test_soft_promoted_cascades_still_win(self) -> None:
        for scenario in (SOFT1, SOFT2, SOFT3):
            _, _, _, _, story = _story(scenario)
            lead = story["lead"]
            self.assertEqual(lead.get("candidate_class"), "whole_board_cascade")
            cands = story.get("candidates") or []
            cascade = next(
                c for c in cands if c.get("candidate_class") == "whole_board_cascade"
            )
            others = [
                c for c in cands if c.get("candidate_id") != cascade.get("candidate_id")
            ]
            best_other = max(float(c.get("total_score") or 0) for c in others)
            gap = best_other - float(cascade.get("total_score") or 0)
            self.assertGreater(gap, 0)
            self.assertLessEqual(gap, 1.5)


class T1ResetWiringTest(unittest.TestCase):
    def test_app_js_reset_uses_generate_path(self) -> None:
        app_js = (REPO_ROOT / "app" / "static" / "app.js").read_text(encoding="utf-8")
        self.assertIn("async function onReset()", app_js)
        self.assertIn("await onGenerate()", app_js)
        self.assertIn('$("resetBtn").addEventListener("click", onReset)', app_js)
        self.assertIn("reportRequestSeq", app_js)
        # Old clear-only reset path must not remain as the click handler.
        self.assertNotIn(
            '$("resetBtn").addEventListener("click", () => {\n    renderEditor(true);\n    clearReport();\n  })',
            app_js,
        )

    def test_baseline_envelope_still_reality_holds(self) -> None:
        envelope = build_timeline_report_from_scenario(
            {
                "scenario_id": "repair-baseline",
                "selections": [
                    {"pick_number": 1, "player_id": "anthony-edwards"},
                    {"pick_number": 2, "player_id": "james-wiseman"},
                    {"pick_number": 3, "player_id": "lamelo-ball"},
                ],
            }
        )
        self.assertTrue(envelope["ok"])
        lf = envelope["report"]["league_fallout"]
        self.assertEqual(lf.get("headline"), "Reality holds")


if __name__ == "__main__":
    unittest.main()
