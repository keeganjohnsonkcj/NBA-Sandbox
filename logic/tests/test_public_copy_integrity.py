"""Public-copy integrity, research-hint visibility, landing-team metadata."""

from __future__ import annotations

import json
import sys
import unittest
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[2]
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

from logic.redraft2020 import editorial_brain
from logic.redraft2020.data_pack import load_data_pack
from logic.redraft2020.displacement import build_displacement_section
from logic.redraft2020.lead_story import build_lead_story
from logic.redraft2020.pipeline import build_draft_diff_from_scenario
from logic.redraft2020.win_delta import build_standings_delta_section


def _story(selections):
    pack = load_data_pack()
    scenario = {
        "scenario_id": "integrity",
        "selections": [
            {"pick_number": i, "player_id": pid}
            for i, pid in enumerate(selections, 1)
        ],
    }
    diff = build_draft_diff_from_scenario(scenario)
    return build_lead_story(
        diff,
        pack,
        build_standings_delta_section(diff, pack),
        build_displacement_section(diff, pack),
    ), pack


class ChainChronologyTests(unittest.TestCase):
    def test_all_chains_validate(self) -> None:
        pack = load_data_pack()
        errors = editorial_brain.validate_editorial_event_chains(
            pack.editorial_event_chains
        )
        self.assertEqual(errors, [])

    def test_gsw_bane_years_nondecreasing(self) -> None:
        pack = load_data_pack()
        chain = next(
            c
            for c in pack.editorial_event_chains
            if c.get("chain_id") == "gsw-bane-two-era-bridge"
        )
        years = [int(n["year"]) for n in chain["nodes"]]
        self.assertEqual(years, sorted(years))
        self.assertEqual(years, [2020, 2022, 2023])
        self.assertEqual(int(chain["end_year"]), 2023)
        self.assertEqual(int(chain["start_year"]), 2020)

    def test_edwards_horizon_matches_evidence(self) -> None:
        pack = load_data_pack()
        chain = next(
            c
            for c in pack.editorial_event_chains
            if c.get("chain_id") == "edwards-minnesota-franchise-identity"
        )
        self.assertEqual(int(chain["end_year"]), 2024)
        self.assertNotIn("2025", str(chain.get("time_span_label") or ""))


class PublicCopyLintTests(unittest.TestCase):
    def test_live_packages_reject_internal_vocabulary(self) -> None:
        boards = (
            ["tyrese-haliburton", "james-wiseman", "lamelo-ball"],
            ["james-wiseman", "desmond-bane", "deni-avdija"],
            ["tyrese-haliburton", "anthony-edwards", "desmond-bane"],
            ["tyrese-haliburton", "tyrese-maxey", "desmond-bane"],
        )
        for sels in boards:
            story, _ = _story(sels)
            hero = story["lead"]["hero_package"]
            texts = [
                hero.get("declaration") or "",
                hero.get("impact_summary") or "",
                hero.get("closing_bow") or "",
            ]
            for hole in hero.get("rabbit_holes") or []:
                texts.append(f"{hole.get('title') or ''} {hole.get('summary') or ''}")
            errors = editorial_brain.public_copy_lint_errors(*texts)
            self.assertEqual(errors, [], sels)

    def test_haliburton_rejects_categorical_trade_never_happens(self) -> None:
        story, _ = _story(
            ["tyrese-haliburton", "james-wiseman", "lamelo-ball"]
        )
        hero = story["lead"]["hero_package"]
        blob = f"{hero.get('declaration')} {hero.get('impact_summary')}".lower()
        self.assertNotIn("sabonis trade never happens", blob)
        self.assertIn("historical haliburton-for-sabonis", blob)
        self.assertTrue(
            "minnesota" in (hero.get("declaration") or "").lower()
        )


