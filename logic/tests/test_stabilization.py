"""
Stabilization-pass regression coverage.

Proves:
  - rookie curve explanation fields match the win-delta formula
  - standings trust fails closed for early / unknown seasons
  - trust copy does not describe all standings as reviewed or actual
  - contradictory winner/loser framing cannot be produced
  - missing/stale offline artifacts fail release checks
  - local and offline report paths stay consistent on smoke scenarios
  - generated cache/export carry corrected trust language
"""

from __future__ import annotations

import json
import sys
import tempfile
import unittest
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[2]
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

from logic.redraft2020 import (  # noqa: E402
    build_timeline_report_from_scenario,
    knowledge,
    load_data_pack,
)
from logic.redraft2020.assumptions import get_assumption_manifesto  # noqa: E402
from logic.redraft2020.pipeline import build_draft_diff_from_scenario  # noqa: E402
from logic.redraft2020.report_schema import validate_timeline_report  # noqa: E402
from logic.redraft2020.scenario_cache import (  # noqa: E402
    build_envelope,
    default_cache_path,
    envelope_for,
    load_scenario_cache,
    scenario_key,
)
from logic.redraft2020.win_delta import (  # noqa: E402
    BASELINE_TRUST_SOURCE_BACKED,
    BASELINE_TRUST_UNVERIFIED,
    FINAL_HORIZON_SEASON,
    ROOKIE_SEASON,
    SEASON_CURVE,
    STANDINGS_SEASONS,
    build_actual_standings_reference,
    compute_team_season_deltas,
    estimate_peak_impact,
    standings_baseline_trust,
)
from tools.build_scenario_cache import main as build_cache  # noqa: E402
from tools.build_scenario_landscape import main as build_landscape  # noqa: E402

EARLY_SEASONS = ("2020-21", "2021-22", "2022-23", "2023-24")
FINAL_SEASON = "2024-25"

BALL_TO_MIN = {
    "scenario_id": "stabilization-ball-to-min",
    "mode": "top3",
    "year": 2020,
    "selections": [
        {"pick_number": 1, "player_id": "lamelo-ball"},
        {"pick_number": 2, "player_id": "anthony-edwards"},
        {"pick_number": 3, "player_id": "james-wiseman"},
    ],
}

PW_AT_ONE = {
    "scenario_id": "stabilization-pw-at-one",
    "mode": "top3",
    "year": 2020,
    "selections": [
        {"pick_number": 1, "player_id": "patrick-williams"},
        {"pick_number": 2, "player_id": "anthony-edwards"},
        {"pick_number": 3, "player_id": "lamelo-ball"},
    ],
}

OVERCLAIM_SNIPPETS = (
    "baseline draft/standings facts are reviewed static inputs",
    "Actual vs adjusted",
    "Sources back baseline historical facts only",
    "Standings fallout uses seasons 2020-21 through 2024-25 from the shared standings library",
    "Baseline draft and standings facts are reviewed static inputs",
)


