"""
Scenario Engine v2 — the precomputed Top 3 scenario cache.

The cache is the only thing the offline export reads, so these tests care about
two questions: is the cache complete and stably keyed, and does what it stores
still match what the live Python model produces today?
"""

from __future__ import annotations

import itertools
import json
import sys
import unittest
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[2]
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

from logic.redraft2020 import build_timeline_report_from_scenario, load_data_pack  # noqa: E402
from logic.redraft2020.mock_report import sanitize_source_status  # noqa: E402
from logic.redraft2020.report_schema import REQUIRED_TOP_LEVEL  # noqa: E402
from logic.redraft2020.scenario_cache import (  # noqa: E402
    CACHE_VERSION,
    ENCODING_NAME,
    SCENARIO_KEY_FORMAT,
    board_player_ids,
    build_envelope,
    decode_document,
    default_cache_path,
    dumps_cache,
    encode_documents,
    envelope_for,
    expected_scenario_count,
    iter_scenarios,
    load_scenario_cache,
    parse_scenario_key,
    scenario_index,
    scenario_key,
    scenario_request,
    selections_for,
)

EXPECTED_SCENARIOS = 2730  # 15 * 14 * 13

BASELINE = ("anthony-edwards", "james-wiseman", "lamelo-ball")

# Hand-picked smoke scenarios: the real board, the shipped UI presets, a swap
# that moves value across conferences, and the two ends of the cache ordering.
SMOKE_SCENARIOS = (
    BASELINE,
    # Famous forks pinned inside Interesting Scenarios
    ("lamelo-ball", "anthony-edwards", "james-wiseman"),
    ("anthony-edwards", "lamelo-ball", "james-wiseman"),
    ("desmond-bane", "tyrese-haliburton", "tyrese-maxey"),
    # Extra coverage across the board
    ("lamelo-ball", "tyrese-haliburton", "desmond-bane"),
    ("tyrese-maxey", "anthony-edwards", "onyeka-okongwu"),
    ("desmond-bane", "tyrese-maxey", "cole-anthony"),
)

# Sections the dashboard renders, and the ones most likely to drift silently.
PARITY_SECTIONS = (
    "material_change",
    "confidence",
    "summary",
    "what_changed",
    "paths_added",
    "paths_forgone",
    "butterfly_effects",
    "franchise_impact",
    "standings_delta",
    "league_fallout",
    "displacement",
    "appendix",
    "methodology",
)


class ScenarioKeyTest(unittest.TestCase):
    def test_key_uses_the_documented_format(self) -> None:
        self.assertEqual(
            SCENARIO_KEY_FORMAT, "p1=<player_id>|p2=<player_id>|p3=<player_id>"
        )
        self.assertEqual(
            scenario_key(BASELINE),
            "p1=anthony-edwards|p2=james-wiseman|p3=lamelo-ball",
        )

    def test_key_round_trips(self) -> None:
        for combo in SMOKE_SCENARIOS:
            self.assertEqual(parse_scenario_key(scenario_key(combo)), list(combo))

    def test_key_encodes_pick_order_not_just_membership(self) -> None:
        self.assertNotEqual(
            scenario_key(("lamelo-ball", "anthony-edwards", "james-wiseman")),
            scenario_key(("anthony-edwards", "lamelo-ball", "james-wiseman")),
        )

    def test_key_rejects_wrong_arity_and_malformed_input(self) -> None:
        with self.assertRaises(ValueError):
            scenario_key(("lamelo-ball", "desmond-bane"))
        for bad in ("p1=a|p2=b", "p1=a|p2=b|p4=c", "p1=a|p2=b|p3=", "nonsense"):
            with self.assertRaises(ValueError, msg=bad):
                parse_scenario_key(bad)

    def test_selections_map_players_onto_editable_picks(self) -> None:
        self.assertEqual(
            selections_for(BASELINE),
            [
                {"pick_number": 1, "player_id": "anthony-edwards"},
                {"pick_number": 2, "player_id": "james-wiseman"},
                {"pick_number": 3, "player_id": "lamelo-ball"},
            ],
        )