class ResearchHintVisibilityTests(unittest.TestCase):
    def test_research_hints_internal_not_public(self) -> None:
        story, _ = _story(
            ["tyrese-haliburton", "james-wiseman", "lamelo-ball"]
        )
        lead = story["lead"]
        self.assertEqual(
            lead.get("candidate_id"),
            "editorial-chain:haliburton-trade-indiana-identity-braid",
        )
        research_ids = {
            h.get("hint_id") for h in (lead.get("research_only_hints") or [])
        }
        self.assertIn("indiana-fiscal-research", research_ids)
        self.assertIn("east-pathway-research", research_ids)
        public_titles = " ".join(
            f"{h.get('title')} {h.get('summary')}"
            for h in (lead.get("hero_package") or {}).get("rabbit_holes") or []
        ).lower()
        self.assertNotIn("fiscal", public_titles)
        self.assertNotIn("negative-space", public_titles)
        self.assertNotIn("research candidate", public_titles)

    def test_edwards_and_bane_research_hidden(self) -> None:
        story, _ = _story(
            ["tyrese-haliburton", "anthony-edwards", "desmond-bane"]
        )
        lead = story["lead"]
        research_ids = {
            h.get("hint_id") for h in (lead.get("research_only_hints") or [])
        }
        public = " ".join(
            f"{h.get('title')} {h.get('summary')}"
            for h in (lead.get("hero_package") or {}).get("rabbit_holes") or []
        ).lower()
        if lead.get("candidate_id") == "editorial-chain:edwards-minnesota-franchise-identity":
            self.assertIn("gobert-dependency-research", research_ids)
            self.assertNotIn("gobert-trade dependency research", public)
        # GSW bridge boards hide Orlando research.
        story2, _ = _story(["anthony-edwards", "desmond-bane", "james-wiseman"])
        lead2 = story2["lead"]
        self.assertEqual(
            lead2.get("candidate_id"),
            "editorial-chain:gsw-bane-two-era-bridge",
        )
        research2 = {
            h.get("hint_id") for h in (lead2.get("research_only_hints") or [])
        }
        self.assertIn("bane-orlando-research", research2)
        public2 = " ".join(
            f"{h.get('title')} {h.get('summary')}"
            for h in (lead2.get("hero_package") or {}).get("rabbit_holes") or []
        ).lower()
        self.assertNotIn("orlando afterlife research", public2)
        self.assertNotIn("research the later", public2)


class LandingTeamMetadataTests(unittest.TestCase):
    def test_edwards_to_golden_state(self) -> None:
        story, _ = _story(
            ["james-wiseman", "anthony-edwards", "lamelo-ball"]
        )
        cand = next(
            c
            for c in story["candidates"]
            if c.get("candidate_id")
            == "editorial-chain:edwards-minnesota-franchise-identity"
        )
        self.assertTrue(cand.get("trigger_reassigned_in_top3"))
        self.assertEqual(cand.get("drafting_team_id"), "golden-state-warriors")
        self.assertEqual(cand.get("landing_team_id"), "golden-state-warriors")
        self.assertEqual(
            cand.get("historical_path_team_id"), "minnesota-timberwolves"
        )
        self.assertIn("minnesota-timberwolves", cand.get("teams") or [])
        self.assertIn("golden-state-warriors", cand.get("teams") or [])
        entities = " ".join(cand.get("named_entities") or []).lower()
        self.assertTrue("minnesota" in entities or "timberwolves" in entities)
        self.assertTrue("golden state" in entities or "warriors" in entities)

    def test_edwards_to_charlotte(self) -> None:
        story, _ = _story(
            ["james-wiseman", "lamelo-ball", "anthony-edwards"]
        )
        cand = next(
            c
            for c in story["candidates"]
            if c.get("candidate_id")
            == "editorial-chain:edwards-minnesota-franchise-identity"
        )
        self.assertEqual(cand.get("drafting_team_id"), "charlotte-hornets")
        self.assertEqual(cand.get("landing_team_id"), "charlotte-hornets")
        self.assertEqual(
            cand.get("historical_path_team_id"), "minnesota-timberwolves"
        )
        self.assertTrue(cand.get("lead_eligible"))

    def test_edwards_omitted_not_lead_eligible(self) -> None:
        story, _ = _story(
            ["tyrese-haliburton", "james-wiseman", "lamelo-ball"]
        )
        cand = next(
            c
            for c in story["candidates"]
            if c.get("candidate_id")
            == "editorial-chain:edwards-minnesota-franchise-identity"
        )
        self.assertFalse(cand.get("lead_eligible"))
        self.assertFalse(cand.get("trigger_reassigned_in_top3"))
        self.assertIsNone(cand.get("landing_team_id"))
        blob = f"{cand.get('headline')} {cand.get('summary')}".lower()
        self.assertNotIn("another top 3 team", blob)

    def test_edwards_remaining_at_minnesota_no_candidate(self) -> None:
        story, _ = _story(
            ["anthony-edwards", "james-wiseman", "lamelo-ball"]
        )
        matches = [
            c
            for c in story["candidates"]
            if c.get("candidate_id")
            == "editorial-chain:edwards-minnesota-franchise-identity"
        ]
        self.assertEqual(matches, [])


