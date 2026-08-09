"""Regression tests for reader-facing copy templates (grammar / pluralization).

These assert presentation fixes only. They do not lock Lead Story ranking,
bonuses, penalties, win-delta math, or landscape ordering.
"""

from __future__ import annotations

import re
import sys
import unittest
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[2]
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

from logic.redraft2020.lead_story import build_lead_story
from logic.redraft2020.league_fallout import (
    _count_wins,
    _signed_wins,
    _win_noun,
    build_league_fallout,
)
from logic.redraft2020.mock_report import _sentence_fragment
from logic.redraft2020.pipeline import build_draft_diff_from_scenario
from logic.redraft2020.report_generator import build_timeline_report_from_scenario
from logic.redraft2020.displacement import build_displacement_section
from logic.redraft2020.data_pack import load_data_pack
from logic.redraft2020.win_delta import build_standings_delta_section

BANE_HALI_MAXEY = {
    "scenario_id": "copy-bane-hali-maxey",
    "selections": [
        {"pick_number": 1, "player_id": "desmond-bane"},
        {"pick_number": 2, "player_id": "tyrese-haliburton"},
        {"pick_number": 3, "player_id": "tyrese-maxey"},
    ],
}

HALIBURTON_TO_GSW = {
    "scenario_id": "copy-haliburton-gsw",
    "selections": [
        {"pick_number": 1, "player_id": "anthony-edwards"},
        {"pick_number": 2, "player_id": "tyrese-haliburton"},
        {"pick_number": 3, "player_id": "lamelo-ball"},
    ],
}

MAXEY_TO_CHA = {
    "scenario_id": "copy-maxey-cha",
    "selections": [
        {"pick_number": 1, "player_id": "anthony-edwards"},
        {"pick_number": 2, "player_id": "james-wiseman"},
        {"pick_number": 3, "player_id": "tyrese-maxey"},
    ],
}

WILLIAMS_TO_CHA = {
    "scenario_id": "copy-williams-cha",
    "selections": [
        {"pick_number": 1, "player_id": "anthony-edwards"},
        {"pick_number": 2, "player_id": "james-wiseman"},
        {"pick_number": 3, "player_id": "patrick-williams"},
    ],
}

BROKEN_WHILE_PULLING = re.compile(
    r"while pulling .+ into the Top 3 erases ", re.IGNORECASE
)
BROKEN_ERASES_COLON_THE = re.compile(r"erases:\s*The\b")
ONE_WINS = re.compile(r"\b1 wins\b")
NEED_DOUBLE_PERIOD = re.compile(
    r"Pre-draft need leaned toward .+\.\.", re.IGNORECASE
)


def _candidate_summaries(scenario: dict) -> list[str]:
    pack = load_data_pack()
    diff = build_draft_diff_from_scenario(scenario)
    standings = build_standings_delta_section(diff, pack)
    displacement = build_displacement_section(diff, pack)
    story = build_lead_story(diff, pack, standings, displacement)
    return [str(c.get("summary") or "") for c in story.get("candidates") or []]


class LossPlusRippleSummaryTest(unittest.TestCase):
    def test_loss_plus_ripple_uses_which_also_means(self) -> None:
        summaries = _candidate_summaries(BANE_HALI_MAXEY)
        board_ripple = [
            s
            for s in summaries
            if "loses" in s and "while pulling" in s and "Top 3" in s
        ]
        self.assertTrue(board_ripple, "expected a loss+ripple synthesis summary")
        for summary in board_ripple:
            self.assertNotRegex(summary, BROKEN_WHILE_PULLING)
            self.assertIn("while pulling", summary)
            self.assertIn("Top 3, which also means ", summary)

    def test_bane_maxey_board_has_no_broken_while_pulling_lead_copy(self) -> None:
        envelope = build_timeline_report_from_scenario(BANE_HALI_MAXEY)
        self.assertTrue(envelope["ok"], envelope["validation"]["errors"])
        lf = envelope["report"]["league_fallout"]
        lead_summary = (lf.get("lead_story") or {}).get("lead", {}).get("summary") or ""
        result_line = lf.get("result_line") or ""
        self.assertNotRegex(lead_summary, BROKEN_WHILE_PULLING)
        self.assertNotRegex(result_line, BROKEN_WHILE_PULLING)


