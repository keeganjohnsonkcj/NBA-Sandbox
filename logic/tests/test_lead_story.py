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
        self.assertTrue(story.get("invariant_applied") or lead.get("invariant_applied"))

        # Local Warriors runway remains as a supporting candidate, not the lead.
        local = [
            c
            for c in story["candidates"]
            if c.get("scope") == "drafting_team"
            and "golden-state" in (c.get("candidate_id") or "")
        ]
        self.assertTrue(local)
        self.assertLess(local[0]["total_score"], lead["total_score"])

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

    def test_local_shuffle_may_lead_without_outside_ripples(self) -> None:
        _, _, _, disp, story, fallout = _sections(LOCAL_PROPER_LEAD)
        self.assertEqual(disp["entries"], [])
        lead = story["lead"]
        self.assertEqual(lead.get("scope"), "drafting_team")
        self.assertTrue(fallout["headline"])
        notes = " ".join(lead.get("selection_notes") or [])
        self.assertTrue(
            "drafting-team" in notes.lower() or lead.get("scope") == "drafting_team"
        )

    def test_limited_downstream_history_still_produces_lead(self) -> None:
        _, _, _, _, story, fallout = _sections(HAYES_LIMITED)
        self.assertTrue(story["lead"]["headline"])
        self.assertTrue(fallout["headline"])
        lead = story["lead"]
        # Low-tier Hayes displacement must not trigger the league-wide invariant
        # over a grounded local drafting-team consequence.
        self.assertFalse(lead.get("invariant_applied"))
        self.assertNotIn("sabonis", (lead.get("headline") or "").lower())
        self.assertLessEqual(int(lead.get("significance") or 0), 5)


class PatrickWilliamsCalibrationTest(unittest.TestCase):
    def test_williams_generates_competing_consequence_classes(self) -> None:
        _, _, _, _, story, fallout = _sections(WILLIAMS_TO_CHA)
        cands = story["candidates"]
        self.assertGreaterEqual(len(cands), 3)
        headlines = " ".join((c.get("headline") or "") for c in cands).lower()
        # Charlotte loses its real centerpiece (impact card).
        self.assertTrue(
            any(
                "franchise identity" in (c.get("headline") or "").lower()
                or c.get("category") == "franchise_turning_point"
                for c in cands
                if c.get("scope") == "drafting_team"
            ),
            msg="expected a Charlotte franchise-identity candidate",
        )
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
        lead = story["lead"]
        self.assertNotEqual(lead.get("certainty"), "speculative")
        self.assertNotIn("free agent", (lead.get("headline") or "").lower())
        self.assertTrue(fallout["headline"])
        # Stay-with-drafter gap: no invented LaMelo destination.
        gap_classes = {g.get("class") for g in story.get("representation_gaps") or []}
        self.assertIn("displaced_player_lands_elsewhere", gap_classes)


class NoveltyAndSupportTest(unittest.TestCase):
    def test_dynasty_window_language_receives_novelty_penalty(self) -> None:
        _, _, _, _, story, _ = _sections(HALIBURTON_TO_GSW)
        warriors = next(
            c
            for c in story["candidates"]
            if c.get("scope") == "drafting_team"
            and "golden-state" in (c.get("candidate_id") or "")
        )
        codes = {p["code"] for p in warriors.get("penalties") or []}
        self.assertTrue(
            {
                "generic_local_window",
                "repeated_dynasty_window_framing",
            } & codes,
            msg=f"expected novelty/local penalties, got {codes}",
        )
        self.assertNotIn("local_when_leaguewide_exists", codes)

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


if __name__ == "__main__":
    unittest.main()
