"""Whole-board cascade candidate — trigger, dedupe, contrast, and Gold behavior."""

from __future__ import annotations

import sys
import unittest
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[2]
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

from logic.redraft2020.lead_story import (
    _CASCADE_SCORE_MARGIN,
    _causal_cluster_root,
    _event_id_by_player,
    _select_lead,
    build_lead_story,
    generate_candidates,
)
from logic.redraft2020.displacement import build_displacement_section
from logic.redraft2020.data_pack import load_data_pack
from logic.redraft2020.pipeline import build_draft_diff_from_scenario
from logic.redraft2020.report_generator import build_timeline_report_from_scenario
from logic.redraft2020.win_delta import build_standings_delta_section

BANE_HALI_MAXEY = {
    "scenario_id": "cascade-bane-hali-maxey",
    "selections": [
        {"pick_number": 1, "player_id": "desmond-bane"},
        {"pick_number": 2, "player_id": "tyrese-haliburton"},
        {"pick_number": 3, "player_id": "tyrese-maxey"},
    ],
}

HALIBURTON_TO_GSW = {
    "scenario_id": "cascade-hali-gsw",
    "selections": [
        {"pick_number": 1, "player_id": "anthony-edwards"},
        {"pick_number": 2, "player_id": "tyrese-haliburton"},
        {"pick_number": 3, "player_id": "lamelo-ball"},
    ],
}

WILLIAMS_TO_CHA = {
    "scenario_id": "cascade-williams-cha",
    "selections": [
        {"pick_number": 1, "player_id": "anthony-edwards"},
        {"pick_number": 2, "player_id": "james-wiseman"},
        {"pick_number": 3, "player_id": "patrick-williams"},
    ],
}

REALITY = {
    "scenario_id": "cascade-baseline",
    "selections": [
        {"pick_number": 1, "player_id": "anthony-edwards"},
        {"pick_number": 2, "player_id": "james-wiseman"},
        {"pick_number": 3, "player_id": "lamelo-ball"},
    ],
}