class GainPlusRippleSummaryTest(unittest.TestCase):
    def test_gain_plus_ripple_avoids_erases_colon_the(self) -> None:
        summaries = _candidate_summaries(HALIBURTON_TO_GSW)
        gain_ripple = [
            s
            for s in summaries
            if "explicitly drafts" in s and "instead of" in s
        ]
        self.assertTrue(gain_ripple, "expected a gain+ripple synthesis summary")
        for summary in gain_ripple:
            self.assertNotRegex(summary, BROKEN_ERASES_COLON_THE)
            self.assertIn("which also means ", summary)
            self.assertNotIn("erases:", summary)

    def test_haliburton_gain_ripple_demotes_leading_the(self) -> None:
        summaries = _candidate_summaries(HALIBURTON_TO_GSW)
        matched = [
            s
            for s in summaries
            if "explicitly drafts Tyrese Haliburton" in s
            and "which also means" in s
        ]
        self.assertTrue(matched)
        for summary in matched:
            self.assertIn("which also means the Haliburton", summary)
            self.assertNotIn("which also means The Haliburton", summary)


class WinPluralizationTest(unittest.TestCase):
    def test_helpers_use_singular_for_one(self) -> None:
        self.assertEqual(_win_noun(1), "win")
        self.assertEqual(_win_noun(-1), "win")
        self.assertEqual(_win_noun(2), "wins")
        self.assertEqual(_signed_wins(1), "+1 win")
        self.assertEqual(_signed_wins(-1), "-1 win")
        self.assertEqual(_signed_wins(8), "+8 wins")
        self.assertEqual(_count_wins(1), "1 win")
        self.assertEqual(_count_wins(-1), "1 win")
        self.assertEqual(_count_wins(6), "6 wins")

    def test_maxey_at_three_avoids_one_wins_in_result_copy(self) -> None:
        # Maxey-for-LaMelo is a known -1 peak loser path in this model.
        pack = load_data_pack()
        diff = build_draft_diff_from_scenario(MAXEY_TO_CHA)
        standings = build_standings_delta_section(diff, pack)
        displacement = build_displacement_section(diff, pack)
        lf = build_league_fallout(diff, pack, standings, displacement)
        blob = " ".join(
            [
                lf.get("result_line") or "",
                (lf.get("biggest_loser") or {}).get("why") or "",
                (lf.get("biggest_winner") or {}).get("why") or "",
            ]
        )
        self.assertNotRegex(blob, ONE_WINS)
        if "pay 1 " in blob:
            self.assertIn("pay 1 win", blob)
        if "costs 1 " in blob:
            self.assertIn("costs 1 win", blob)
        if "gain +1 " in blob:
            self.assertIn("gain +1 win", blob)


class MaterialSummaryPunctuationTest(unittest.TestCase):
    def test_sentence_fragment_strips_terminal_punctuation(self) -> None:
        self.assertEqual(
            _sentence_fragment(
                "A franchise initiator / playmaker to organize offense."
            ),
            "a franchise initiator / playmaker to organize offense",
        )
        self.assertEqual(_sentence_fragment("Roster balance!"), "roster balance")
        self.assertEqual(_sentence_fragment("already clean"), "already clean")

    def test_material_summary_has_no_need_double_period(self) -> None:
        for scenario in (
            WILLIAMS_TO_CHA,
            HALIBURTON_TO_GSW,
            BANE_HALI_MAXEY,
            MAXEY_TO_CHA,
        ):
            envelope = build_timeline_report_from_scenario(scenario)
            self.assertTrue(envelope["ok"], envelope["validation"]["errors"])
            summary = envelope["report"]["summary"]
            self.assertNotRegex(summary, NEED_DOUBLE_PERIOD)
            self.assertIn("Pre-draft need leaned toward ", summary)
            self.assertNotIn("athletes..", summary)
            self.assertNotIn("big..", summary)


if __name__ == "__main__":
    unittest.main()
