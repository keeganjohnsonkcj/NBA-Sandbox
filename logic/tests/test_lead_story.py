"""Lead Story Selector — candidate generation, ranking invariants, regressions."""

from __future__ import annotations

import sys
import unittest
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[2]
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

from logic.redraft2020 import build_timeline_report_from_scenario, load_data_pack
from logic.redraft2020.displacement import build_displacement_section
from logic.redraft2020.lead_story import build_lead_story, generate_candidates
from logic.redraft2020.league_fallout import build_league_fallout
from logic.redraft2020.pipeline import build_draft_diff_from_scenario
from logic.redraft2020.win_delta import build_standings_delta_section

# Player whose later trade transformed two franchises.
HALIBURTON_TO_GSW = {
    "scenario_id": "lead-haliburton-gsw",
    "selections": [
        {"pick_number": 1, "player_id": "anthony-edwards"},
        {"pick_number": 2, "player_id": "tyrese-haliburton"},
        {"pick_number": 3, "player_id": "lamelo-ball"},
    ],
}

# Draft miss affecting a contender-adjacent floor (Maxey / Sixers).
MAXEY_TO_MIN = {
    "scenario_id": "lead-maxey-min",
    "selections": [
        {"pick_number": 1, "player_id": "tyrese-maxey"},
        {"pick_number": 2, "player_id": "james-wiseman"},
        {"pick_number": 3, "player_id": "lamelo-ball"},
    ],
}

# Famous traded-pick / draft-night routing chain (Bane → Memphis).
BANE_TO_CHA = {
    "scenario_id": "lead-bane-cha",
    "selections": [
        {"pick_number": 1, "player_id": "anthony-edwards"},
        {"pick_number": 2, "player_id": "james-wiseman"},
        {"pick_number": 3, "player_id": "desmond-bane"},
    ],
}

# Star whose original-team win bump is less interesting than the downstream ripple.
# Haliburton at #2 again — Warriors local runway must not lead.
HALIBURTON_DOWNSTREAM_OVER_LOCAL = HALIBURTON_TO_GSW

# Top 3 reshuffle only: no outside pull, so local drafting-team story may lead.
LOCAL_PROPER_LEAD = {
    "scenario_id": "lead-local-shuffle",
    "selections": [
        {"pick_number": 1, "player_id": "lamelo-ball"},
        {"pick_number": 2, "player_id": "anthony-edwards"},
        {"pick_number": 3, "player_id": "james-wiseman"},
    ],
}

# Limited downstream history: Hayes was a dead-end path.
HAYES_LIMITED = {
    "scenario_id": "lead-hayes-limited",
    "selections": [
        {"pick_number": 1, "player_id": "anthony-edwards"},
        {"pick_number": 2, "player_id": "killian-hayes"},
        {"pick_number": 3, "player_id": "lamelo-ball"},
    ],
}

# Editorial calibration case: Charlotte takes Williams instead of LaMelo.
WILLIAMS_TO_CHA = {
    "scenario_id": "lead-williams-cha",
    "selections": [
        {"pick_number": 1, "player_id": "anthony-edwards"},
        {"pick_number": 2, "player_id": "james-wiseman"},
        {"pick_number": 3, "player_id": "patrick-williams"},
    ],
}

# Favorable-contract value is not an avoided-contract story.
AVDIJA_TO_GSW = {
    "scenario_id": "lead-avdija-gsw",
    "selections": [
        {"pick_number": 1, "player_id": "anthony-edwards"},
        {"pick_number": 2, "player_id": "deni-avdija"},
        {"pick_number": 3, "player_id": "lamelo-ball"},
    ],
}

REALITY = {
    "scenario_id": "lead-baseline",
    "selections": [
        {"pick_number": 1, "player_id": "anthony-edwards"},
        {"pick_number": 2, "player_id": "james-wiseman"},
        {"pick_number": 3, "player_id": "lamelo-ball"},
    ],
}


def _sections(scenario):
    pack = load_data_pack()
    diff = build_draft_diff_from_scenario(scenario)
    standings = build_standings_delta_section(diff, pack)
    displacement = build_displacement_section(diff, pack)
    lead_story = build_lead_story(diff, pack, standings, displacement)
    fallout = build_league_fallout(diff, pack, standings, displacement)
    return pack, diff, standings, displacement, lead_story, fallout


def _local_runway_phrases(text: str) -> bool:
    blob = text.lower()
    return any(
        p in blob
        for p in (
            "late-steph",
            "cleanest",
            "cleaner",
            "five-year runway",
            "contention window",
            "title window",
        )
    )