class RookieCurveTransparencyTest(unittest.TestCase):
    def test_asymmetric_rookie_components_match_formula_without_legacy_curve(self) -> None:
        pack = load_data_pack()
        # Explicit readiness labels from the impact model (not via a shared helper chain).
        impact = pack.player_impact
        # Explicit labels from impact-model.json (curve table: low→0.25, high→0.55).
        self.assertEqual(impact["patrick-williams"]["rookie_year_impact"], "low")
        self.assertEqual(impact["anthony-edwards"]["rookie_year_impact"], "high")

        diff = build_draft_diff_from_scenario(PW_AT_ONE)
        deltas = compute_team_season_deltas(diff, pack)
        minn = next(d for d in deltas if d["team_id"] == "minnesota-timberwolves")
        rookie = next(r for r in minn["by_season"] if r["season_id"] == ROOKIE_SEASON)
        components = rookie["components"]

        self.assertEqual(components["alt_season_curve"], 0.25)
        self.assertEqual(components["real_season_curve"], 0.55)
        self.assertNotIn("season_curve", components)

        gain = estimate_peak_impact(pack, "patrick-williams", "minnesota-timberwolves")
        loss = estimate_peak_impact(pack, "anthony-edwards", "minnesota-timberwolves")
        expected = int(round(gain * 0.25 - loss * 0.55))
        self.assertEqual(rookie["win_delta"], expected)

    def test_equal_curve_rookie_still_omits_legacy_season_curve(self) -> None:
        """LaMelo and Edwards share readiness high→0.55 — representation must stay unambiguous."""
        pack = load_data_pack()
        self.assertEqual(pack.player_impact["lamelo-ball"]["rookie_year_impact"], "high")
        self.assertEqual(
            pack.player_impact["anthony-edwards"]["rookie_year_impact"], "high"
        )
        diff = build_draft_diff_from_scenario(BALL_TO_MIN)
        deltas = compute_team_season_deltas(diff, pack)
        minn = next(d for d in deltas if d["team_id"] == "minnesota-timberwolves")
        rookie = next(r for r in minn["by_season"] if r["season_id"] == ROOKIE_SEASON)
        components = rookie["components"]
        self.assertEqual(components["alt_season_curve"], 0.55)
        self.assertEqual(components["real_season_curve"], 0.55)
        self.assertNotIn("season_curve", components)
        gain = estimate_peak_impact(pack, "lamelo-ball", "minnesota-timberwolves")
        loss = estimate_peak_impact(pack, "anthony-edwards", "minnesota-timberwolves")
        expected = int(round(gain * 0.55 - loss * 0.55))
        self.assertEqual(rookie["win_delta"], expected)

    def test_later_seasons_repeat_shared_multiplier_on_both_sides(self) -> None:
        pack = load_data_pack()
        diff = build_draft_diff_from_scenario(PW_AT_ONE)
        deltas = compute_team_season_deltas(diff, pack)
        minn = next(d for d in deltas if d["team_id"] == "minnesota-timberwolves")
        later = next(r for r in minn["by_season"] if r["season_id"] == "2022-23")
        components = later["components"]
        self.assertEqual(components["alt_season_curve"], 1.0)
        self.assertEqual(components["real_season_curve"], 1.0)
        self.assertEqual(SEASON_CURVE["2022-23"], 1.0)
        self.assertNotIn("season_curve", components)


class StandingsTrustFailClosedTest(unittest.TestCase):
    def test_early_seasons_cannot_become_source_backed_via_bad_flag(self) -> None:
        for season in EARLY_SEASONS:
            self.assertEqual(
                standings_baseline_trust(season, "baseline-source-backed"),
                BASELINE_TRUST_UNVERIFIED,
                season,
            )

    def test_unknown_season_and_empty_status_fail_closed(self) -> None:
        self.assertEqual(
            standings_baseline_trust("1999-00", "baseline-source-backed"),
            BASELINE_TRUST_UNVERIFIED,
        )
        self.assertEqual(
            standings_baseline_trust(FINAL_SEASON, ""),
            BASELINE_TRUST_UNVERIFIED,
        )
        self.assertEqual(
            standings_baseline_trust(FINAL_SEASON, "pending-hand-verification"),
            BASELINE_TRUST_UNVERIFIED,
        )
        self.assertEqual(
            standings_baseline_trust(FINAL_SEASON, None),
            BASELINE_TRUST_UNVERIFIED,
        )

    def test_final_season_remains_source_backed_with_approved_status(self) -> None:
        self.assertEqual(FINAL_SEASON, FINAL_HORIZON_SEASON)
        self.assertEqual(
            standings_baseline_trust(FINAL_SEASON, "baseline-source-backed"),
            BASELINE_TRUST_SOURCE_BACKED,
        )
        pack = load_data_pack()
        self.assertEqual(
            pack.standings_for(FINAL_SEASON).get("verification_status"),
            "baseline-source-backed",
        )
        ref = build_actual_standings_reference(pack)
        self.assertTrue(ref[FINAL_SEASON]["verified"])
        self.assertEqual(ref[FINAL_SEASON]["baseline_trust"], BASELINE_TRUST_SOURCE_BACKED)
        for season in EARLY_SEASONS:
            self.assertFalse(ref[season]["verified"], season)
            self.assertEqual(ref[season]["baseline_trust"], BASELINE_TRUST_UNVERIFIED)


