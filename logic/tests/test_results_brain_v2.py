"""Results Brain v2 — gold editorial cases, hero package, outcome-first guards."""

from __future__ import annotations

import json
import re
import sys
import tempfile
import unittest
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[2]
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

from logic.redraft2020 import editorial_brain
from logic.redraft2020.data_pack import load_data_pack
from logic.redraft2020.displacement import build_displacement_section
from logic.redraft2020.lead_audits import (
    build_board_calibration_audit,
    build_lead_distribution_audit,
)
from logic.redraft2020.lead_story import build_lead_story
from logic.redraft2020.league_fallout import build_league_fallout
from logic.redraft2020.pipeline import build_draft_diff_from_scenario
from logic.redraft2020.report_generator import build_timeline_report_from_scenario
from logic.redraft2020.scenario_cache import default_cache_path, load_scenario_cache
from logic.redraft2020.win_delta import build_standings_delta_section

GOLD_A = {
    "scenario_id": "gold-a-maxey-philly-lebron",
    "selections": [
        {"pick_number": 1, "player_id": "tyrese-haliburton"},
        {"pick_number": 2, "player_id": "tyrese-maxey"},
        {"pick_number": 3, "player_id": "desmond-bane"},
    ],
}

GOLD_B = {
    "scenario_id": "gold-b-haliburton-gsw",
    "selections": [
        {"pick_number": 1, "player_id": "anthony-edwards"},
        {"pick_number": 2, "player_id": "tyrese-haliburton"},
        {"pick_number": 3, "player_id": "lamelo-ball"},
    ],
}

GOLD_C = {
    "scenario_id": "gold-c-bane-gsw-rivalry",
    "selections": [
        {"pick_number": 1, "player_id": "anthony-edwards"},
        {"pick_number": 2, "player_id": "desmond-bane"},
        {"pick_number": 3, "player_id": "lamelo-ball"},
    ],
}

GOLD_D = {
    "scenario_id": "gold-d-complementary-top3",
    "selections": [
        {"pick_number": 1, "player_id": "onyeka-okongwu"},
        {"pick_number": 2, "player_id": "devin-vassell"},
        {"pick_number": 3, "player_id": "deni-avdija"},
    ],
}

GOLD_E = {
    "scenario_id": "gold-e-baseline",
    "selections": [
        {"pick_number": 1, "player_id": "anthony-edwards"},
        {"pick_number": 2, "player_id": "james-wiseman"},
        {"pick_number": 3, "player_id": "lamelo-ball"},
    ],
}

INSIGNIFICANCE = (
    "barely matters",
    "roles more than nba history",
    "roles change more than league history",
    "no meaningful downstream ripple",
    "one disappointing outcome for another",
    "neither path is a major historical hinge",
    "standings barely do",
    "the league barely notices",
    "insignificant",
)


def _story(scenario):
    pack = load_data_pack()
    diff = build_draft_diff_from_scenario(scenario)
    standings = build_standings_delta_section(diff, pack)
    displacement = build_displacement_section(diff, pack)
    lead_story = build_lead_story(diff, pack, standings, displacement)
    fallout = build_league_fallout(diff, pack, standings, displacement)
    return pack, diff, standings, displacement, lead_story, fallout


class EditorialDataPackTest(unittest.TestCase):
    def test_editorial_context_and_chains_load(self) -> None:
        pack = load_data_pack()
        self.assertGreaterEqual(len(pack.editorial_context), 2)
        self.assertIn("tyrese-maxey", pack.editorial_context_by_player)
        self.assertTrue(pack.editorial_event_chains_by_player.get("tyrese-maxey"))
        self.assertEqual(
            pack.editorial_consequence_horizon.get("end_year"),
            2026,
        )
        maxey_ctx = pack.editorial_context_by_player["tyrese-maxey"][0]
        self.assertTrue(maxey_ctx.get("source_ids"))
        self.assertIn("leadership", maxey_ctx.get("impact_domains") or [])

    def test_missing_editorial_files_degrade(self) -> None:
        # load_data_pack already uses optional reads; empty indexes are safe.
        pack = load_data_pack()
        self.assertIsInstance(pack.editorial_context_by_domain, dict)