class HistoricalRipplesDataTest(unittest.TestCase):
    def test_pack_loads_ripple_events(self) -> None:
        pack = load_data_pack()
        self.assertGreaterEqual(len(pack.historical_ripples), 4)
        hali = pack.historical_ripples_by_player.get("tyrese-haliburton") or []
        self.assertTrue(hali)
        self.assertEqual(hali[0]["event_id"], "haliburton-sabonis-trade-2022")


class CandidateGenerationTest(unittest.TestCase):
    def test_haliburton_generates_trade_and_local_candidates(self) -> None:
        pack, diff, standings, disp, story, _ = _sections(HALIBURTON_TO_GSW)
        cands = story["candidates"]
        self.assertGreaterEqual(len(cands), 3)
        ids = {c["candidate_id"] for c in cands}
        self.assertTrue(any(i.startswith("ripple:haliburton-sabonis") for i in ids))
        self.assertTrue(any(i.startswith("local:golden-state") for i in ids))
        for c in cands:
            self.assertTrue(
                (c.get("causal_path") or "").strip(),
                msg=f"missing causal path on {c['candidate_id']}",
            )

    def test_speculative_drought_claim_is_not_lead_eligible(self) -> None:
        _, _, _, _, story, _ = _sections(HALIBURTON_TO_GSW)
        speculative = [
            c
            for c in story["candidates"]
            if c.get("certainty") == "speculative" or "drought" in (c.get("headline") or "").lower()
        ]
        self.assertTrue(speculative, "expected a speculative drought-style candidate")
        for c in speculative:
            self.assertFalse(c.get("lead_eligible", True))

    def test_favorable_contract_path_is_not_avoided_contract(self) -> None:
        _, _, _, _, story, _ = _sections(AVDIJA_TO_GSW)
        displacement = next(
            c
            for c in story["candidates"]
            if c.get("candidate_id") == "displacement:deni-avdija"
        )
        self.assertEqual(displacement.get("category"), "downstream_trade")
        self.assertEqual(
            displacement.get("candidate_class"), "downstream_trade_erased"
        )


class RankingInvariantTest(unittest.TestCase):
    def test_haliburton_lead_is_erased_trade_not_warriors_runway(self) -> None:
        _, _, _, _, story, fallout = _sections(HALIBURTON_TO_GSW)
        lead = story["lead"]
        headline = fallout["headline"]
        self.assertEqual(headline, lead["headline"])
        self.assertNotRegex(headline.lower(), r"late-steph|cleanest|runway")
        blob = f"{lead['headline']} {lead.get('summary') or ''}".lower()
        self.assertTrue(
            "sabonis" in blob or "trade" in blob or "indiana" in blob,
            msg=f"lead should center the erased trade hinge, got: {lead['headline']}",
        )
        self.assertIn(lead.get("certainty"), {"certain", "strong_inference"})
        self.assertTrue(lead.get("causal_path"))
        self.assertTrue(
            lead.get("multi_team")
            or lead.get("named_event")
            or lead.get("franchise_defining")
        )
        # Local Warriors copy remains supporting — never the lead over the trade.
        local = [
            c
            for c in story["candidates"]
            if c.get("scope") == "drafting_team"
            and "golden-state" in (c.get("candidate_id") or "")
        ]
        self.assertTrue(local)
        self.assertLess(local[0]["total_score"], lead["total_score"])
        self.assertFalse(_local_runway_phrases(lead["headline"]))

    def test_strong_multi_team_ripple_outranks_generic_local(self) -> None:
        _, _, _, _, story, _ = _sections(HALIBURTON_DOWNSTREAM_OVER_LOCAL)
        lead = story["lead"]
        self.assertEqual(lead.get("scope"), "league")
        self.assertFalse(_local_runway_phrases(lead["headline"]))

    def test_maxey_lead_tracks_philadelphia_path(self) -> None:
        _, _, _, _, story, fallout = _sections(MAXEY_TO_MIN)
        lead = story["lead"]
        blob = f"{lead['headline']} {fallout['headline']} {lead.get('summary') or ''}".lower()
        self.assertIn("philadelphia", blob)
        self.assertTrue(
            "maxey" in blob or "homegrown" in blob,
            msg=f"expected Maxey/homegrown Philadelphia path, got: {lead['headline']}",
        )
        self.assertEqual(lead.get("scope"), "league")
        self.assertIn(lead.get("certainty"), {"certain", "strong_inference"})
        # Root named event should outrank soft inference rewrites in the same cluster.
        self.assertTrue(
            lead.get("named_event")
            or lead.get("source") in {"historical_ripple", "displacement"},
        )

    def test_bane_lead_tracks_memphis_routing(self) -> None:
        _, _, _, _, story, fallout = _sections(BANE_TO_CHA)
        lead = story["lead"]
        blob = f"{lead['headline']} {fallout['headline']} {lead.get('summary') or ''}".lower()
        self.assertTrue("memphis" in blob or "bane" in blob)
        self.assertEqual(lead.get("scope"), "league")
        self.assertFalse(_local_runway_phrases(fallout["headline"]))

    def test_local_shuffle_surfaces_explicit_top3_star_move(self) -> None:
        _, _, _, disp, story, fallout = _sections(LOCAL_PROPER_LEAD)
        self.assertEqual(disp["entries"], [])
        lead = story["lead"]
        blob = f"{lead['headline']} {fallout['headline']}".lower()
        # Explicit Top 3 reassignment: Edwards to Golden State must be representable
        # and is the major lead concept (not stock runway copy).
        self.assertIn("edwards", blob)
        self.assertTrue("golden state" in blob or "warriors" in blob)
        self.assertFalse(_local_runway_phrases(lead["headline"]))
        self.assertTrue(
            any(
                c.get("candidate_class") == "explicit_top3_reassignment"
                or c.get("candidate_class") == "franchise_gains_different_star"
                for c in story["candidates"]
            )
        )
        gap_note = " ".join(
            g.get("note") or "" for g in story.get("representation_gaps") or []
        )
        self.assertNotIn("anthony-edwards", gap_note)

    def test_limited_downstream_history_still_produces_lead(self) -> None:
        _, _, _, _, story, fallout = _sections(HAYES_LIMITED)
        self.assertTrue(story["lead"]["headline"])
        self.assertTrue(fallout["headline"])
        lead = story["lead"]
        # Low-tier Hayes path must not outrank localized roster / structural framing.
        self.assertFalse(lead.get("invariant_applied"))
        self.assertNotIn("sabonis", (lead.get("headline") or "").lower())
        self.assertNotRegex(
            (lead.get("headline") or "").lower(),
            r"detroit avoids the hayes",
        )
        self.assertLessEqual(int(lead.get("significance") or 0), 5)