class TrustCopyLanguageTest(unittest.TestCase):
    def test_validation_warning_distinguishes_early_and_final_standings(self) -> None:
        envelope = build_timeline_report_from_scenario(BALL_TO_MIN)
        warnings = " ".join(envelope["validation"]["warnings"])
        self.assertIn("2024–25 standings are reviewed static inputs", warnings)
        self.assertIn(
            "2020–21 through 2023–24 standings are unverified provisional baselines",
            warnings,
        )
        self.assertNotIn(
            "baseline draft/standings facts are reviewed static inputs", warnings
        )

    def test_assumption_manifesto_distinguishes_baselines(self) -> None:
        manifesto = get_assumption_manifesto()
        statements = list(manifesto.get("statements") or [])
        if not statements:
            statements = [row["statement"] for row in manifesto.get("items") or []]
        joined = " ".join(statements)
        self.assertTrue(
            any("unverified provisional baselines" in s for s in statements)
        )
        self.assertTrue(any("source-backed baseline" in s for s in statements))
        self.assertTrue(any("modeled outputs" in s for s in statements))
        self.assertNotIn("shared standings library", joined)
        self.assertNotIn("keep actual win totals", joined)

    def test_model_disclaimer_distinguishes_baselines(self) -> None:
        registry = json.loads(
            (REPO_ROOT / "data/sources/verification-notes.json").read_text(
                encoding="utf-8"
            )
        )
        disclaimer = registry["model_disclaimer"]
        self.assertIn("2024–25 standings baseline", disclaimer)
        self.assertIn(
            "2020–21 through 2023–24 standings are unverified provisional baselines",
            disclaimer,
        )
        self.assertIn("modeled outputs", disclaimer)
        self.assertNotIn("Sources back baseline historical facts only", disclaimer)

        envelope = build_timeline_report_from_scenario(BALL_TO_MIN)
        served = envelope["report"]["source_status"]["model_disclaimer"]
        self.assertEqual(served, disclaimer)

    def test_ui_and_export_readme_avoid_actual_vs_adjusted_overclaim(self) -> None:
        app_js = (REPO_ROOT / "app/static/app.js").read_text(encoding="utf-8")
        self.assertIn("Baseline vs modeled adjustment where seats moved", app_js)
        self.assertIn(
            "Baseline vs modeled adjustment, season by season", app_js
        )
        self.assertNotIn("Actual vs adjusted", app_js)

        export_readme = (REPO_ROOT / "app/export/README.md").read_text(encoding="utf-8")
        self.assertIn("2024–25** standings are reviewed static inputs", export_readme)
        self.assertIn("2020–21 through 2023–24**", export_readme)
        self.assertIn("unverified provisional baselines", export_readme)
        self.assertNotIn(
            "Baseline draft and standings facts are reviewed static inputs",
            export_readme,
        )

    def test_report_trust_fields_keep_distinct_season_labels(self) -> None:
        envelope = build_timeline_report_from_scenario(BALL_TO_MIN)
        ref = envelope["report"]["standings_delta"]["actual_standings_reference"]
        for season in EARLY_SEASONS:
            self.assertEqual(ref[season]["baseline_label"], "Unverified provisional baseline")
            self.assertFalse(ref[season]["verified"])
        self.assertEqual(ref[FINAL_SEASON]["baseline_label"], "Source-backed baseline")
        self.assertTrue(ref[FINAL_SEASON]["verified"])


class PathsVersusFalloutLanguageTest(unittest.TestCase):
    def test_report_uses_paths_fields_not_legacy_winners_losers(self) -> None:
        envelope = build_timeline_report_from_scenario(BALL_TO_MIN)
        report = envelope["report"]
        self.assertTrue(envelope["ok"], envelope["validation"]["errors"])
        self.assertNotIn("winners", report)
        self.assertNotIn("losers", report)
        self.assertTrue(report["paths_added"])
        self.assertTrue(report["paths_forgone"])

    def test_charlotte_is_not_framed_as_a_modeled_winner(self) -> None:
        envelope = build_timeline_report_from_scenario(BALL_TO_MIN)
        report = envelope["report"]
        loser = report["league_fallout"]["biggest_loser"]
        self.assertEqual(loser["team_id"], "charlotte-hornets")

        paths_blob = " ".join(b["text"].lower() for b in report["paths_added"])
        self.assertIn("charlotte hornets add james wiseman", paths_blob)
        self.assertIn("board-path change, not a modeled franchise win", paths_blob)

        for bullet in report["paths_added"] + report["paths_forgone"]:
            lowered = bullet["text"].lower()
            self.assertNotRegex(lowered, r"\bbiggest winner\b")
            self.assertNotRegex(lowered, r"\bbiggest loser\b")
            self.assertNotRegex(lowered, r"\balternate winners\b")
            self.assertNotRegex(lowered, r"\balternate losers\b")

    def test_validator_rejects_legacy_winners_key(self) -> None:
        envelope = build_timeline_report_from_scenario(BALL_TO_MIN)
        report = dict(envelope["report"])
        report["winners"] = report["paths_added"]
        ok, errors = validate_timeline_report(report)
        self.assertFalse(ok)
        self.assertTrue(any("winners is removed" in e for e in errors))