class InternCodecTest(unittest.TestCase):
    """The wire format has a JavaScript twin, so it has to be exactly lossless."""

    def test_round_trips_nested_documents(self) -> None:
        documents = [
            {"a": [1, 2, {"b": None}], "c": "text"},
            {"a": [1, 2, {"b": None}], "c": "other"},
            [[], {}, "", 0, False],
        ]
        encoding = encode_documents(documents)
        for position, document in enumerate(documents):
            self.assertEqual(
                decode_document(encoding, encoding["roots"][position]), document
            )

    def test_scalar_types_are_not_conflated(self) -> None:
        documents = [[True, 1, 1.0, False, 0, None, "1"]]
        encoding = encode_documents(documents)
        decoded = decode_document(encoding, encoding["roots"][0])
        self.assertEqual(decoded, documents[0])
        self.assertIs(decoded[0], True)
        self.assertIsInstance(decoded[1], int)
        self.assertIsInstance(decoded[2], float)
        self.assertIsNone(decoded[5])

    def test_repeated_structure_is_stored_once(self) -> None:
        shared = {"deep": {"rows": [{"x": 1}, {"x": 2}]}}
        one = encode_documents([shared])
        many = encode_documents([shared] * 50)
        self.assertEqual(len(many["nodes"]), len(one["nodes"]))
        self.assertEqual(len(set(many["roots"])), 1)

    def test_decoded_documents_are_independent_copies(self) -> None:
        encoding = encode_documents([{"rows": [{"x": 1}]}] * 2)
        first = decode_document(encoding, encoding["roots"][0])
        first["rows"][0]["x"] = 99
        second = decode_document(encoding, encoding["roots"][1])
        self.assertEqual(second["rows"][0]["x"], 1)

    def test_encoding_is_deterministic(self) -> None:
        documents = [{"a": [1, {"b": "c"}]}, {"a": [1, {"b": "d"}]}]
        self.assertEqual(
            dumps_cache(encode_documents(documents)),
            dumps_cache(encode_documents(documents)),
        )


class ScenarioEnumerationTest(unittest.TestCase):
    def test_board_is_the_curated_fifteen_in_draft_order(self) -> None:
        pack = load_data_pack()
        board = board_player_ids(pack)
        self.assertEqual(len(board), 15)
        self.assertEqual(set(board), pack.curated_player_ids)
        self.assertEqual(board[:3], list(BASELINE))

    def test_expected_scenario_count_is_ordered_without_duplicates(self) -> None:
        self.assertEqual(expected_scenario_count(15), EXPECTED_SCENARIOS)
        self.assertEqual(
            len(list(iter_scenarios(board_player_ids(load_data_pack())))),
            EXPECTED_SCENARIOS,
        )