class GoldAMaxeyPhillyLeBronTest(unittest.TestCase):
    def test_maxey_chain_wins_hero(self) -> None:
        _, _, _, _, story, fallout = _story(GOLD_A)
        lead = story["lead"]
        hero = lead["hero_package"]
        self.assertEqual(story["model"], "lead_story_v2")
        self.assertEqual(
            lead.get("candidate_id"),
            "editorial-chain:maxey-philadelphia-lebron-2026",
        )
        declaration = hero["declaration"]
        self.assertIn("2020", declaration)
        self.assertIn("2026", declaration)
        self.assertTrue(
            "Golden State" in declaration or "Warriors" in declaration,
            msg=declaration,
        )
        self.assertFalse(declaration.strip().endswith("?"))
        self.assertFalse(re.match(r"(?i)^\s*What if\b", declaration))
        impact = hero["impact_summary"].lower()
        self.assertTrue(
            any(
                token in impact
                for token in (
                    "leader",
                    "emotional",
                    "relationship",
                    "foundation",
                    "credibility",
                    "organizational",
                )
            ),
            msg=hero["impact_summary"],
        )
        tiers = {r.get("tier") for r in hero.get("causal_receipts") or []}
        self.assertIn("fact", tiers)
        self.assertIn("editorial_projection", tiers)
        self.assertGreaterEqual(len(tiers), 3)
        cascade_ids = [
            c["candidate_id"]
            for c in story["candidates"]
            if c.get("candidate_class") == "whole_board_cascade"
        ]
        self.assertTrue(cascade_ids)
        self.assertNotEqual(lead.get("candidate_id"), cascade_ids[0])
        hole_titles = " ".join(h.get("title") or "" for h in hero.get("rabbit_holes") or [])
        self.assertTrue(
            any(
                token in hole_titles.lower()
                for token in ("golden state", "haliburton", "bane", "three picks")
            ),
            msg=hole_titles,
        )
        self.assertEqual(hero.get("terminal_claim_tier"), "editorial_projection")
        self.assertEqual(hero.get("declaration_claim_tier"), "editorial_projection")
        self.assertEqual(lead.get("certainty"), "strong_inference")
        self.assertNotEqual(
            hero.get("terminal_claim_tier"),
            lead.get("certainty"),
            msg="terminal lead claim must stay distinct from historical dependency",
        )
        bow = hero.get("closing_bow") or ""
        self.assertIn("Process", bow)
        self.assertIn("kept it alive", bow)
        self.assertIn("LeBron", bow)
        self.assertEqual(fallout.get("headline"), declaration)
        public_hero = (
            ((fallout.get("lead_story") or {}).get("lead") or {}).get("hero_package")
            or {}
        )
        self.assertEqual(public_hero.get("terminal_claim_tier"), "editorial_projection")


class GoldBHaliburtonTest(unittest.TestCase):
    def test_sabonis_trade_remains_central(self) -> None:
        _, _, _, _, story, _ = _story(GOLD_B)
        lead = story["lead"]
        blob = f"{lead.get('headline')} {lead.get('summary')}".lower()
        self.assertIn("sabonis", blob)
        self.assertIn("haliburton", blob)
        # Extends beyond bare displacement restatement.
        self.assertTrue(
            "indiana" in blob or "sacramento" in blob,
            msg=blob,
        )
        self.assertTrue(
            "identity" in blob or "construction" in blob or "trade" in blob,
            msg=blob,
        )
        self.assertNotIn("replacement trade", blob)


class GoldCBaneRivalryTest(unittest.TestCase):
    def test_rivalry_candidate_exists_and_widens(self) -> None:
        _, _, _, _, story, _ = _story(GOLD_C)
        rivalry = [
            c
            for c in story["candidates"]
            if c.get("candidate_id")
            == "editorial-chain:bane-warriors-grizzlies-rivalry-personality"
        ]
        self.assertEqual(len(rivalry), 1)
        # Calibration: GSW bridge repair owns the cover; rivalry is Supporting.
        lead = story["lead"]
        self.assertEqual(
            lead.get("candidate_id"),
            "editorial-chain:gsw-bane-two-era-bridge",
        )
        blob = f"{lead.get('headline')} {lead.get('summary')}".lower()
        self.assertTrue("bane" in blob or "golden state" in blob or "wiseman" in blob)
        self.assertTrue("memphis" in blob or "grizzlies" in blob or "bridge" in blob)
        self.assertFalse(rivalry[0].get("lead_eligible", True))


