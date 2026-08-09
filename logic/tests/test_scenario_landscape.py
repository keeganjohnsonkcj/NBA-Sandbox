"""
Scenario Landscape v1 — rankings over the precomputed Top 3 scenario cache.

These tests assert shape, cache key validity, determinism, and check-mode
staleness. They do not invent a second model.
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

from logic.redraft2020.data_pack import load_data_pack  # noqa: E402
from logic.redraft2020.report_schema import CONFIDENCE_BANDS  # noqa: E402
from logic.redraft2020.scenario_cache import (  # noqa: E402
    default_cache_path,
    load_scenario_cache,
    parse_scenario_key,
)
from logic.redraft2020.scenario_landscape import (  # noqa: E402
    INSIGHT_ORDER,
    LANDSCAPE_VERSION,
    build_scenario_landscape,
    default_landscape_path,
    dumps_landscape,
    load_scenario_landscape,
)
from tools.build_scenario_landscape import main as build_landscape  # noqa: E402

CACHE_PATH = default_cache_path()
LANDSCAPE_PATH = default_landscape_path()


class ScenarioLandscapeShapeTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        if not CACHE_PATH.exists():
            raise AssertionError(
                f"Required release artifact missing: {CACHE_PATH}. "
                "Run: python3 tools/build_scenario_cache.py"
            )
        cls.cache = load_scenario_cache()
        cls.landscape = build_scenario_landscape(cache=cls.cache)
        cls.pack = load_data_pack()
        cls.board = set(cls.pack.curated_players)

    def test_top_level_shape(self) -> None:
        self.assertEqual(self.landscape["landscape_version"], LANDSCAPE_VERSION)
        self.assertIn("meta", self.landscape)
        self.assertIn("insights", self.landscape)
        meta = self.landscape["meta"]
        self.assertEqual(meta["mode"], "top3")
        self.assertEqual(meta["year"], 2020)
        self.assertEqual(meta["scenario_count"], 2730)
        self.assertEqual(meta["insight_count"], len(INSIGHT_ORDER))
        self.assertEqual(meta["insight_ids"], list(INSIGHT_ORDER))
        self.assertTrue(meta["notes"])

    def test_includes_all_expected_insight_ids(self) -> None:
        ids = [row["id"] for row in self.landscape["insights"]]
        self.assertEqual(ids, list(INSIGHT_ORDER))

    def test_references_valid_scenario_keys(self) -> None:
        cache_keys = set(self.cache["scenario_keys"])
        for insight in self.landscape["insights"]:
            self.assertIn(insight["scenario_key"], cache_keys)
            parse_scenario_key(insight["scenario_key"])

    def test_pick_rows_match_curated_board_and_key(self) -> None:
        for insight in self.landscape["insights"]:
            player_ids = parse_scenario_key(insight["scenario_key"])
            picks = insight["picks"]
            self.assertEqual(len(picks), 3)
            for pick, player_id in zip(picks, player_ids):
                self.assertEqual(pick["player_id"], player_id)
                self.assertIn(player_id, self.board)
                self.assertEqual(
                    pick["player_name"], self.pack.curated_players[player_id]["name"]
                )
                self.assertEqual(pick["pick_number"] in (1, 2, 3), True)
                self.assertTrue(pick["team_id"])
                self.assertTrue(pick["team_name"])

    def test_confidence_stays_inside_report_bands(self) -> None:
        for insight in self.landscape["insights"]:
            self.assertIn(insight["confidence"], CONFIDENCE_BANDS)
            self.assertNotEqual(insight["confidence"], "High")

    def test_insight_cards_carry_honesty_fields(self) -> None:
        for insight in self.landscape["insights"]:
            self.assertTrue(insight["label"])
            self.assertTrue(insight["card_title"])
            self.assertTrue(insight["summary"])
            self.assertTrue(insight["metric_explanation"])
            self.assertTrue(insight["honesty_note"])
            self.assertIn("value", insight["metric"])
            lowered = (
                insight["summary"] + insight["metric_explanation"] + insight["honesty_note"]
            ).lower()
            for banned in (
                "guaranteed",
                "title odds",
                "would definitely",
                "prediction engine",
                "true simulator",
            ):
                self.assertNotIn(banned, lowered)

    def test_output_is_deterministic(self) -> None:
        again = build_scenario_landscape(cache=self.cache)
        self.assertEqual(dumps_landscape(again), dumps_landscape(self.landscape))
        self.assertEqual(again, self.landscape)

    def test_no_network_or_runtime_api_assumptions(self) -> None:
        payload = dumps_landscape(self.landscape)
        for probe in ("http://", "https://", "fetch(", "nba_api", "sportsipy"):
            self.assertNotIn(probe, payload)


class ScenarioLandscapeCheckModeTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        if not CACHE_PATH.exists():
            raise AssertionError(
                f"Required release artifact missing: {CACHE_PATH}. "
                "Run: python3 tools/build_scenario_cache.py"
            )

    def test_check_mode_passes_for_current_file(self) -> None:
        self.assertEqual(build_landscape(["--quiet"]), 0)
        self.assertEqual(build_landscape(["--check", "--quiet"]), 0)
        on_disk = load_scenario_landscape()
        rebuilt = build_scenario_landscape(cache=load_scenario_cache())
        self.assertEqual(on_disk, rebuilt)

    def test_check_mode_detects_stale_output(self) -> None:
        current = LANDSCAPE_PATH.read_text(encoding="utf-8")
        try:
            stale = json.loads(current)
            stale["meta"]["insight_count"] = -1
            LANDSCAPE_PATH.write_text(
                json.dumps(stale, separators=(",", ":"), ensure_ascii=False),
                encoding="utf-8",
            )
            self.assertEqual(build_landscape(["--check", "--quiet"]), 1)
        finally:
            LANDSCAPE_PATH.write_text(current, encoding="utf-8")

    def test_check_mode_detects_missing_file(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            missing = Path(tmp) / "scenario-landscape.json"
            code = build_landscape(
                ["--check", "--quiet", "--out", str(missing), "--cache", str(CACHE_PATH)]
            )
            self.assertEqual(code, 1)


if __name__ == "__main__":
    unittest.main()