class PatrickWilliamsCalibrationTest(unittest.TestCase):
    def test_williams_generates_competing_consequence_classes(self) -> None:
        _, _, _, _, story, fallout = _sections(WILLIAMS_TO_CHA)
        cands = story["candidates"]
        self.assertGreaterEqual(len(cands), 3)
        headlines = " ".join((c.get("headline") or "") for c in cands).lower()
        # Charlotte loses its real centerpiece (board assignment / impact card).
        self.assertTrue(
            any(
                "lamelo" in (c.get("headline") or "").lower()
                or c.get("candidate_class") == "franchise_loses_drafted_star"
                or c.get("category") == "franchise_turning_point"
                for c in cands
                if c.get("scope") == "drafting_team"
                or c.get("source") == "board_assignment"
            ),
            msg="expected a Charlotte franchise-star-loss candidate",
        )
        lead = story["lead"]
        self.assertIn("lamelo", (lead.get("headline") or "").lower())
        self.assertNotIn("extension", (lead.get("headline") or "").lower())
        # Chicago / Williams extension + flexibility competitors.
        self.assertTrue(
            "extension" in headlines or any(
                c.get("category") == "avoided_contract" for c in cands
            ),
            msg="expected Williams extension-avoided candidate",
        )
        self.assertTrue(
            "flexibility" in headlines
            or any(c.get("category") == "cap_flexibility" for c in cands),
            msg="expected Chicago cap-flexibility inference candidate",
        )
        # Speculative free-agent success must not lead.
        self.assertNotEqual(lead.get("certainty"), "speculative")
        self.assertNotIn("free agent", (lead.get("headline") or "").lower())
        self.assertTrue(fallout["headline"])
        # Stay-with-drafter gap: LaMelo is absent from the alternate Top 3.
        gap_classes = {g.get("class") for g in story.get("representation_gaps") or []}
        self.assertIn("displaced_player_lands_elsewhere", gap_classes)
        gap_note = " ".join(
            g.get("note") or "" for g in story.get("representation_gaps") or []
        )
        self.assertIn("lamelo-ball", gap_note)