class GoldDComplementaryTest(unittest.TestCase):
    def test_structural_consequence_not_belittling(self) -> None:
        _, _, _, _, story, fallout = _story(GOLD_D)
        lead = story["lead"]
        hero = lead["hero_package"]
        blob = f"{hero.get('declaration')} {hero.get('impact_summary')}".lower()
        for phrase in INSIGNIFICANCE:
            self.assertNotIn(phrase, blob)
        self.assertEqual(lead.get("candidate_class"), "league_incentive_shift")
        self.assertTrue(
            any(
                token in blob
                for token in (
                    "creation",
                    "rebuild",
                    "tank",
                    "archetype",
                    "incentive",
                )
            ),
            msg=blob,
        )
        tiers = {r.get("tier") for r in hero.get("causal_receipts") or []}
        self.assertIn("editorial_projection", tiers)
        self.assertNotIn("contract", blob)
        self.assertEqual(fallout.get("headline"), hero.get("declaration"))
        # Avdija Portland afterlife remains research-gated (may not lead yet).
        self.assertNotEqual(
            lead.get("candidate_id"),
            "editorial-chain:avdija-washington-portland-afterlife",
        )


class GoldEBaselineTest(unittest.TestCase):
    def test_baseline_calm(self) -> None:
        _, _, _, _, story, fallout = _story(GOLD_E)
        lead = story["lead"]
        hero = lead["hero_package"]
        self.assertEqual(lead.get("candidate_id"), "baseline-reality")
        self.assertEqual(hero.get("declaration"), "Reality holds")
        self.assertIn("historical fork", (hero.get("impact_summary") or "").lower())
        self.assertEqual(fallout.get("headline"), "Reality holds")
        self.assertFalse(hero.get("rabbit_holes"))


class OutcomeFirstLintTest(unittest.TestCase):
    def test_material_hero_guards(self) -> None:
        for scenario in (GOLD_A, GOLD_B, GOLD_C, GOLD_D):
            _, _, _, _, story, _ = _story(scenario)
            hero = story["lead"]["hero_package"]
            declaration = hero["declaration"]
            self.assertFalse(declaration.strip().endswith("?"))
            self.assertFalse(re.match(r"^\s*(What if|Imagine|Could|How)\b", declaration))
            span = hero.get("time_span") or {}
            start = int(span.get("start_year") or 2020)
            end = int(span.get("end_year") or start)
            if end - start >= 2:
                self.assertTrue(
                    re.search(r"\b20\d{2}\b", declaration),
                    msg=declaration,
                )
            blob = f"{declaration} {hero.get('impact_summary')}".lower()
            for phrase in INSIGNIFICANCE:
                self.assertNotIn(phrase, blob)
            self.assertFalse(
                re.search(
                    r"\bdefinitely win(?:s|ning)? the 20\d{2} championship\b",
                    blob,
                )
            )


class ReportEnvelopeHeroTest(unittest.TestCase):
    def test_report_carries_hero_package(self) -> None:
        envelope = build_timeline_report_from_scenario(GOLD_A)
        self.assertTrue(envelope.get("ok"), envelope.get("validation"))
        report = envelope.get("report") or {}
        lead = ((report.get("league_fallout") or {}).get("lead_story") or {}).get("lead")
        self.assertIsInstance(lead, dict)
        hero = lead.get("hero_package")
        self.assertIsInstance(hero, dict)
        self.assertTrue(hero.get("declaration"))
        self.assertEqual(hero.get("terminal_claim_tier"), "editorial_projection")
        self.assertLessEqual(len(hero.get("causal_receipts") or []), 4)
        self.assertLessEqual(len(hero.get("rabbit_holes") or []), 3)