class ScenarioCacheFileTest(unittest.TestCase):
    """Structural guarantees over the generated cache on disk."""

    @classmethod
    def setUpClass(cls) -> None:
        cls.path = default_cache_path()
        if not cls.path.exists():
            raise AssertionError(
                f"Required release artifact missing: {cls.path}. "
                "Run: python3 tools/build_scenario_cache.py"
            )
        cls.cache = load_scenario_cache()
        cls.keys = cls.cache["scenario_keys"]
        cls.meta = cls.cache["meta"]

    def test_cache_holds_exactly_2730_scenarios(self) -> None:
        self.assertEqual(len(self.keys), EXPECTED_SCENARIOS)
        self.assertEqual(self.meta["scenario_count"], EXPECTED_SCENARIOS)
        self.assertEqual(len(self.cache["encoding"]["roots"]), EXPECTED_SCENARIOS)

    def test_scenario_keys_are_unique(self) -> None:
        self.assertEqual(len(set(self.keys)), EXPECTED_SCENARIOS)

    def test_every_scenario_has_three_distinct_curated_picks(self) -> None:
        board = set(self.meta["player_ids"])
        for key in self.keys:
            picks = parse_scenario_key(key)
            self.assertEqual(len(picks), 3, key)
            self.assertEqual(len(set(picks)), 3, f"duplicate player in {key}")
            self.assertTrue(set(picks) <= board, f"off-board player in {key}")

    def test_scenario_keys_are_stable(self) -> None:
        """Ordering and key format are a contract — the export indexes by them."""
        rebuilt = [
            scenario_key(combo) for combo in itertools.permutations(self.meta["player_ids"], 3)
        ]
        self.assertEqual(self.keys, rebuilt)
        self.assertEqual(self.keys[0], "p1=anthony-edwards|p2=james-wiseman|p3=lamelo-ball")
        self.assertEqual(self.keys[-1], "p1=desmond-bane|p2=tyrese-maxey|p3=cole-anthony")

    def test_baseline_reality_scenario_exists(self) -> None:
        pack = load_data_pack()
        reality = tuple(pack.reality(pick)["player_id"] for pick in (1, 2, 3))
        self.assertEqual(reality, BASELINE)
        self.assertEqual(self.meta["baseline_scenario_key"], scenario_key(BASELINE))
        self.assertIn(scenario_key(BASELINE), set(self.keys))

        envelope = envelope_for(self.cache, BASELINE)
        self.assertTrue(envelope["ok"])
        self.assertFalse(envelope["report"]["material_change"])
        self.assertIn(
            "Alternate Top 3 matches real life exactly"
            " — draft diff will show no changes.",
            envelope["validation"]["warnings"],
        )

    def test_representative_smoke_scenarios_exist(self) -> None:
        present = set(self.keys)
        for combo in SMOKE_SCENARIOS:
            self.assertIn(scenario_key(combo), present, combo)

    def test_metadata_describes_the_cache(self) -> None:
        self.assertEqual(self.cache["cache_version"], CACHE_VERSION)
        self.assertEqual(self.meta["encoding"], ENCODING_NAME)
        self.assertEqual(self.cache["encoding"]["name"], ENCODING_NAME)
        self.assertEqual(self.meta["mode"], "top3")
        self.assertEqual(self.meta["year"], 2020)
        self.assertEqual(self.meta["editable_picks"], [1, 2, 3])
        self.assertEqual(self.meta["player_count"], 15)
        self.assertEqual(self.meta["scenario_key_format"], SCENARIO_KEY_FORMAT)
        self.assertEqual(self.meta["generator"], "deterministic_mock_v1")
        self.assertTrue(self.meta["notes"])

    def test_cache_file_is_in_canonical_form(self) -> None:
        """
        The file on disk is exactly what `dumps_cache` writes, so the export can
        embed its text verbatim and stay the same document. Whether the *content*
        is stale is covered by CachedVersusLivePythonTest (sampled) and by
        `tools/build_scenario_cache.py --check` (all 2,730).
        """
        self.assertEqual(
            self.path.read_text(encoding="utf-8"), dumps_cache(self.cache)
        )

    def test_cache_carries_no_source_urls(self) -> None:
        self.assertNotIn("http://", self.path.read_text(encoding="utf-8"))
        self.assertNotIn("https://", self.path.read_text(encoding="utf-8"))

    def test_every_cached_envelope_decodes_into_a_usable_report(self) -> None:
        encoding = self.cache["encoding"]
        required = set(REQUIRED_TOP_LEVEL)
        for key, root in zip(self.keys, encoding["roots"]):
            envelope = decode_document(encoding, root)
            self.assertTrue(envelope["ok"], key)
            self.assertEqual(envelope["generator"], "deterministic_mock_v1", key)
            report = envelope["report"]
            self.assertTrue(required <= set(report), key)
            self.assertEqual(report["scenario_id"], key)
            self.assertIsInstance(report["material_change"], bool)
            self.assertEqual(envelope["validation"]["errors"], [])