BALL_TO_MIN = {
    "scenario_id": "cascade-ball-min",
    "selections": [
        {"pick_number": 1, "player_id": "lamelo-ball"},
        {"pick_number": 2, "player_id": "anthony-edwards"},
        {"pick_number": 3, "player_id": "james-wiseman"},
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


def _cascades(story: dict):
    return [
        c
        for c in story.get("candidates") or []
        if c.get("candidate_class") == "whole_board_cascade"
    ]


class CascadeClusterDedupeTest(unittest.TestCase):
    def test_haliburton_phrasings_share_one_cluster_root(self) -> None:
        pack, diff, standings, displacement, _ = _story(BANE_HALI_MAXEY)
        cards = list(standings.get("impact_cards") or [])
        disp = list(displacement.get("entries") or [])
        cands = generate_candidates(diff, pack, cards, disp)
        event_by_player = _event_id_by_player(pack)
        hali_roots = set()
        for c in cands:
            blob = f"{c.get('candidate_id')} {c.get('headline')}".lower()
            if "haliburton" in blob and "sabonis" in blob or "haliburton" in (
                c.get("cluster_key") or ""
            ):
                root = _causal_cluster_root(c, event_by_player)
                if root:
                    hali_roots.add(root)
        # All Haliburton–Sabonis phrasings collapse to one event root.
        self.assertTrue(any(r.startswith("event:") for r in hali_roots))
        event_roots = {r for r in hali_roots if r.startswith("event:")}
        self.assertEqual(len(event_roots), 1)


class CascadeTriggerTest(unittest.TestCase):
    def test_bane_hali_maxey_emits_cascade(self) -> None:
        _, _, _, _, story = _story(BANE_HALI_MAXEY)
        cascades = _cascades(story)
        self.assertEqual(len(cascades), 1)
        cascade = cascades[0]
        self.assertGreaterEqual(int(cascade.get("cascade_cluster_count") or 0), 3)
        self.assertGreaterEqual(int(cascade.get("cascade_path_count") or 0), 2)
        self.assertGreaterEqual(int(cascade.get("cascade_type_count") or 0), 2)
        self.assertEqual(cascade.get("certainty"), "certain")
        self.assertLessEqual(int(cascade.get("cascade_anchor_count") or 0), 3)

    def test_haliburton_only_does_not_emit_cascade(self) -> None:
        _, _, _, _, story = _story(HALIBURTON_TO_GSW)
        self.assertEqual(_cascades(story), [])

    def test_williams_only_does_not_emit_cascade(self) -> None:
        _, _, _, _, story = _story(WILLIAMS_TO_CHA)
        self.assertEqual(_cascades(story), [])

    def test_baseline_has_no_cascade(self) -> None:
        _, _, _, _, story = _story(REALITY)
        self.assertEqual(_cascades(story), [])
        self.assertEqual(story["lead"].get("headline"), "Reality holds")


class CascadeGoldAndContrastTest(unittest.TestCase):
    def test_bane_hali_maxey_cascade_emitted_but_deeper_spine_can_lead(self) -> None:
        """Results Brain v2: dated Maxey→Philly→LeBron spine outranks cascade restatement.

        Cascade remains generated with the Gold shape and may appear as a rabbit hole.
        Replaces the older assertion that cascade must own the hero whenever breadth ≥ 3.
        """
        _, _, _, _, story = _story(BANE_HALI_MAXEY)
        lead = story["lead"]
        cascades = _cascades(story)
        self.assertEqual(len(cascades), 1)
        cascade = cascades[0]
        headline = (cascade.get("headline") or "").lower()
        summary = (cascade.get("summary") or "").lower()
        # All three picks changed → "Three picks erase…"
        self.assertTrue(headline.startswith("three picks erase"))
        # ≤3 recognizable anchors: Edwards/Minnesota, Haliburton–Sabonis, Maxey/Philly
        self.assertIn("minnesota", headline)
        self.assertTrue("haliburton" in headline and "sabonis" in headline)
        self.assertIn("maxey", headline)
        self.assertIn("philadelphia", headline)
        # Broader surface in the explanation
        for franchise in (
            "minnesota",
            "memphis",
            "indiana",
            "sacramento",
            "philadelphia",
            "charlotte",
        ):
            self.assertIn(franchise, summary)
        # Secondary trade-chip / counterfactual splash homes are not "paths built"
        self.assertNotIn("boston", summary)
        self.assertNotIn("golden state", summary)
        # No invented destinations / laundry-list generic claims
        self.assertNotIn("everything changes", summary)
        self.assertNotIn("completely different", summary)
        self.assertNotIn("picks 4", summary)
        # Deeper organizational spine owns the hero when Maxey is pulled.
        self.assertEqual(
            lead.get("candidate_id"),
            "editorial-chain:maxey-philadelphia-lebron-2026",
        )
        self.assertNotEqual(lead.get("candidate_class"), "whole_board_cascade")

    def test_partial_board_change_uses_this_top_3_opener(self) -> None:
        # Edwards stays #1; only #2/#3 rewrite — opener must not claim three picks.
        scenario = {
            "scenario_id": "cascade-partial-opener",
            "selections": [
                {"pick_number": 1, "player_id": "anthony-edwards"},
                {"pick_number": 2, "player_id": "desmond-bane"},
                {"pick_number": 3, "player_id": "tyrese-maxey"},
            ],
        }
        _, _, _, _, story = _story(scenario)
        cascades = _cascades(story)
        self.assertEqual(len(cascades), 1)
        headline = cascades[0].get("headline") or ""
        self.assertTrue(
            headline.startswith("This Top 3 erases"),
            msg=headline,
        )
        self.assertFalse(headline.startswith("Three picks erase"))
        summary = cascades[0].get("summary") or ""
        # Partial boards name movers + pick slots from the draft diff.
        self.assertIn("Bane at No. 2", summary)
        self.assertIn("Maxey at No. 3", summary)
        self.assertIn("land in the Top 3", summary)
        self.assertNotIn("The rewritten Top 3 lands together", summary)

    def test_bane_path_anchor_uses_memphis_not_boston(self) -> None:
        from logic.redraft2020.lead_story import (
            _cascade_anchor_phrase,
            _causal_cluster_root,
            _event_id_by_player,
            generate_candidates,
        )

        pack, diff, standings, displacement, _ = _story(BANE_HALI_MAXEY)
        cands = generate_candidates(
            diff,
            pack,
            list(standings.get("impact_cards") or []),
            list(displacement.get("entries") or []),
        )
        event_by = _event_id_by_player(pack)
        bane = next(
            c for c in cands if c.get("candidate_id") == "ripple:bane-draft-night-routing-2020"
        )
        root = _causal_cluster_root(bane, event_by)
        atom = dict(bane)
        atom["_cluster_root"] = root
        phrase = _cascade_anchor_phrase(atom, pack).lower()
        self.assertIn("memphis", phrase)
        self.assertNotIn("boston", phrase)

    def test_haliburton_standalone_still_wins(self) -> None:
        _, _, _, _, story = _story(HALIBURTON_TO_GSW)
        lead = story["lead"]
        # Calibration: trade erasure + Indiana identity braid owns over bare ripple.
        self.assertEqual(lead.get("candidate_class"), "organizational_identity_chain")
        blob = (lead.get("headline") or "").lower()
        self.assertIn("sabonis", blob)
        self.assertTrue("indiana" in blob or "haliburton" in blob)

    def test_williams_charlotte_star_loss_still_wins(self) -> None:
        _, _, _, _, story = _story(WILLIAMS_TO_CHA)
        lead = story["lead"]
        self.assertEqual(lead.get("candidate_class"), "franchise_loses_drafted_star")
        blob = f"{lead.get('headline')} {lead.get('summary')}".lower()
        self.assertIn("lamelo", blob)

    def test_deterministic_cascade_output(self) -> None:
        a = _story(BANE_HALI_MAXEY)[-1]
        b = _story(BANE_HALI_MAXEY)[-1]
        self.assertEqual(a["lead"].get("candidate_id"), b["lead"].get("candidate_id"))
        self.assertEqual(a["lead"].get("headline"), b["lead"].get("headline"))
        self.assertEqual(a["lead"].get("summary"), b["lead"].get("summary"))
        self.assertEqual(a["lead"].get("total_score"), b["lead"].get("total_score"))


def _scored_stub(
    *,
    candidate_id: str,
    total_score: float,
    board_role: str = "standalone",
    cascade_cluster_count: int = 0,
) -> dict:
    return {
        "candidate_id": candidate_id,
        "headline": candidate_id,
        "summary": "",
        "causal_path": "",
        "category": "multi_team_ripple",
        "candidate_class": (
            "whole_board_cascade"
            if board_role == "whole_board_cascade"
            else "downstream_trade_erased"
        ),
        "certainty": "certain",
        "scope": "league",
        "lead_eligible": True,
        "total_score": total_score,
        "primary_star_significance": 9,
        "significance": 9,
        "franchise_defining": True,
        "named_event": True,
        "multi_team": True,
        "board_role": board_role,
        "cascade_cluster_count": cascade_cluster_count,
        "dimensions": {
            "historical_divergence": 9.0,
            "fan_relevance": 9.0,
            "causal_reach": 8.0,
        },
        "bonuses": [],
        "penalties": [],
    }


class CascadeGuardrailTest(unittest.TestCase):
    def test_certainty_restricted_to_certain_anchors(self) -> None:
        _, _, _, _, story = _story(BANE_HALI_MAXEY)
        cascade = _cascades(story)[0]
        self.assertEqual(cascade.get("certainty"), "certain")
        # Soft margin exists but cascade must not be a free win far below peers.
        self.assertGreaterEqual(_CASCADE_SCORE_MARGIN, 0)
        self.assertLessEqual(_CASCADE_SCORE_MARGIN, 2.0)

    def test_cascade_more_than_margin_behind_does_not_win(self) -> None:
        """A cascade >1.5 points behind a standalone must not be soft-promoted."""
        standalone = _scored_stub(
            candidate_id="standalone-strong",
            total_score=90.0,
        )
        cascade = _scored_stub(
            candidate_id="board-cascade:test",
            total_score=90.0 - _CASCADE_SCORE_MARGIN - 0.01,
            board_role="whole_board_cascade",
            cascade_cluster_count=4,
        )
        lead = _select_lead([standalone, cascade], set())
        self.assertEqual(lead.get("candidate_id"), "standalone-strong")

        # At exactly the margin boundary, soft preference may still promote.
        cascade_at_margin = dict(cascade)
        cascade_at_margin["total_score"] = 90.0 - _CASCADE_SCORE_MARGIN
        cascade_at_margin["candidate_id"] = "board-cascade:at-margin"
        lead_boundary = _select_lead([standalone, cascade_at_margin], set())
        self.assertEqual(lead_boundary.get("candidate_id"), "board-cascade:at-margin")

    def test_no_existing_class_bonus_codes_retuned(self) -> None:
        """Cascade uses its own bonus code; synthesis amounts stay on their classes."""
        _, _, _, _, story = _story(BANE_HALI_MAXEY)
        for c in story.get("candidates") or []:
            role = c.get("board_role")
            bonuses = {b.get("code"): b.get("amount") for b in (c.get("bonuses") or [])}
            if role == "loss_plus_ripple":
                self.assertIn("cross_franchise_synthesis", bonuses)
                self.assertIn(bonuses["cross_franchise_synthesis"], (3.0, 5.0))
            if role == "gain_plus_ripple":
                self.assertEqual(bonuses.get("cross_franchise_synthesis"), 1.5)
            if role == "whole_board_cascade":
                self.assertIn("whole_board_cascade", bonuses)
                self.assertNotIn("cross_franchise_synthesis", bonuses)

    def test_report_envelope_still_validates(self) -> None:
        envelope = build_timeline_report_from_scenario(BANE_HALI_MAXEY)
        self.assertTrue(envelope["ok"], envelope["validation"]["errors"])
        lead = envelope["report"]["league_fallout"]["lead_story"]["lead"]
        # Results Brain v2: Maxey organizational spine owns the hero; cascade remains
        # in candidates / rabbit holes with the Gold cascade shape.
        self.assertIn("2026", lead.get("headline") or "")
        self.assertIn("Maxey", lead.get("headline") or "")
        self.assertTrue(lead.get("hero_package"))
        cascade = next(
            (
                c
                for c in envelope["report"]["league_fallout"]["lead_story"]["candidates"]
                if str(c.get("candidate_id") or "").startswith("board-cascade:")
            ),
            None,
        )
        self.assertIsNotNone(cascade)
        self.assertTrue(
            (cascade.get("headline") or "").startswith("Three picks erase"),
            msg=cascade.get("headline"),
        )


class BallToMinnesotaCalibrationProbeTest(unittest.TestCase):
    def test_report_cascade_presence_without_forcing_winner(self) -> None:
        _, _, _, _, story = _story(BALL_TO_MIN)
        cascades = _cascades(story)
        # Probe only — editorial review decides whether this should ever cascade.
        self.assertIsInstance(cascades, list)
        lead = story["lead"]
        self.assertTrue(lead.get("headline"))
        # Under current guardrails (need ≥2 erased outside paths), expect no cascade.
        self.assertEqual(
            cascades,
            [],
            msg=(
                "Ball→Minnesota unexpectedly emitted a cascade; re-check path "
                f"guardrails. Lead was: {lead.get('headline')}"
            ),
        )


if __name__ == "__main__":
    unittest.main()