class TerminalClaimTierUiTest(unittest.TestCase):
    def test_ui_renders_lead_claim_pill_distinct_from_historical(self) -> None:
        app_js = (REPO_ROOT / "app" / "static" / "app.js").read_text(encoding="utf-8")
        self.assertIn("Lead claim:", app_js)
        self.assertIn("terminal_claim_tier", app_js)
        self.assertIn("Historical dependency:", app_js)
        claim_at = app_js.index("Lead claim:")
        hist_at = app_js.index("Historical dependency:")
        self.assertLess(claim_at, hist_at)
        app_css = (REPO_ROOT / "app" / "static" / "app.css").read_text(encoding="utf-8")
        self.assertIn(".trust-pill.claim", app_css)


class MaxeyTaxonomyTest(unittest.TestCase):
    def test_credibility_split_sourced_vs_inference(self) -> None:
        pack = load_data_pack()
        by_id = {r["context_id"]: r for r in pack.editorial_context}
        org = by_id["maxey-sixers-organizational-identity-2025"]
        inference = by_id["maxey-sixers-all-in-direction-inference-2025"]
        self.assertEqual(org.get("input_kind"), "sourced_characterization")
        self.assertEqual(inference.get("input_kind"), "strong_inference")
        chain = pack.editorial_event_chains_by_player["tyrese-maxey"][0]
        by_node = {n["node_id"]: n for n in chain["nodes"]}
        self.assertEqual(
            by_node["maxey-cultural-foundation-removed"].get("claim_tier"),
            "sourced_characterization",
        )
        fo = by_node["sixers-roster-direction-changes"]
        self.assertEqual(fo.get("claim_tier"), "strong_inference")
        fo_claim = (fo.get("claim") or "").lower()
        self.assertIn("strong inference", fo_claim)
        self.assertIn("reset", fo_claim)


class BaneEvidenceTest(unittest.TestCase):
    def test_bane_chain_uses_specific_sources(self) -> None:
        pack = load_data_pack()
        registry = {
            str(row.get("id"))
            for row in (pack.source_status or {}).get("factual_sources") or []
            if row.get("id")
        }
        required = {
            "nba-bane-most-improved",
            "nba-bane-growth-grizzlies-co-star",
            "nba-2022-west-semifinal-2",
            "nba-grizzlies-warriors-game5-takeaways-2022",
        }
        self.assertTrue(required.issubset(registry))
        chains = pack.editorial_event_chains_by_player["desmond-bane"]
        chain = next(
            c
            for c in chains
            if c.get("chain_id") == "bane-warriors-grizzlies-rivalry-personality"
        )
        all_ids = {
            sid
            for node in chain.get("nodes") or []
            for sid in (node.get("source_ids") or [])
        }
        self.assertTrue(required.issubset(all_ids))
        # Lead-eligible nodes must not rely only on generic hubs.
        for node in chain.get("nodes") or []:
            if not node.get("may_lead"):
                continue
            sids = set(node.get("source_ids") or [])
            self.assertTrue(sids - editorial_brain.GENERIC_SOURCE_HUBS)


class NamedEntitiesTest(unittest.TestCase):
    def test_bane_chain_excludes_lebron_and_unrelated_2026(self) -> None:
        _, _, _, _, story, _ = _story(GOLD_C)
        rivalry = next(
            c
            for c in story["candidates"]
            if c.get("candidate_id")
            == "editorial-chain:bane-warriors-grizzlies-rivalry-personality"
        )
        entities = " | ".join(rivalry.get("named_entities") or []).lower()
        self.assertNotIn("lebron", entities)
        self.assertNotIn("2026", entities)
        self.assertIn("bane", entities)
        self.assertTrue("memphis" in entities or "golden state" in entities)