class NoveltyAndSupportTest(unittest.TestCase):
    def test_stock_runway_language_is_penalized_but_specific_acquisitions_are_not(
        self,
    ) -> None:
        from logic.redraft2020.lead_story import score_candidate

        stock = {
            "candidate_id": "synthetic-runway",
            "headline": "Warriors gain the cleanest late-Steph runway",
            "summary": "extended contention window",
            "causal_path": "Generic late-window framing.",
            "category": "contender_window",
            "scope": "drafting_team",
            "certainty": "strong_inference",
            "confidence": "Low",
            "significance": 4,
            "fan_relevance_rating": 5,
            "teams": ["golden-state-warriors"],
            "players": ["anthony-edwards"],
            "multi_team": False,
            "franchise_defining": False,
            "named_event": False,
            "named_entities": ["Warriors", "Anthony Edwards"],
            "source": "impact_card",
        }
        specific = {
            "candidate_id": "synthetic-edwards-gsw",
            "headline": "Anthony Edwards lands with Golden State",
            "summary": "Explicit Top 3 assignment sends Edwards to Golden State.",
            "causal_path": "Pick 2: Golden State drafts Anthony Edwards instead of James Wiseman.",
            "category": "franchise_turning_point",
            "candidate_class": "franchise_gains_different_star",
            "scope": "drafting_team",
            "certainty": "certain",
            "confidence": "Medium",
            "significance": 10,
            "fan_relevance_rating": 10,
            "teams": ["golden-state-warriors"],
            "players": ["anthony-edwards", "james-wiseman"],
            "multi_team": False,
            "franchise_defining": True,
            "named_event": False,
            "named_entities": ["Anthony Edwards", "Golden State Warriors"],
            "source": "board_assignment",
            "primary_star_significance": 10,
        }
        drafting = {"golden-state-warriors"}
        scored_stock = score_candidate(stock, drafting, [stock, specific])
        scored_specific = score_candidate(specific, drafting, [stock, specific])
        stock_codes = {p["code"] for p in scored_stock.get("penalties") or []}
        specific_codes = {p["code"] for p in scored_specific.get("penalties") or []}
        self.assertTrue(
            {
                "generic_local_window",
                "repeated_dynasty_window_framing",
            }
            & stock_codes,
            msg=f"expected stock runway penalties, got {stock_codes}",
        )
        self.assertNotIn("repeated_dynasty_window_framing", specific_codes)
        self.assertNotIn("generic_local_window", specific_codes)
        self.assertGreater(scored_specific["total_score"], scored_stock["total_score"])

    def test_duplicate_cluster_rewrites_are_penalized(self) -> None:
        _, _, _, _, story, _ = _sections(HALIBURTON_TO_GSW)
        cluster = "event:haliburton-sabonis-trade-2022"
        clustered = [c for c in story["candidates"] if c.get("cluster_key") == cluster]
        self.assertGreaterEqual(len(clustered), 2)
        # Best member has no duplicate penalty; others do.
        penalized = [
            c
            for c in clustered
            if any(
                p.get("code") == "duplicate_cluster_rewrite"
                for p in (c.get("penalties") or [])
            )
        ]
        self.assertTrue(penalized)

    def test_unsupported_speculative_claims_do_not_lead(self) -> None:
        _, _, _, _, story, _ = _sections(HALIBURTON_TO_GSW)
        lead = story["lead"]
        self.assertNotEqual(lead.get("certainty"), "speculative")
        self.assertNotIn("drought", (lead.get("headline") or "").lower())
        self.assertNotIn("championship", (lead.get("headline") or "").lower())


class InterfaceRegressionTest(unittest.TestCase):
    def test_report_still_validates_and_keeps_spotlights(self) -> None:
        envelope = build_timeline_report_from_scenario(HALIBURTON_TO_GSW)
        self.assertTrue(envelope["ok"], envelope["validation"]["errors"])
        report = envelope["report"]
        lf = report["league_fallout"]
        self.assertIn("lead_story", lf)
        # Only pick 2 changes here, so there is a winner spotlight but not always a loser.
        self.assertIsNotNone(lf["biggest_winner"])
        self.assertEqual(lf["result_kind"], "material")
        self.assertTrue(lf["lead_story"]["lead"]["causal_path"])

        shuffle = build_timeline_report_from_scenario(LOCAL_PROPER_LEAD)
        self.assertTrue(shuffle["ok"], shuffle["validation"]["errors"])
        slf = shuffle["report"]["league_fallout"]
        self.assertIsNotNone(slf["biggest_winner"])
        self.assertIsNotNone(slf["biggest_loser"])

    def test_baseline_board_unchanged(self) -> None:
        envelope = build_timeline_report_from_scenario(REALITY)
        self.assertTrue(envelope["ok"], envelope["validation"]["errors"])
        lf = envelope["report"]["league_fallout"]
        self.assertEqual(lf["result_kind"], "baseline")
        self.assertEqual(lf["headline"], "Reality holds")

    def test_generate_candidates_covers_expected_categories(self) -> None:
        pack, diff, standings, disp, _, _ = _sections(HALIBURTON_TO_GSW)
        cands = generate_candidates(
            diff, pack, standings.get("impact_cards") or [], disp.get("entries") or []
        )
        categories = {c["category"] for c in cands}
        self.assertIn("downstream_trade", categories)
        self.assertTrue(categories & {"contender_window", "immediate_fit", "franchise_turning_point"})


