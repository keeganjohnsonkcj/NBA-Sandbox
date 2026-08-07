"""Basketball Brain v1 — archetypes, environments, and fit explanations."""

from __future__ import annotations

import json
import sys
import unittest
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[2]
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

from logic.redraft2020 import (  # noqa: E402
    build_timeline_report_from_scenario,
    load_data_pack,
    validate_timeline_report,
)
from logic.redraft2020.pipeline import build_draft_diff_from_scenario  # noqa: E402
from logic.redraft2020.basketball_brain import (  # noqa: E402
    BRAIN_MODEL_ID,
    NEED_VOCAB,
    PLAYOFF_SCALABILITY,
    ROLE_VOCAB,
    TRUST_LABEL,
    VETERAN_PRESSURE,
    build_basketball_brain_section,
    explain_pick_swap,
    player_archetype,
    team_environment,
)

TOP3_TEAMS = (
    "minnesota-timberwolves",
    "golden-state-warriors",
    "charlotte-hornets",
)
ARCHETYPE_REQUIRED = (
    "player_id",
    "archetype_label",
    "primary_roles",
    "secondary_roles",
    "offensive_traits",
    "defensive_traits",
    "context_needs",
    "development_runway",
    "risk_flags",
    "playoff_scalability",
    "translation_note",
    "verified",
    "input_kind",
    "source_notes",
)
ENVIRONMENT_REQUIRED = (
    "team_id",
    "team_name",
    "timeline_state_2020",
    "primary_needs",
    "secondary_needs",
    "usage_environment",
    "spacing_context",
    "defensive_context",
    "development_runway",
    "veteran_pressure",
    "role_conflict_risks",
    "role_unlocks",
    "verified",
    "input_kind",
    "source_notes",
)


class BasketballBrainDataTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.pack = load_data_pack()
        cls.archetypes_doc = json.loads(
            (REPO_ROOT / "data/players/2020/archetypes.json").read_text(encoding="utf-8")
        )
        cls.environments_doc = json.loads(
            (REPO_ROOT / "data/teams/2020/environments.json").read_text(encoding="utf-8")
        )

    def test_every_curated_player_has_an_archetype(self) -> None:
        missing = [
            pid
            for pid in self.pack.curated_players
            if pid not in self.pack.player_archetypes
        ]
        self.assertEqual(missing, [], f"archetypes.json missing {missing}")

    def test_every_top3_team_has_an_environment(self) -> None:
        missing = [tid for tid in TOP3_TEAMS if tid not in self.pack.team_environments]
        self.assertEqual(missing, [], f"environments.json missing {missing}")

    def test_archetype_ids_match_curated_board(self) -> None:
        extras = set(self.pack.player_archetypes) - set(self.pack.curated_players)
        self.assertEqual(extras, set(), f"unknown archetype player_ids: {extras}")

    def test_environment_ids_are_known_franchises(self) -> None:
        known = set(self.pack.franchise_by_id)
        for tid in self.pack.team_environments:
            self.assertIn(tid, known, tid)

    def test_archetype_required_fields_and_enums(self) -> None:
        for pid, row in self.pack.player_archetypes.items():
            for key in ARCHETYPE_REQUIRED:
                self.assertIn(key, row, f"{pid} missing {key}")
            self.assertFalse(row.get("verified"), pid)
            self.assertEqual(row.get("input_kind"), "internal_model_assumption", pid)
            self.assertIn(row.get("playoff_scalability"), PLAYOFF_SCALABILITY, pid)
            for role in list(row.get("primary_roles") or []) + list(
                row.get("secondary_roles") or []
            ):
                self.assertIn(role, ROLE_VOCAB, f"{pid} role {role!r}")

    def test_environment_required_fields_and_enums(self) -> None:
        for tid, row in self.pack.team_environments.items():
            for key in ENVIRONMENT_REQUIRED:
                self.assertIn(key, row, f"{tid} missing {key}")
            self.assertFalse(row.get("verified"), tid)
            self.assertEqual(row.get("input_kind"), "mixed_fact_and_assumption", tid)
            self.assertIn(row.get("veteran_pressure"), VETERAN_PRESSURE, tid)
            for need in list(row.get("primary_needs") or []) + list(
                row.get("secondary_needs") or []
            ):
                self.assertIn(need, NEED_VOCAB, f"{tid} need {need!r}")

    def test_vocabulary_blocks_are_present(self) -> None:
        self.assertTrue(self.archetypes_doc.get("vocabulary"))
        self.assertTrue(self.environments_doc.get("vocabulary"))


class BasketballBrainEngineTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.pack = load_data_pack()

    def test_explain_pick_swap_is_deterministic(self) -> None:
        a = explain_pick_swap(
            self.pack,
            team_id="golden-state-warriors",
            pick_number=2,
            alt_player_id="tyrese-haliburton",
            real_player_id="james-wiseman",
            report_confidence="Medium",
        )
        b = explain_pick_swap(
            self.pack,
            team_id="golden-state-warriors",
            pick_number=2,
            alt_player_id="tyrese-haliburton",
            real_player_id="james-wiseman",
            report_confidence="Medium",
        )
        self.assertEqual(a, b)
        self.assertEqual(a["trust_label"], TRUST_LABEL)
        self.assertTrue(a["fit_summary"])
        self.assertTrue(a["role_gain"])
        self.assertTrue(a["role_loss"])
        self.assertTrue(a["runway_note"])
        self.assertTrue(a["translation_risk"])
        self.assertTrue(a["basketball_reasons"])
        self.assertIn(a["confidence"], {"Medium", "Low"})

    def test_brain_confidence_never_exceeds_report_confidence(self) -> None:
        expl = explain_pick_swap(
            self.pack,
            team_id="minnesota-timberwolves",
            pick_number=1,
            alt_player_id="lamelo-ball",
            real_player_id="anthony-edwards",
            report_confidence="Low",
        )
        self.assertEqual(expl["confidence"], "Low")

    def test_baseline_scenario_has_empty_explanations(self) -> None:
        scenario = {
            "scenario_id": "baseline-brain",
            "year": 2020,
            "mode": "top3",
            "selections": [
                {"pick_number": 1, "player_id": "anthony-edwards"},
                {"pick_number": 2, "player_id": "james-wiseman"},
                {"pick_number": 3, "player_id": "lamelo-ball"},
            ],
        }
        diff = build_draft_diff_from_scenario(scenario)
        brain = build_basketball_brain_section(diff, self.pack, report_confidence="Medium")
        self.assertEqual(brain["model"], BRAIN_MODEL_ID)
        self.assertEqual(brain["explanations"], [])

    def test_changed_top3_report_includes_brain_explanations(self) -> None:
        scenario = {
            "scenario_id": "haliburton-at-2",
            "year": 2020,
            "mode": "top3",
            "selections": [
                {"pick_number": 1, "player_id": "anthony-edwards"},
                {"pick_number": 2, "player_id": "tyrese-haliburton"},
                {"pick_number": 3, "player_id": "lamelo-ball"},
            ],
        }
        envelope = build_timeline_report_from_scenario(scenario)
        self.assertTrue(envelope["ok"], envelope.get("validation"))
        report = envelope["report"]
        ok, errors = validate_timeline_report(report)
        self.assertTrue(ok, errors)
        brain = report["basketball_brain"]
        self.assertEqual(brain["model"], BRAIN_MODEL_ID)
        self.assertEqual(len(brain["explanations"]), 1)
        expl = brain["explanations"][0]
        self.assertEqual(expl["team_id"], "golden-state-warriors")
        self.assertEqual(expl["alt_player_id"], "tyrese-haliburton")
        self.assertEqual(expl["trust_label"], TRUST_LABEL)
        self.assertIn(expl["confidence"], {"Medium", "Low"})
        self.assertNotEqual(expl["confidence"], "High")
        # Impact cards carry a compact copy for the swing-card UI.
        cards = report["standings_delta"]["impact_cards"]
        self.assertTrue(cards)
        self.assertIn("basketball_brain", cards[0])
        self.assertTrue(cards[0]["basketball_brain"]["fit_summary"])
        # Franchise blurbs also receive brain fields.
        blurbs = report["franchise_impact"]
        self.assertTrue(blurbs)
        self.assertTrue(blurbs[0].get("fit_summary"))

    def test_fallback_archetype_and_environment_do_not_crash(self) -> None:
        arch = player_archetype(self.pack, "not-a-player")
        env = team_environment(self.pack, "not-a-team")
        self.assertTrue(arch.get("fallback"))
        self.assertTrue(env.get("fallback"))


if __name__ == "__main__":
    unittest.main()