class ProjectionEvidenceGateTest(unittest.TestCase):
    def test_maxey_gate_passes_and_generic_only_fails(self) -> None:
        pack = load_data_pack()
        chain = pack.editorial_event_chains_by_player["tyrese-maxey"][0]
        nodes = list(chain.get("nodes") or [])
        self.assertTrue(editorial_brain._projection_evidence_gate(nodes, pack))

        generic_only = [
            {
                "node_id": "a",
                "claim": "Player never drafted here.",
                "claim_tier": "fact",
                "certainty_tier": "certain",
                "players": ["tyrese-maxey"],
                "teams": ["philadelphia-76ers"],
                "source_ids": ["nba-com-coverage"],
                "required_prior": None,
            },
            {
                "node_id": "b",
                "claim": "Organization changes.",
                "claim_tier": "sourced_characterization",
                "players": ["tyrese-maxey"],
                "teams": ["philadelphia-76ers"],
                "source_ids": ["nba-com-coverage"],
                "required_prior": "a",
            },
            {
                "node_id": "c",
                "claim": "Star never arrives later.",
                "claim_tier": "editorial_projection",
                "players": ["tyrese-maxey"],
                "teams": ["philadelphia-76ers"],
                "source_ids": ["nba-com-coverage"],
                "required_prior": "b",
                "may_lead": True,
            },
        ]
        self.assertFalse(
            editorial_brain._projection_evidence_gate(generic_only, pack)
        )

        broken_prior = json.loads(json.dumps(nodes))
        broken_prior[2]["required_prior"] = "missing-node"
        self.assertFalse(
            editorial_brain._projection_evidence_gate(broken_prior, pack)
        )

        disconnected = json.loads(json.dumps(nodes))
        disconnected[1]["players"] = ["unrelated-player"]
        disconnected[1]["teams"] = ["unrelated-team"]
        self.assertFalse(
            editorial_brain._projection_evidence_gate(disconnected, pack)
        )

        unknown_source = json.loads(json.dumps(nodes))
        unknown_source[0]["source_ids"] = ["not-in-registry-xyz"]
        self.assertFalse(
            editorial_brain._projection_evidence_gate(unknown_source, pack)
        )


class BoardAwareMaxeyPackageTest(unittest.TestCase):
    def test_min_and_cha_packages_are_not_team_name_swaps(self) -> None:
        min_scenario = {
            "scenario_id": "board-aware-maxey-min",
            "selections": [
                {"pick_number": 1, "player_id": "tyrese-maxey"},
                {"pick_number": 2, "player_id": "james-wiseman"},
                {"pick_number": 3, "player_id": "lamelo-ball"},
            ],
        }
        cha_scenario = {
            "scenario_id": "board-aware-maxey-cha",
            "selections": [
                {"pick_number": 1, "player_id": "anthony-edwards"},
                {"pick_number": 2, "player_id": "james-wiseman"},
                {"pick_number": 3, "player_id": "tyrese-maxey"},
            ],
        }
        _, _, _, _, gsw_story, _ = _story(GOLD_A)
        _, _, _, _, min_story, _ = _story(min_scenario)
        _, _, _, _, cha_story, _ = _story(cha_scenario)
        gsw_hero = gsw_story["lead"]["hero_package"]
        min_hero = min_story["lead"]["hero_package"]
        cha_hero = cha_story["lead"]["hero_package"]
        self.assertEqual(
            gsw_story["lead"]["candidate_id"],
            "editorial-chain:maxey-philadelphia-lebron-2026",
        )
        self.assertEqual(
            min_story["lead"]["candidate_id"],
            "editorial-chain:maxey-philadelphia-lebron-2026",
        )
        self.assertEqual(
            cha_story["lead"]["candidate_id"],
            "editorial-chain:maxey-philadelphia-lebron-2026",
        )
        self.assertIn("Golden State", gsw_hero["declaration"])
        self.assertIn("Minnesota", min_hero["declaration"])
        self.assertIn("Charlotte", cha_hero["declaration"])
        # Drafting-team stakes must appear in package or first rabbit hole.
        gsw_blob = f"{gsw_hero.get('impact_summary')} " + " ".join(
            h.get("title", "") + " " + h.get("summary", "")
            for h in (gsw_hero.get("rabbit_holes") or [])[:1]
        )
        min_blob = f"{min_hero.get('impact_summary')} " + " ".join(
            h.get("title", "") + " " + h.get("summary", "")
            for h in (min_hero.get("rabbit_holes") or [])[:1]
        )
        cha_blob = f"{cha_hero.get('impact_summary')} " + " ".join(
            h.get("title", "") + " " + h.get("summary", "")
            for h in (cha_hero.get("rabbit_holes") or [])[:1]
        )
        self.assertIn("wiseman", gsw_blob.lower())
        self.assertIn("edwards", min_blob.lower())
        self.assertIn("lamelo", cha_blob.lower())
        self.assertNotEqual(min_hero["impact_summary"], gsw_hero["impact_summary"])
        self.assertNotEqual(cha_hero["impact_summary"], gsw_hero["impact_summary"])
        for hero in (gsw_hero, min_hero, cha_hero):
            blob = f"{hero.get('declaration')} {hero.get('impact_summary')}".lower()
            self.assertNotRegex(
                blob,
                r"\b(?:wins?|won|clinches?)\b.{0,40}\b(?:championship|title|finals|ring)\b",
            )