class Scenario6AfterHorizonTests(unittest.TestCase):
    def test_edwards_still_beats_hali_with_truthful_horizon(self) -> None:
        story, _ = _story(
            ["tyrese-haliburton", "anthony-edwards", "desmond-bane"]
        )
        lead = story["lead"]
        self.assertEqual(
            lead.get("candidate_id"),
            "editorial-chain:edwards-minnesota-franchise-identity",
        )
        self.assertEqual(int(lead.get("end_year") or 0), 2024)
        eligible = sorted(
            [c for c in story["candidates"] if c.get("lead_eligible", True)],
            key=lambda c: -float(c.get("total_score") or 0),
        )
        edwards = eligible[0]
        hali = next(
            c
            for c in eligible
            if c.get("candidate_id")
            == "editorial-chain:haliburton-trade-indiana-identity-braid"
        )
        self.assertGreater(
            float(edwards.get("total_score") or 0),
            float(hali.get("total_score") or 0),
        )
        # Transparent general rule remains present — not a candidate-id override.
        codes = {b.get("code") for b in (edwards.get("bonuses") or [])}
        self.assertIn("singular_franchise_face_dominance", codes)


class PackageSignalsHonestyTests(unittest.TestCase):
    def test_package_selection_signals_bonus_present(self) -> None:
        story, _ = _story(
            ["tyrese-haliburton", "james-wiseman", "lamelo-ball"]
        )
        lead = story["lead"]
        codes = {b.get("code") for b in (lead.get("bonuses") or [])}
        self.assertIn("package_selection_signals", codes)
        signals = lead.get("package_signals") or {}
        for key in (
            "causal_coherence",
            "shared_hinge_strength",
            "downstream_connectivity",
            "bundle_complexity",
            "independent_hero_collision",
            "reader_cognitive_load",
        ):
            self.assertIn(key, signals)


class LeadDistributionCounterTests(unittest.TestCase):
    def test_audit_has_explicit_spine_counters(self) -> None:
        from logic.redraft2020.lead_audits import build_lead_distribution_audit
        from logic.redraft2020.scenario_cache import (
            default_cache_path,
            load_scenario_cache,
        )

        path = default_cache_path()
        if not path.exists():
            self.skipTest("scenario cache not built")
        audit = build_lead_distribution_audit(load_scenario_cache(path))
        for key in (
            "bane_rivalry_leads",
            "gsw_bane_bridge_leads",
            "haliburton_identity_braid_leads",
            "edwards_identity_leads",
            "maxey_projection_leads",
        ):
            self.assertIn(key, audit)


if __name__ == "__main__":
    unittest.main()
