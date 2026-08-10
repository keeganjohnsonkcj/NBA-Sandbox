"""Tests for the static knowledge layer accessors and its offline boundary."""

from __future__ import annotations

import sys
import unittest
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[2]
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

from logic.redraft2020 import knowledge, load_data_pack

TOP3_TEAMS = ("minnesota-timberwolves", "golden-state-warriors", "charlotte-hornets")
SCORE_AXES = ("creation", "shooting", "defense", "identity")


class KnowledgeLayerTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.pack = load_data_pack()

    def test_every_curated_player_has_an_impact_model_row(self) -> None:
        missing = [
            pid
            for pid in self.pack.curated_players
            if pid not in self.pack.player_impact
        ]
        self.assertEqual(missing, [], f"impact-model.json is missing {missing}")

    def test_impact_rows_carry_the_required_model_fields(self) -> None:
        required = (
            "impact_tier",
            "rookie_year_impact",
            "five_year_outcome_tier",
            "second_contract_status",
            "current_league_value_status",
            "scores",
            "franchise_identity_value",
            "peak_win_impact",
            "why_this_mattered",
        )
        for pid, row in self.pack.player_impact.items():
            for key in required:
                self.assertIn(key, row, f"{pid} missing {key}")
            for axis in SCORE_AXES:
                self.assertIn(axis, row["scores"], f"{pid} missing score {axis}")
                self.assertTrue(0 <= int(row["scores"][axis]) <= 10)
            self.assertFalse(
                row.get("verified"),
                f"{pid} claims verified=true; model opinions must stay unverified",
            )
            self.assertTrue(row.get("sources"), f"{pid} has no citation list")

    def test_missing_player_falls_back_instead_of_crashing(self) -> None:
        model = knowledge.player_model(self.pack, "not-a-real-player")
        self.assertTrue(model["fallback"])
        self.assertEqual(model["five_year_outcome_tier"], "unmodeled")
        self.assertEqual(knowledge.peak_win_impact(self.pack, "not-a-real-player"), 2)

    def test_peak_win_impact_is_clamped(self) -> None:
        for pid in self.pack.curated_players:
            self.assertTrue(0 <= knowledge.peak_win_impact(self.pack, pid) <= 8)

    def test_rookie_curve_reflects_rookie_year_impact(self) -> None:
        high = knowledge.ROOKIE_IMPACT_CURVE["high"]
        low = knowledge.ROOKIE_IMPACT_CURVE["low"]
        self.assertGreater(high, low)
        for pid, row in self.pack.player_impact.items():
            expected = knowledge.ROOKIE_IMPACT_CURVE.get(
                row["rookie_year_impact"], knowledge.DEFAULT_ROOKIE_CURVE
            )
            self.assertEqual(knowledge.rookie_curve(self.pack, pid), expected, pid)

    def test_skill_swing_is_symmetric(self) -> None:
        forward = knowledge.largest_skill_swing(
            self.pack, "lamelo-ball", "james-wiseman"
        )
        backward = knowledge.largest_skill_swing(
            self.pack, "james-wiseman", "lamelo-ball"
        )
        self.assertEqual(forward["axis"], backward["axis"])
        self.assertEqual(forward["delta"], -backward["delta"])

    def test_fit_tags_are_derived_from_scores(self) -> None:
        tags = knowledge.player_fit_tags(self.pack, "lamelo-ball")
        self.assertIn("on-ball-creation", tags)
        self.assertNotIn("low-usage-finishing", tags)

    def test_fit_score_stays_in_range_and_explains_itself(self) -> None:
        for team_id in TOP3_TEAMS:
            for pid in self.pack.curated_players:
                fit = knowledge.fit_score(self.pack, pid, team_id)
                self.assertTrue(-2 <= fit["bonus"] <= 2)
                self.assertTrue(fit["has_team_row"], team_id)
                for tag in fit["matched_wants"]:
                    self.assertIn(tag, fit["player_tags"])

    def test_every_top3_team_has_fit_and_timeline_rows(self) -> None:
        for team_id in TOP3_TEAMS:
            fit = knowledge.team_fit(self.pack, team_id)
            self.assertFalse(fit.get("fallback"), team_id)
            self.assertTrue(fit["wants"], team_id)
            timeline = knowledge.team_timeline(self.pack, team_id)
            self.assertFalse(timeline.get("fallback"), team_id)
            self.assertTrue(timeline["window_2020"])
            self.assertTrue(timeline["window_2025"])

    def test_thresholds_exist_for_every_horizon_season(self) -> None:
        for season in self.pack.standings_meta.get("horizon_seasons") or []:
            for conf in ("east", "west"):
                row = knowledge.season_thresholds(self.pack, season, conf)
                self.assertIsNotNone(row["playoff_line"], f"{season} {conf}")
                self.assertGreaterEqual(
                    row["home_court_line"], row["playoff_line"], f"{season} {conf}"
                )
                self.assertGreaterEqual(
                    row["playoff_line"], row["play_in_line"], f"{season} {conf}"
                )

    def test_thresholds_match_the_actual_standings_they_describe(self) -> None:
        """Threshold lines are derived, so they must equal the real win totals."""
        for season in self.pack.standings_meta.get("horizon_seasons") or []:
            doc = self.pack.standings_for(season)
            for conf in ("east", "west"):
                rows = {r["seed"]: r["wins"] for r in doc["conferences"][conf]}
                line = knowledge.season_thresholds(self.pack, season, conf)
                self.assertEqual(line["home_court_line"], rows[4], f"{season} {conf}")
                self.assertEqual(line["playoff_line"], rows[6], f"{season} {conf}")
                self.assertEqual(line["play_in_line"], rows[10], f"{season} {conf}")

    def test_seed_bands_cover_the_whole_conference(self) -> None:
        expected = (
            ["home"] * 4 + ["playoff"] * 2 + ["playin"] * 4 + ["lottery"] * 5
        )
        self.assertEqual(
            [knowledge.seed_band(seed) for seed in range(1, 16)], expected
        )

    def test_band_definitions_are_published_for_the_ui(self) -> None:
        bands = knowledge.band_definitions(self.pack)
        self.assertEqual(
            [b["key"] for b in bands], ["home", "playoff", "playin", "lottery"]
        )

    def test_draft_consensus_names_winners_and_losers(self) -> None:
        retro = knowledge.draft_consensus(self.pack)["five_year_retrospective"]
        self.assertTrue(retro["biggest_value_winners"])
        self.assertTrue(retro["biggest_value_losers"])
        note = knowledge.consensus_value_note(self.pack, "tyrese-haliburton")
        self.assertTrue(note.startswith("Class value winner"))

    def test_knowledge_status_reports_loaded_rows(self) -> None:
        status = knowledge.knowledge_status(self.pack)
        self.assertEqual(status["model"], knowledge.KNOWLEDGE_MODEL_ID)
        self.assertGreater(status["player_impact_rows"], 0)
        self.assertGreater(status["team_fit_rows"], 0)
        self.assertTrue(status["has_draft_consensus"])
        self.assertTrue(status["all_model_inputs_unverified"])