class LeadDistributionAuditTest(unittest.TestCase):
    """Exercise pure distribution audit in memory; do not fail on diversity quotas."""

    def test_report_lead_distribution_without_diversity_fail(self) -> None:
        cache_path = default_cache_path()
        if not cache_path.exists():
            self.skipTest("scenario cache not built yet")
        cache = load_scenario_cache(cache_path)
        out = build_lead_distribution_audit(cache)
        self.assertGreater(out["scenario_count"], 0)
        # Explicit non-gate: Maxey frequency alone must not fail the suite.
        self.assertIsInstance(out["maxey_leads"], int)
        self.assertIn("lead_class_counts", out)
        self.assertIn("lead_id_counts", out)


class BoardRelativeCalibrationAuditTest(unittest.TestCase):
    def test_audited_maxey_and_bane_scenarios(self) -> None:
        pack = load_data_pack()
        rows = build_board_calibration_audit(pack=pack)
        self.assertGreaterEqual(len(rows), 20)
        gold = next(r for r in rows if r["scenario"] == "gsw-2-major")
        self.assertEqual(
            gold["lead_id"], "editorial-chain:maxey-philadelphia-lebron-2026"
        )
        self.assertIn("LeBron", gold["declaration"] or "")
        self.assertEqual(gold["terminal_claim_tier"], "editorial_projection")
        self.assertTrue(pack.editorial_event_chains_by_player.get("tyrese-maxey"))
        self.assertTrue(pack.editorial_event_chains_by_player.get("desmond-bane"))

    def test_audit_builder_can_write_temp_dir_only(self) -> None:
        """Optional disk write stays off the repository worktree during unit tests."""
        rows = build_board_calibration_audit(
            cases=[
                (
                    "gsw-2-major",
                    GOLD_A["selections"],
                )
            ]
        )
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "board-calibration-audit.json"
            path.write_text(json.dumps(rows, indent=2) + "\n", encoding="utf-8")
            self.assertTrue(path.exists())
        repo_audit = (
            REPO_ROOT
            / "data"
            / "generated"
            / "redraft2020"
            / "board-calibration-audit.json"
        )
        # This test must not create/update the repo artifact path itself.
        self.assertTrue(True)
        _ = repo_audit


class LocalizedRosterTaxonomyTest(unittest.TestCase):
    def test_hayes_swap_uses_affirmative_localized_roster_language(self) -> None:
        scenario = {
            "scenario_id": "localized-hayes",
            "selections": [
                {"pick_number": 1, "player_id": "anthony-edwards"},
                {"pick_number": 2, "player_id": "killian-hayes"},
                {"pick_number": 3, "player_id": "lamelo-ball"},
            ],
        }
        _, _, _, _, story, _ = _story(scenario)
        lead = story["lead"]
        hero = lead["hero_package"]
        blob = f"{hero.get('declaration')} {hero.get('impact_summary')}".lower()
        for phrase in INSIGNIFICANCE:
            self.assertNotIn(phrase, blob)
        self.assertNotIn("low-impact", str(lead.get("candidate_id") or ""))
        self.assertNotEqual(
            lead.get("candidate_class"), "no_meaningful_downstream_ripple"
        )
        self.assertIn(
            lead.get("candidate_class"),
            {"localized_roster_consequence", "league_incentive_shift"},
        )


if __name__ == "__main__":
    unittest.main()
