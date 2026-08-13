"""Pairwise preference calibration for lead collisions."""

from __future__ import annotations

import sys
import unittest
from pathlib import Path
from typing import Dict, List

REPO_ROOT = Path(__file__).resolve().parents[2]
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

from logic.redraft2020.data_pack import load_data_pack
from logic.redraft2020.displacement import build_displacement_section
from logic.redraft2020.editorial_brain import (
    candidate_public_rabbit_hole_eligible,
    public_copy_lint_errors,
)
from logic.redraft2020.lead_story import build_lead_story
from logic.redraft2020.pairwise_calibration import (
    apply_pairwise_preferences,
    load_pairwise_preferences,
    validate_pairwise_preferences,
)
from logic.redraft2020.pipeline import build_draft_diff_from_scenario
from logic.redraft2020.scenario_cache import board_player_ids
from logic.redraft2020.win_delta import build_standings_delta_section


MAXEY_ID = "editorial-chain:maxey-philadelphia-lebron-2026"
EDWARDS_ID = "editorial-chain:edwards-minnesota-franchise-identity"


def _story(player_ids: List[str]) -> Dict:
    pack = load_data_pack()
    scenario = {
        "scenario_id": "pairwise-test",
        "selections": [
            {"pick_number": i, "player_id": pid}
            for i, pid in enumerate(player_ids, start=1)
        ],
    }
    draft_diff = build_draft_diff_from_scenario(scenario)
    return build_lead_story(
        draft_diff,
        pack,
        build_standings_delta_section(draft_diff, pack),
        build_displacement_section(draft_diff, pack),
    )