class BoardAssignmentRegressionTest(unittest.TestCase):
    """Label-driven regressions for explicit Top 3 synthesis and ranking."""

    EDWARDS_TO_GSW = {
        "scenario_id": "lead-edwards-gsw",
        "selections": [
            {"pick_number": 1, "player_id": "james-wiseman"},
            {"pick_number": 2, "player_id": "anthony-edwards"},
            {"pick_number": 3, "player_id": "lamelo-ball"},
        ],
    }

    MULTI_ERA_BOARD = {
        "scenario_id": "lead-multi-era",
        "selections": [
            {"pick_number": 1, "player_id": "deni-avdija"},
            {"pick_number": 2, "player_id": "aaron-nesmith"},
            {"pick_number": 3, "player_id": "isaac-okoro"},
        ],
    }

    TOPPIN_OVER_EDWARDS = {
        "scenario_id": "lead-toppin-min",
        "selections": [
            {"pick_number": 1, "player_id": "obi-toppin"},
            {"pick_number": 2, "player_id": "james-wiseman"},
            {"pick_number": 3, "player_id": "lamelo-ball"},
        ],
    }

    def test_explicit_top3_star_move_generates_gain_and_swap(self) -> None:
        _, _, _, _, story, _ = _sections(self.EDWARDS_TO_GSW)
        classes = {c.get("candidate_class") for c in story["candidates"]}
        self.assertIn("franchise_gains_different_star", classes)
        self.assertIn("explicit_top3_reassignment", classes)
        self.assertIn("franchise_loses_drafted_star", classes)
        lead = story["lead"]
        blob = (lead.get("headline") or "").lower()
        self.assertIn("edwards", blob)
        self.assertTrue("golden state" in blob or "warriors" in blob)
        # Wiseman displacement remains represented among candidates even when
        # the Edwards franchise-face identity owns the cover.
        cand_blob = " ".join(
            f"{c.get('headline')} {c.get('summary')}" for c in story["candidates"]
        ).lower()
        self.assertIn("wiseman", cand_blob)

    def test_gaps_exclude_players_still_in_alternate_top3(self) -> None:
        _, _, _, _, story, _ = _sections(self.EDWARDS_TO_GSW)
        gap_note = " ".join(
            g.get("note") or "" for g in story.get("representation_gaps") or []
        )
        self.assertNotIn("anthony-edwards", gap_note)
        self.assertNotIn("james-wiseman", gap_note)

    def test_minor_named_event_loses_to_franchise_star_displacement(self) -> None:
        _, _, _, _, story, _ = _sections(self.TOPPIN_OVER_EDWARDS)
        lead = story["lead"]
        blob = (lead.get("headline") or "").lower()
        self.assertIn("edwards", blob)
        self.assertIn("toppin", blob)
        self.assertNotIn("bench", blob)

    def test_significant_named_hinge_still_wins(self) -> None:
        _, _, _, _, story, _ = _sections(HALIBURTON_TO_GSW)
        lead = story["lead"]
        blob = (lead.get("headline") or "").lower()
        self.assertTrue("sabonis" in blob or "haliburton" in blob and "trade" in blob)

    def test_multi_era_board_outranks_medium_downstream_hinge(self) -> None:
        _, _, _, _, story, _ = _sections(self.MULTI_ERA_BOARD)
        lead = story["lead"]
        blob = (lead.get("headline") or "").lower()
        self.assertIn("edwards", blob)
        self.assertIn("lamelo", blob)
        self.assertNotIn("avdija", blob)

    def test_stock_headline_language_avoided_on_leads(self) -> None:
        for scenario in (LOCAL_PROPER_LEAD, self.EDWARDS_TO_GSW, WILLIAMS_TO_CHA):
            _, _, _, _, story, _ = _sections(scenario)
            headline = (story["lead"].get("headline") or "").lower()
            self.assertNotRegex(headline, r"franchise identity engine")
            self.assertNotRegex(headline, r"identity tax")
            self.assertNotRegex(headline, r"draft-night path")
            self.assertNotRegex(headline, r"cleanest.*runway")


if __name__ == "__main__":
    unittest.main()