class OfflineBoundaryTest(unittest.TestCase):
    """nba_api / sportsipy are collection helpers, never runtime dependencies."""

    RUNTIME_DIRS = (REPO_ROOT / "logic", REPO_ROOT / "app")
    BANNED = ("nba_api", "sportsipy", "requests", "urllib.request", "openai", "anthropic")

    def test_runtime_code_never_imports_a_network_or_llm_client(self) -> None:
        offenders = []
        for base in self.RUNTIME_DIRS:
            for path in base.rglob("*.py"):
                text = path.read_text(encoding="utf-8")
                for line in text.splitlines():
                    stripped = line.strip()
                    if not stripped.startswith(("import ", "from ")):
                        continue
                    if any(bad in stripped for bad in self.BANNED):
                        offenders.append(f"{path.relative_to(REPO_ROOT)}: {stripped}")
        self.assertEqual(offenders, [])

    def test_collectors_live_outside_the_runtime_tree(self) -> None:
        collectors = REPO_ROOT / "tools" / "collectors"
        self.assertTrue((collectors / "nba_api_starter.py").exists())
        self.assertTrue((collectors / "sportsipy_starter.py").exists())
        self.assertFalse((REPO_ROOT / "nba_api_starter.py").exists())
        self.assertFalse((REPO_ROOT / "sportsipy_starter.py").exists())

    def test_source_policy_records_style_versus_factual_sources(self) -> None:
        pack = load_data_pack()
        status = pack.source_status
        style = status.get("style_inspiration") or {}
        self.assertEqual(style.get("name"), "Grantland")
        self.assertIn("not a source", style.get("note", "").lower())

        factual = status.get("factual_sources") or []
        names = " ".join(str(row.get("name", "")) for row in factual).lower()
        for expected in ("ringer", "espn", "yahoo", "nba.com", "basketball-reference", "realgm"):
            self.assertIn(expected, names)
        self.assertNotIn("grantland", names)

        policy = status.get("content_policy") or {}
        for key in ("storage_rule", "runtime_rule", "collection_rule"):
            self.assertTrue(policy.get(key), f"content_policy.{key} is empty")
        self.assertIn("never store", policy["storage_rule"].lower())
        self.assertIn("tools/collectors", policy["collection_rule"])