class CachedVersusLivePythonTest(unittest.TestCase):
    """The cache must not drift from the model that generated it."""

    @classmethod
    def setUpClass(cls) -> None:
        path = default_cache_path()
        if not path.exists():
            raise AssertionError(
                f"Required release artifact missing: {path}. "
                "Run: python3 tools/build_scenario_cache.py"
            )
        cls.cache = load_scenario_cache()
        cls.index = scenario_index(cls.cache)

    def _cached(self, combo) -> dict:
        return decode_document(self.cache["encoding"], self.index[scenario_key(combo)])

    def test_cached_baseline_report_matches_live_generation(self) -> None:
        cached = self._cached(BASELINE)
        live = build_envelope(BASELINE)
        for section in PARITY_SECTIONS:
            self.assertEqual(cached["report"][section], live["report"][section], section)
        self.assertEqual(cached, live)

    def test_cached_smoke_reports_match_live_generation(self) -> None:
        for combo in SMOKE_SCENARIOS:
            cached = self._cached(combo)
            live = build_envelope(combo)
            for section in PARITY_SECTIONS:
                self.assertEqual(
                    cached["report"][section],
                    live["report"][section],
                    f"{scenario_key(combo)} :: {section}",
                )
            self.assertEqual(
                cached["report"]["league_fallout"]["key_metrics"],
                live["report"]["league_fallout"]["key_metrics"],
            )
            self.assertEqual(
                cached["report"]["league_fallout"]["value_removed_elsewhere"],
                live["report"]["league_fallout"]["value_removed_elsewhere"],
            )
            self.assertEqual(
                cached["report"]["league_fallout"]["conference_fallout"],
                live["report"]["league_fallout"]["conference_fallout"],
            )
            self.assertEqual(
                cached["report"]["standings_delta"]["impact_cards"],
                live["report"]["standings_delta"]["impact_cards"],
            )
            self.assertEqual(
                cached["validation"]["warnings"], live["validation"]["warnings"]
            )
            self.assertEqual(cached, live)

    def test_cache_matches_what_the_local_app_would_serve(self) -> None:
        """
        The local server still generates reports on demand. Its output and the
        cached output must agree on everything the dashboard renders; the cache
        only additionally strips source URLs and names the scenario by its key.
        """
        for combo in SMOKE_SCENARIOS[:4]:
            served = build_timeline_report_from_scenario(
                {"scenario_id": "ui-top3", "selections": selections_for(combo)}
            )
            cached = self._cached(combo)
            self.assertTrue(served["ok"])
            for section in PARITY_SECTIONS:
                self.assertEqual(
                    cached["report"][section],
                    served["report"][section],
                    f"{scenario_key(combo)} :: {section}",
                )
            self.assertEqual(
                cached["report"]["source_status"],
                sanitize_source_status(served["report"]["source_status"]),
            )
            self.assertEqual(cached["report"]["scenario_id"], scenario_key(combo))
            self.assertEqual(served["report"]["scenario_id"], "ui-top3")

    def test_cache_build_input_is_the_normal_scenario_shape(self) -> None:
        request = scenario_request(BASELINE)
        self.assertEqual(request["mode"], "top3")
        self.assertEqual(request["year"], 2020)
        self.assertEqual(request["scenario_id"], scenario_key(BASELINE))
        self.assertEqual(request["selections"], selections_for(BASELINE))

    def test_cached_reports_never_ship_source_urls(self) -> None:
        for combo in SMOKE_SCENARIOS:
            sources = self._cached(combo)["report"]["source_status"]["factual_sources"]
            self.assertTrue(sources)
            for row in sources:
                self.assertNotIn("url", row, combo)
            self.assertNotIn("http", json.dumps(self._cached(combo)))


if __name__ == "__main__":
    unittest.main()