class PairwiseCalibrationTests(unittest.TestCase):
    def test_pairwise_preferences_file_validates(self) -> None:
        doc = load_pairwise_preferences()
        self.assertEqual(validate_pairwise_preferences(doc), [])
        active = [
            p
            for p in (doc.get("preferences") or [])
            if str(p.get("status") or "") == "active"
        ]
        self.assertTrue(
            any(
                p.get("winner_candidate_id") == MAXEY_ID
                and p.get("loser_candidate_id") == EDWARDS_ID
                for p in active
            )
        )

    def test_pairwise_orders_without_changing_scores(self) -> None:
        pool = [
            {
                "candidate_id": EDWARDS_ID,
                "total_score": 200.0,
                "may_lead": True,
                "lead_eligible": True,
                "trigger_reassigned_in_top3": True,
            },
            {
                "candidate_id": MAXEY_ID,
                "total_score": 100.0,
                "may_lead": True,
                "lead_eligible": True,
            },
            {"candidate_id": "other", "total_score": 50.0, "lead_eligible": True},
        ]
        lead = dict(pool[0])
        out, notes = apply_pairwise_preferences(lead, pool, load_pairwise_preferences())
        self.assertEqual(out["candidate_id"], MAXEY_ID)
        self.assertEqual(out["total_score"], 100.0)
        self.assertEqual(pool[0]["total_score"], 200.0)
        self.assertTrue(any("pairwise" in n.lower() for n in notes))
        self.assertTrue(out.get("pairwise_calibration", {}).get("scores_remain_visible"))

    def test_pairwise_does_not_defeat_unrelated_higher_candidate(self) -> None:
        pool = [
            {
                "candidate_id": "unrelated-winner",
                "total_score": 300.0,
                "lead_eligible": True,
            },
            {
                "candidate_id": EDWARDS_ID,
                "total_score": 200.0,
                "lead_eligible": True,
                "trigger_reassigned_in_top3": True,
            },
            {"candidate_id": MAXEY_ID, "total_score": 100.0, "lead_eligible": True},
        ]
        lead = dict(pool[0])
        out, notes = apply_pairwise_preferences(lead, pool, load_pairwise_preferences())
        self.assertEqual(out["candidate_id"], "unrelated-winner")
        self.assertEqual(notes, [])

    def test_maxey_edwards_bane_collision_maxey_owns_cover(self) -> None:
        story = _story(["tyrese-maxey", "anthony-edwards", "desmond-bane"])
        lead = story["lead"]
        self.assertEqual(lead["candidate_id"], MAXEY_ID)
        self.assertTrue(lead.get("pairwise_calibration"))
        self.assertTrue(
            any("pairwise" in n.lower() for n in lead.get("selection_notes") or [])
        )
        pkg = lead.get("hero_package") or {}
        self.assertIn(
            "LeBron James never joins Philadelphia", pkg.get("declaration") or ""
        )
        bow = pkg.get("closing_bow") or pkg.get("bow") or ""
        self.assertIn("Process", bow)
        holes = pkg.get("rabbit_holes") or []
        self.assertTrue(holes)
        self.assertIn("Edwards", holes[0].get("title", ""))
        self.assertIn("Golden State", holes[0].get("summary") or "")
        self.assertIn("speculative", (holes[0].get("summary") or "").lower())
        self.assertFalse(
            any("diversity" in n.lower() for n in lead.get("selection_notes") or [])
        )
        edwards = next(c for c in story["candidates"] if c["candidate_id"] == EDWARDS_ID)
        maxey = next(c for c in story["candidates"] if c["candidate_id"] == MAXEY_ID)
        self.assertGreater(float(edwards["total_score"]), float(maxey["total_score"]))
        self.assertEqual(float(lead["total_score"]), float(maxey["total_score"]))

    def test_scenario_6_edwards_still_beats_haliburton(self) -> None:
        story = _story(["tyrese-haliburton", "anthony-edwards", "desmond-bane"])
        self.assertEqual(story["lead"]["candidate_id"], EDWARDS_ID)
        self.assertFalse(story["lead"].get("pairwise_calibration"))

    def test_gold_a_unchanged_maxey(self) -> None:
        story = _story(["tyrese-haliburton", "tyrese-maxey", "desmond-bane"])
        lead = story["lead"]
        self.assertEqual(lead["candidate_id"], MAXEY_ID)
        pkg = lead.get("hero_package") or {}
        self.assertIn(
            "LeBron James never joins Philadelphia", pkg.get("declaration") or ""
        )

    def test_exhaustive_maxey_edwards_collision_boards(self) -> None:
        """Exactly 52 Maxey+Edwards-reassigned collisions; Maxey wins all."""
        pack = load_data_pack()
        players = board_player_ids(pack)
        self.assertEqual(len(players), 15)

        collisions = []
        for a in players:
            for b in players:
                if b == a:
                    continue
                for c in players:
                    if c in (a, b):
                        continue
                    top3 = [a, b, c]
                    if "tyrese-maxey" not in top3 or "anthony-edwards" not in top3:
                        continue
                    if top3[0] == "anthony-edwards":
                        continue
                    story = _story(top3)
                    lead = story["lead"]
                    collisions.append((top3, lead))
                    self.assertEqual(lead["candidate_id"], MAXEY_ID, top3)
                    self.assertTrue(lead.get("pairwise_calibration"), top3)
                    holes = (lead.get("hero_package") or {}).get("rabbit_holes") or []
                    self.assertTrue(
                        any("Edwards" in (h.get("title") or "") for h in holes), top3
                    )
                    self.assertFalse(
                        any(
                            "diversity" in n.lower()
                            for n in lead.get("selection_notes") or []
                        )
                    )

        self.assertEqual(len(collisions), 52)

        story = _story(["tyrese-haliburton", "anthony-edwards", "lamelo-ball"])
        self.assertEqual(story["lead"]["candidate_id"], EDWARDS_ID)

    def test_unsourced_historical_ripple_blocked_from_public_rabbit_hole(self) -> None:
        pack = load_data_pack()
        fake = {
            "candidate_id": "ripple:fake-unsourced",
            "source": "historical_ripple",
            "headline": "A historical path vanishes without receipts",
            "summary": "Something important never happens in the alternate board.",
            "certainty": "fact",
            "claim_tier": "fact",
            "verified_path_fact": True,
            "source_ids": [],
            "research_gated": False,
            "public_eligible": True,
        }
        self.assertFalse(candidate_public_rabbit_hole_eligible(fake, pack))

    def test_avdija_trade_erasure_public_and_development_non_fact(self) -> None:
        pack = load_data_pack()
        story = _story(["james-wiseman", "desmond-bane", "deni-avdija"])
        lead = story["lead"]
        self.assertEqual(
            lead["candidate_id"], "editorial-chain:gsw-bane-two-era-bridge"
        )
        holes = (lead.get("hero_package") or {}).get("rabbit_holes") or []
        trade = next(
            (
                h
                for h in holes
                if "Avdija" in (h.get("title") or "")
                and "trade" in (h.get("title") or "").lower()
            ),
            None,
        )
        self.assertIsNotNone(trade)
        assert trade is not None
        self.assertEqual(trade.get("claim_tier"), "fact")
        self.assertTrue(trade.get("source_ids"))
        self.assertEqual(public_copy_lint_errors(trade["title"], trade["summary"]), [])

        avdija = next(
            c
            for c in story["candidates"]
            if c.get("candidate_id")
            == "editorial-chain:avdija-washington-portland-afterlife"
        )
        self.assertTrue(avdija.get("research_gated"))
        self.assertFalse(avdija.get("may_lead"))
        self.assertFalse(candidate_public_rabbit_hole_eligible(avdija, pack))

        ripples = pack.historical_ripples or []
        if isinstance(ripples, dict):
            events = ripples.get("events") or []
        else:
            events = list(ripples)
        av = next(
            e
            for e in events
            if e.get("event_id") == "avdija-wizards-to-portland-trade"
        )
        self.assertEqual(av.get("claim_tier"), "fact")
        self.assertIn(
            "ti-avdija-blazers-acquire-official", av.get("source_ids") or []
        )
        inferences = av.get("downstream_inferences") or av.get("inferences") or []
        self.assertTrue(inferences)
        self.assertIn(
            inferences[0].get("claim_tier"),
            {"strong_inference", "sourced_characterization"},
        )
        self.assertNotEqual(inferences[0].get("claim_tier"), "fact")

    def test_research_only_branches_stay_hidden(self) -> None:
        story = _story(["james-wiseman", "desmond-bane", "deni-avdija"])
        pkg = story["lead"].get("hero_package") or {}
        public_blob = " ".join(
            [
                pkg.get("declaration") or "",
                pkg.get("impact_summary") or "",
                pkg.get("bow") or "",
                " ".join(
                    f"{h.get('title')} {h.get('summary')}"
                    for h in (pkg.get("rabbit_holes") or [])
                ),
            ]
        ).lower()
        self.assertNotIn("gobert", public_blob)
        self.assertNotIn("fiscal", public_blob)
        self.assertNotIn("research", public_blob)
        self.assertFalse(
            any(
                h.get("status") == "research_only"
                for h in (pkg.get("rabbit_holes") or [])
            )
        )
        self.assertNotIn("orlando", public_blob)


if __name__ == "__main__":
    unittest.main()