class OfflineArtifactGateTest(unittest.TestCase):
    def test_cache_check_fails_when_artifact_missing(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            missing = Path(tmp) / "top3-scenario-cache.json"
            code = build_cache(["--check", "--quiet", "--out", str(missing)])
            self.assertEqual(code, 1)

    def test_landscape_check_fails_when_artifact_missing(self) -> None:
        self.assertTrue(
            default_cache_path().exists(),
            "scenario cache must exist for landscape missing-file check",
        )
        with tempfile.TemporaryDirectory() as tmp:
            missing = Path(tmp) / "scenario-landscape.json"
            code = build_landscape(
                [
                    "--check",
                    "--quiet",
                    "--out",
                    str(missing),
                    "--cache",
                    str(default_cache_path()),
                ]
            )
            self.assertEqual(code, 1)

    def test_cache_and_landscape_exist_for_release_contract(self) -> None:
        cache_path = default_cache_path()
        landscape_path = REPO_ROOT / "data/generated/redraft2020/scenario-landscape.json"
        self.assertTrue(cache_path.exists(), f"missing {cache_path}")
        self.assertTrue(landscape_path.exists(), f"missing {landscape_path}")


class GeneratedArtifactTrustLanguageTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cache_path = default_cache_path()
        export_path = REPO_ROOT / "app/export/redraft-lab-2020-demo.html"
        dist_path = REPO_ROOT / "dist/index.html"
        if not cache_path.exists():
            raise AssertionError(
                f"Required release artifact missing: {cache_path}. "
                "Run: python3 tools/build_scenario_cache.py"
            )
        if not export_path.exists():
            raise AssertionError(
                f"Required export missing: {export_path}. "
                "Run: python3 tools/quality_gate.py"
            )
        cls.cache = load_scenario_cache()
        cls.export_html = export_path.read_text(encoding="utf-8", errors="replace")
        cls.dist_html = dist_path.read_text(encoding="utf-8", errors="replace")

    def test_cached_report_has_corrected_disclaimer_and_no_legacy_keys(self) -> None:
        env = envelope_for(
            self.cache, ("lamelo-ball", "anthony-edwards", "james-wiseman")
        )
        report = env["report"]
        self.assertNotIn("winners", report)
        self.assertNotIn("losers", report)
        disclaimer = report["source_status"]["model_disclaimer"]
        self.assertIn("unverified provisional baselines", disclaimer)
        self.assertIn("2024–25 standings baseline", disclaimer)
        self.assertNotIn("Sources back baseline historical facts only", disclaimer)
        ref = report["standings_delta"]["actual_standings_reference"]
        for season in EARLY_SEASONS:
            self.assertFalse(ref[season]["verified"], season)
        self.assertTrue(ref[FINAL_SEASON]["verified"])

        # Equal-curve and asymmetric components in cache never carry season_curve.
        for team in report["standings_delta"]["affected_team_win_deltas"]:
            for row in team["by_season"]:
                self.assertIn("alt_season_curve", row["components"])
                self.assertIn("real_season_curve", row["components"])
                self.assertNotIn("season_curve", row["components"])

    def test_export_and_dist_contain_trust_language_and_omit_overclaims(self) -> None:
        for label, html in (("export", self.export_html), ("dist", self.dist_html)):
            self.assertIn("Unverified provisional", html, label)
            self.assertIn("Baseline vs modeled adjustment", html, label)
            self.assertIn("paths_added", html, label)
            self.assertNotIn('"winners":', html, label)
            self.assertNotIn('"losers":', html, label)
            for snippet in OVERCLAIM_SNIPPETS:
                self.assertNotIn(snippet, html, f"{label}: {snippet}")


class LocalOfflineParitySmokeTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        path = default_cache_path()
        if not path.exists():
            raise AssertionError(
                f"Required release artifact missing: {path}. "
                "Run: python3 tools/build_scenario_cache.py"
            )
        cls.cache = load_scenario_cache()

    def test_cached_envelope_matches_live_for_ball_to_minnesota(self) -> None:
        combo = ("lamelo-ball", "anthony-edwards", "james-wiseman")
        cached = envelope_for(self.cache, combo)
        live = build_envelope(combo)
        self.assertEqual(cached["ok"], live["ok"])
        for section in (
            "paths_added",
            "paths_forgone",
            "league_fallout",
            "standings_delta",
            "what_changed",
            "source_status",
        ):
            self.assertEqual(
                cached["report"][section],
                live["report"][section],
                section,
            )
        self.assertEqual(scenario_key(combo), cached["report"]["scenario_id"])


if __name__ == "__main__":
    unittest.main()