class SourceIntegrityTest(unittest.TestCase):
    """Knowledge Layer Pass v1 — fact vs assumption labeling stays honest."""

    MODEL_ASSUMPTION_PATHS = (
        "data/players/2020/impact-model.json",
        "data/teams/2020/fit-tags.json",
        "data/teams/timeline-context.json",
        "data/drafts/2020/consensus.json",
        "data/teams/2020/top3-context.json",
    )
    SOURCE_BACKED_PATHS = (
        "data/reality/2020/actual-draft.json",
        "data/drafts/2020/picks.json",
        "data/standings/2024-25.json",
        "data/teams/franchise-index.json",
    )
    UNVERIFIED_STANDINGS_PATHS = (
        "data/standings/2020-21.json",
        "data/standings/2021-22.json",
        "data/standings/2022-23.json",
        "data/standings/2023-24.json",
    )
    BANNED_AFFIRMATIVE = (
        "true simulator",
        "guaranteed",
        "would definitely",
        "title odds",
        "possession-by-possession",
        "full roster physics",
    )

    @classmethod
    def setUpClass(cls) -> None:
        cls.pack = load_data_pack()
        cls.status = cls.pack.source_status
        cls.datasets = cls.status.get("datasets") or {}

    def test_factual_source_ids_are_stable_and_unique(self) -> None:
        rows = self.status.get("factual_sources") or []
        ids = [row.get("id") for row in rows]
        self.assertTrue(ids)
        self.assertEqual(len(ids), len(set(ids)), "duplicate factual source ids")
        for row in rows:
            self.assertTrue(row.get("id"), "source missing id")
            self.assertTrue(row.get("name"), f"{row.get('id')} missing name")
            self.assertTrue(row.get("source_type"), f"{row.get('id')} missing source_type")

    def test_verification_policy_explains_true_and_false(self) -> None:
        policy = self.status.get("verification_policy") or {}
        for key in (
            "verified_true_means",
            "verified_false_means",
            "runtime_rule",
            "model_inputs_rule",
        ):
            self.assertTrue(policy.get(key), f"verification_policy.{key} empty")
        self.assertIn("local", policy["runtime_rule"].lower())
        self.assertIn("model", policy["model_inputs_rule"].lower())

    def test_source_backed_datasets_are_verified_with_source_ids(self) -> None:
        for path in self.SOURCE_BACKED_PATHS:
            row = self.datasets[path]
            self.assertTrue(row["verified"], path)
            self.assertEqual(row.get("input_kind"), "source_backed_fact", path)
            self.assertTrue(row.get("source_ids"), path)
            self.assertTrue(row.get("verified_fields"), path)
            self.assertTrue(row.get("note"), path)

    def test_early_standings_are_unverified_provisional_baselines(self) -> None:
        for path in self.UNVERIFIED_STANDINGS_PATHS:
            row = self.datasets[path]
            self.assertFalse(row["verified"], path)
            self.assertEqual(
                row.get("input_kind"), "unverified_provisional_baseline", path
            )
            self.assertIn("unverified provisional", (row.get("note") or "").lower())
            season = path.rsplit("/", 1)[-1].removesuffix(".json")
            doc = self.pack.standings_for(season)
            self.assertEqual(
                doc.get("verification_status"), "unverified-provisional-baseline", path
            )
            self.assertFalse(doc.get("verified", True), path)

    def test_thresholds_dataset_is_not_labeled_fully_source_backed(self) -> None:
        row = self.datasets["data/standings/thresholds.json"]
        self.assertFalse(row["verified"])
        self.assertEqual(row.get("input_kind"), "mixed_fact_and_assumption")

    def test_model_assumption_datasets_are_not_mislabeled_as_facts(self) -> None:
        for path in self.MODEL_ASSUMPTION_PATHS:
            row = self.datasets[path]
            self.assertFalse(row["verified"], path)
            self.assertEqual(row.get("input_kind"), "internal_model_assumption", path)
            self.assertTrue(row.get("model_fields"), path)

    def test_mixed_rows_stay_unverified_at_dataset_level(self) -> None:
        for path in (
            "data/players/2020/curated-board.json",
            "data/players/2020/displacement.json",
            "data/players/2020/historical-ripples.json",
        ):
            row = self.datasets[path]
            self.assertFalse(row["verified"], path)
            self.assertEqual(row.get("input_kind"), "mixed_fact_and_assumption", path)
            self.assertTrue(row.get("verified_fields"), path)
            self.assertTrue(row.get("model_fields"), path)

    def test_actual_draft_rows_are_verified_with_source_notes(self) -> None:
        picks = list(self.pack.reality_by_pick.values())
        self.assertEqual(len(picks), 14)
        for row in picks:
            self.assertTrue(row.get("verified"), row.get("pick_number"))
            notes = (row.get("source_notes") or "").lower()
            self.assertIn("source-backed", notes)
            self.assertTrue(
                "basketball-reference" in notes or "nba.com" in notes,
                row.get("pick_number"),
            )

    def test_impact_and_fit_rows_remain_unverified_model_inputs(self) -> None:
        for pid, row in self.pack.player_impact.items():
            self.assertFalse(row.get("verified"), pid)
        for team_id, row in self.pack.team_fit_tags.items():
            self.assertFalse(row.get("verified"), team_id)
        for row in self.pack.displacement.values():
            self.assertFalse(row.get("verified"), row.get("player_id"))

    def test_curated_board_keeps_fact_assumption_field_split(self) -> None:
        import json

        doc = json.loads(
            (REPO_ROOT / "data/players/2020/curated-board.json").read_text(
                encoding="utf-8"
            )
        )
        self.assertIn("name", doc.get("fact_fields") or [])
        self.assertIn("original_pick", doc.get("fact_fields") or [])
        self.assertIn("archetype_tags", doc.get("assumption_fields") or [])
        self.assertIn("pre_draft_profile", doc.get("assumption_fields") or [])
        for player in doc["players"]:
            self.assertFalse(player.get("verified"), player["player_id"])
            notes = player.get("source_notes") or ""
            self.assertIn("internal model assumption", notes.lower())

    def test_methodology_avoids_overconfident_language(self) -> None:
        from logic.redraft2020.mock_report import _build_methodology

        text = " ".join(
            f"{row['label']} {row['body']}".lower() for row in _build_methodology()
        )
        for banned in self.BANNED_AFFIRMATIVE:
            self.assertNotIn(banned, text)
        self.assertIn("not a", text)
        self.assertIn("prediction engine", text)  # only as a negated disclaimer
        for expected in (
            "directional heuristic",
            "internal model assumption",
            "fallout estimate",
        ):
            self.assertIn(expected, text)

    def test_source_confidence_warnings_still_surface_for_assumptions(self) -> None:
        from logic.redraft2020.report_generator import build_timeline_report_from_scenario

        envelope = build_timeline_report_from_scenario(
            {
                "scenario_id": "knowledge-integrity",
                "mode": "top3",
                "year": 2020,
                "selections": [
                    {"pick_number": 1, "player_id": "tyrese-haliburton"},
                    {"pick_number": 2, "player_id": "anthony-edwards"},
                    {"pick_number": 3, "player_id": "lamelo-ball"},
                ],
            }
        )
        self.assertTrue(envelope["ok"], envelope["validation"]["errors"])
        warnings = envelope["validation"]["warnings"]
        self.assertTrue(
            any("verified=false" in w or "model assumption" in w.lower() for w in warnings)
        )
        appendix = envelope["report"]["appendix"]
        assumption_blob = " ".join(appendix.get("assumptions") or []).lower()
        self.assertIn("internal model assumption", assumption_blob)


if __name__ == "__main__":
    unittest.main()
