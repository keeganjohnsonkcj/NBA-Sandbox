"""
Offline export audit as a test.

Rebuilds the shareable HTML from current source and asserts it is genuinely
offline, genuinely single-file, and genuinely a reader of the Python-generated
scenario cache rather than a second implementation of the model.
"""

from __future__ import annotations

import json
import re
import sys
import unittest
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[2]
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))
EXPORT_DIR = REPO_ROOT / "app" / "export"
if str(EXPORT_DIR) not in sys.path:
    sys.path.insert(0, str(EXPORT_DIR))

from build_demo_html import CACHE_PATH, OUT, inline_json, inline_script  # noqa: E402
from build_demo_html import main as build_export  # noqa: E402
from logic.redraft2020.scenario_cache import (  # noqa: E402
    build_envelope,
    load_scenario_cache,
    scenario_key,
)
from logic.redraft2020.scenario_landscape import (  # noqa: E402
    INSIGHT_ORDER,
    load_scenario_landscape,
)
from tools.audit_export import (  # noqa: E402
    BANNED_JS_MODEL_SYMBOLS,
    audit,
    extract_cache,
    extract_landscape,
)

STATIC = REPO_ROOT / "app" / "static"

SMOKE_SCENARIOS = (
    ("anthony-edwards", "james-wiseman", "lamelo-ball"),
    ("lamelo-ball", "anthony-edwards", "james-wiseman"),
    ("tyrese-haliburton", "desmond-bane", "tyrese-maxey"),
    ("desmond-bane", "tyrese-maxey", "cole-anthony"),
)


class ExportBuildTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        build_export()
        cls.html = OUT.read_text(encoding="utf-8")

    def test_audit_passes(self) -> None:
        self.assertEqual(audit(OUT), [])

    def test_export_reuses_the_real_ui_instead_of_a_second_copy(self) -> None:
        """The export must inline app.js/app.css, not a drifting duplicate."""
        for name in ("app.js", "demo-engine.js"):
            source = inline_script((STATIC / name).read_text(encoding="utf-8"))
            self.assertIn(source.strip(), self.html, f"{name} was not inlined verbatim")
        css_probe = "\n".join(
            (STATIC / "app.css").read_text(encoding="utf-8").splitlines()[:20]
        )
        self.assertIn(css_probe, self.html)

    def test_export_never_loads_the_local_api_adapter(self) -> None:
        self.assertNotIn('src="/api-adapter.js"', self.html)
        self.assertNotIn("/api/bootstrap", self.html)
        self.assertNotIn("/api/report", self.html)

    def test_export_has_no_network_dependency(self) -> None:
        for probe in (
            "fetch(",
            "XMLHttpRequest",
            "new WebSocket",
            "navigator.sendBeacon",
            "EventSource(",
            "http://",
            "https://",
            "<script src=",
            "<link href=",
        ):
            self.assertNotIn(probe, self.html, probe)

    def test_export_installs_its_own_adapter_before_the_ui(self) -> None:
        engine_at = self.html.index("window.REDRAFT_ADAPTER = {")
        ui_at = self.html.index("const adapter = window.REDRAFT_ADAPTER;")
        self.assertLess(engine_at, ui_at)

    def test_dashboard_shell_ids_exist_for_the_shared_renderer(self) -> None:
        for element_id in (
            "metaLine",
            "packWarnText",
            "editablePicks",
            "readonlyPicks",
            "generateBtn",
            "resetBtn",
            "chaosBtn",
            "chaosHint",
            "shareBtn",
            "shareStatus",
            "reportHeading",
            "reportPanel",
            "reportRoot",
            "materialBadge",
            "editPicksBtn",
            "staleReportBanner",
            "noChangeCallout",
            "warningsPanel",
            "assumptionsPanel",
            "interestingScenariosPanel",
            "featuredGroup",
            "featuredRoot",
            "landscapeGroup",
            "landscapeRoot",
        ):
            self.assertIn(f'id="{element_id}"', self.html, element_id)
        self.assertIn('class="report-header-actions"', self.html)
        self.assertIn('class="ghost-btn"', self.html)
        self.assertIn("Picks changed — this report no longer matches the editor.", self.html)


class EmbeddedCacheTest(unittest.TestCase):
    """The export ships the generated cache, unmodified and complete."""

    @classmethod
    def setUpClass(cls) -> None:
        build_export()
        cls.html = OUT.read_text(encoding="utf-8")
        cls.embedded = extract_cache(cls.html)

    def test_embedded_cache_is_the_generated_file(self) -> None:
        self.assertEqual(self.embedded, load_scenario_cache())

    def test_embedded_cache_holds_every_scenario(self) -> None:
        self.assertEqual(len(self.embedded["scenario_keys"]), 2730)
        self.assertEqual(self.embedded["meta"]["scenario_count"], 2730)

    def test_export_no_longer_embeds_the_model_input_pack(self) -> None:
        """DEMO_PACK existed only to feed the JavaScript model. It should be gone."""
        self.assertNotIn("const DEMO_PACK", self.html)
        self.assertIn("const DEMO_SCENARIO_CACHE", self.html)
        self.assertIn("const DEMO_SCENARIO_LANDSCAPE", self.html)

    def test_embedded_landscape_matches_generated_file(self) -> None:
        embedded = extract_landscape(self.html)
        self.assertEqual(embedded, load_scenario_landscape())
        self.assertEqual(
            [row["id"] for row in embedded["insights"]], list(INSIGHT_ORDER)
        )

    def test_bootstrap_still_travels_for_the_editor(self) -> None:
        match = re.search(r"^const DEMO_BOOTSTRAP = (\{.*\});$", self.html, re.MULTILINE)
        self.assertIsNotNone(match)
        bootstrap = json.loads(match.group(1))
        self.assertEqual(len(bootstrap["curated_board"]), 15)
        self.assertEqual(len(bootstrap["editable_picks"]), 3)
        self.assertTrue(bootstrap["readonly_picks"])
        self.assertEqual(
            [row["id"] for row in bootstrap["scenario_landscape"]["insights"]],
            list(INSIGHT_ORDER),
        )
        for row in bootstrap["source_status"].get("factual_sources") or []:
            self.assertNotIn("url", row)


class NoDuplicatedModelMathTest(unittest.TestCase):
    """Scenario Engine v2's point: Python owns the model, JavaScript reads a cache."""

    ENGINE = (STATIC / "demo-engine.js").read_text(encoding="utf-8")

    def test_engine_declares_itself_a_cache_adapter(self) -> None:
        self.assertIn("DEMO_SCENARIO_CACHE", self.ENGINE)
        self.assertIn("window.REDRAFT_ADAPTER", self.ENGINE)

    def test_engine_no_longer_reimplements_the_python_model(self) -> None:
        for symbol in BANNED_JS_MODEL_SYMBOLS:
            self.assertNotIn(symbol, self.ENGINE, symbol)
        for symbol in (
            "SEASON_CURVE",
            "ROOKIE_IMPACT_CURVE",
            "FALLBACK_TIER_PEAK",
            "MAX_SEASON_DELTA",
            "archetypeTier",
            "peakWinImpact",
            "annotateRow",
            "clipWords",
        ):
            self.assertNotIn(symbol, self.ENGINE, symbol)

    def test_engine_stays_small_enough_to_read_in_one_sitting(self) -> None:
        """A cache adapter that grows back past ~220 lines is growing a model."""
        self.assertLess(len(self.ENGINE.splitlines()), 220)

    def test_engine_does_not_rank_landscape_insights(self) -> None:
        for symbol in (
            "chaos_score",
            "buildScenarioLandscape",
            "scoreLandscape",
            "most_chaotic_top3",
        ):
            self.assertNotIn(symbol, self.ENGINE, symbol)

    def test_engine_still_owns_client_side_validation(self) -> None:
        self.assertIn("Duplicate player", self.ENGINE)
        self.assertIn("must be filled", self.ENGINE)
        self.assertIn("not on the curated 2020 board", self.ENGINE)


class InlineScriptGuardTest(unittest.TestCase):
    def test_closing_script_tags_cannot_break_out_of_the_inline_block(self) -> None:
        escaped = inline_script('const s = "</script>";')
        self.assertNotIn("</script", escaped)
        self.assertIn("<\\/script", escaped)

    def test_generated_cache_survives_inline_escaping(self) -> None:
        raw = CACHE_PATH.read_text(encoding="utf-8")
        self.assertEqual(json.loads(inline_json(inline_script(raw))), json.loads(raw))

    def test_line_separators_cannot_break_the_inline_json_literal(self) -> None:
        """JSON allows raw U+2028/U+2029; a JavaScript literal does not."""
        raw = json.dumps({"prose": "before\u2028after\u2029end"}, ensure_ascii=False)
        escaped = inline_json(raw)
        self.assertNotIn("\u2028", escaped)
        self.assertNotIn("\u2029", escaped)
        self.assertEqual(json.loads(escaped), json.loads(raw))


class ExportRuntimeParityTest(unittest.TestCase):
    """End-to-end: the exported file, run in node, must return Python's envelope."""

    @classmethod
    def setUpClass(cls) -> None:
        import shutil

        cls.node = shutil.which("node")
        if not cls.node:
            raise unittest.SkipTest("node not available")
        build_export()
        cls.html = OUT.read_text(encoding="utf-8")
        cls.results = cls._run_export(
            [
                [
                    {"pick_number": index + 1, "player_id": player_id}
                    for index, player_id in enumerate(combo)
                ]
                for combo in SMOKE_SCENARIOS
            ]
            + [
                # duplicate player — must be rejected client-side
                [
                    {"pick_number": 1, "player_id": "lamelo-ball"},
                    {"pick_number": 2, "player_id": "lamelo-ball"},
                    {"pick_number": 3, "player_id": "desmond-bane"},
                ],
                # off-board player
                [
                    {"pick_number": 1, "player_id": "not-a-player"},
                    {"pick_number": 2, "player_id": "james-wiseman"},
                    {"pick_number": 3, "player_id": "lamelo-ball"},
                ],
            ]
        )

    @classmethod
    def _run_export(cls, cases: list) -> list:
        import subprocess
        import tempfile

        boot = re.search(r"^const DEMO_BOOTSTRAP = (\{.*\});$", cls.html, re.MULTILINE)
        cache = re.search(
            r"^const DEMO_SCENARIO_CACHE = (\{.*\});$", cls.html, re.MULTILINE
        )
        if not boot or not cache:
            raise AssertionError("export is missing its embedded data literals")
        engine = (STATIC / "demo-engine.js").read_text(encoding="utf-8")
        script = (
            "global.window = global;\n"
            f"const DEMO_BOOTSTRAP = {boot.group(1)};\n"
            f"const DEMO_SCENARIO_CACHE = {cache.group(1)};\n"
            f"{engine}\n"
            f"const cases = {json.dumps(cases)};\n"
            "(async () => {\n"
            "  const out = [];\n"
            "  for (const sels of cases) {\n"
            "    out.push(await window.REDRAFT_ADAPTER.requestReport(sels));\n"
            "  }\n"
            "  console.log(JSON.stringify(out));\n"
            "})().catch((err) => { console.error(err); process.exit(1); });\n"
        )
        with tempfile.NamedTemporaryFile("w", suffix=".js", delete=False) as handle:
            handle.write(script)
            path = handle.name
        result = subprocess.run(
            [cls.node, path], capture_output=True, text=True, check=False
        )
        if result.returncode != 0:
            raise AssertionError(result.stderr)
        line = [ln for ln in result.stdout.splitlines() if ln.startswith("[")][-1]
        return json.loads(line)

    def test_export_returns_the_cached_python_envelope_verbatim(self) -> None:
        for combo, envelope in zip(SMOKE_SCENARIOS, self.results):
            live = build_envelope(combo)
            report = envelope["report"]
            for section in (
                "material_change",
                "summary",
                "standings_delta",
                "league_fallout",
                "displacement",
                "appendix",
            ):
                self.assertEqual(
                    report[section], live["report"][section], f"{combo} :: {section}"
                )
            self.assertEqual(
                report["league_fallout"]["value_removed_elsewhere"],
                live["report"]["league_fallout"]["value_removed_elsewhere"],
            )
            self.assertEqual(
                envelope["validation"]["warnings"], live["validation"]["warnings"]
            )
            self.assertEqual(report["scenario_id"], scenario_key(combo))
            self.assertEqual(envelope, live, scenario_key(combo))

    def test_export_rejects_duplicate_players_client_side(self) -> None:
        envelope = self.results[len(SMOKE_SCENARIOS)]
        self.assertFalse(envelope["ok"])
        self.assertIsNone(envelope["report"])
        self.assertEqual(
            envelope["validation"]["errors"],
            ["Duplicate player 'lamelo-ball' on picks 1 and 2."],
        )

    def test_export_rejects_players_off_the_curated_board(self) -> None:
        envelope = self.results[len(SMOKE_SCENARIOS) + 1]
        self.assertFalse(envelope["ok"])
        self.assertEqual(
            envelope["validation"]["errors"],
            ["Player 'not-a-player' on pick 1 is not on the curated 2020 board."],
        )


class ResultsPageFormatTest(unittest.TestCase):
    """Simplify Results v2 — verdict first, then evidence in the shared renderer."""

    @classmethod
    def setUpClass(cls) -> None:
        cls.app_js = (STATIC / "app.js").read_text(encoding="utf-8")
        cls.app_css = (STATIC / "app.css").read_text(encoding="utf-8")
        build_export()
        cls.html = OUT.read_text(encoding="utf-8")

    def test_renderer_exposes_dossier_section_builders(self) -> None:
        for symbol in (
            "renderDossierHeader",
            "renderDossierNav",
            "dossierNavItems",
            "bindDossierNav",
            "renderRewriteBoard",
            "renderFiveYearTimeline",
            "renderWhyItHappened",
            "renderLeagueFalloutSection",
            "renderRippleEffects",
            "renderTeamDossiers",
            "renderTrustAndDetail",
            "basketballReason",
            "renderBrainFitBlock",
            "brainByTeam",
            "movementCueClass",
            "renderRewriteBoardFallback",
        ):
            self.assertIn(f"function {symbol}", self.app_js, symbol)

    def test_dossier_order_is_story_then_detail(self) -> None:
        order = [
            "renderDossierNav(report)",
            "renderDossierHeader(report)",
            "renderMostFascinatingScenario(report)",
            "renderRewriteBoard(report)",
            "renderFiveYearTimeline(report)",
            "renderTeamDossiers(report)",
            "renderWhyItHappened(report)",
            "renderConferenceFallout(report, falloutSeason)",
            "renderRippleEffects(report)",
            "renderTrustAndDetail(report)",
        ]
        # Positions inside renderReport's template, not function definitions.
        report_fn = self.app_js.index("function renderReport(report")
        report_body = self.app_js[report_fn : report_fn + 2500]
        positions = [report_body.index(marker) for marker in order]
        self.assertEqual(positions, sorted(positions))

    def test_dossier_scan_nav_anchors_and_sticky_styles(self) -> None:
        for anchor in (
            'id="dossier-rewrite"',
            'id="dossier-verdict"',
            'id="dossier-timeline"',
            'id="dossier-teams"',
            'id="dossier-why"',
            'id="dossier-conference"',
            'id="dossier-ripple"',
            'id="dossier-trust"',
        ):
            self.assertIn(anchor, self.app_js, anchor)
        self.assertIn("Mobile Dossier Scan Pass", self.app_js)
        self.assertIn("Simplify Results v2", self.app_js)
        self.assertIn(".dossier-nav", self.app_css)
        self.assertIn(".timeline-beats", self.app_css)
        self.assertIn(".why-grid", self.app_css)
        self.assertIn("position: sticky", self.app_css)
        self.assertIn("scroll-margin-top", self.app_css)

    def test_trust_labels_and_honesty_copy_are_present(self) -> None:
        text = self.app_js
        lowered = text.lower()
        for phrase in (
            "Source-backed fact",
            "Reviewed static input",
            "Internal model assumption",
            "Fallout estimate",
            "Directional heuristic overlay",
            "plausible simulated timeline",
            "Real-world path no longer exists here",
            "Basketball Brain",
            "Value pulled from reality",
            "Why it mattered",
            "Value removed",
            "Reality vs Rewrite",
            "Your Timeline",
            "Real 2020 Board",
            "does not cascade the rest of the draft",
            "Historical dependency:",
            "Modeled fallout:",
        ):
            self.assertIn(phrase, text, phrase)
        for banned in (
            "full alternate draft",
            "shadow draft",
            "new lottery",
            "re-simulated draft",
            "projected draft order",
        ):
            self.assertNotIn(banned, lowered, banned)
        for banned in (
            "true simulator",
            "would definitely",
            "title odds",
            "possession-by-possession",
            "full roster physics",
        ):
            self.assertNotIn(banned, lowered, banned)

    def test_simplify_results_keeps_honesty_without_echo(self) -> None:
        """Simplify Results v2: verdict first; split trust signals; no verdict chip strip."""
        self.assertIn("Simplify Results v2", self.app_js)
        self.assertIn("function trustChip", self.app_js)
        self.assertIn("function cardCaveat", self.app_js)
        self.assertIn("Report confidence:", self.app_js)
        self.assertIn("Directional heuristic overlay", self.app_js)
        self.assertNotIn("verdict-trust", self.app_js)
        self.assertIn(".brain-head", self.app_css)
        # Long disclaimer sentences should not blanket every card footer.
        self.assertEqual(
            self.app_js.count("Fallout estimate inside this transparent model."),
            0,
        )
        self.assertEqual(
            self.app_js.count(
                "Pick/team identities are source-backed facts. Fit scores, win deltas, and displacement"
            ),
            0,
        )
        # Full honesty still lives in the Trust section.
        self.assertIn(
            "judgments are internal model assumptions inside a fallout estimate within this model.",
            self.app_js,
        )
        self.assertIn("Quiet by design", self.app_js)

    def test_export_shell_and_renderer_keep_dossier_markers(self) -> None:
        self.assertIn("Your 2020–25 rewrite", self.html)
        self.assertIn("Alternate timeline", self.html)
        self.assertIn("interestingScenariosPanel", self.html)
        self.assertIn("Interesting Scenarios", self.html)
        self.assertIn("Famous forks", self.html)
        self.assertIn("landscapeGroup", self.html)
        self.assertIn("function renderFeaturedForks", self.html)
        self.assertIn("function renderMostFascinatingScenario", self.html)
        self.assertIn("function renderDossierHeader", self.html)
        self.assertIn("function renderDossierNav", self.html)
        self.assertIn("function renderFiveYearTimeline", self.html)
        self.assertIn("function renderWhyItHappened", self.html)
        self.assertIn("function renderRippleEffects", self.html)
        self.assertIn("Run this Top 3", self.html)
        self.assertIn("Load &amp; run timeline", self.html)
        self.assertIn('id="dossier-verdict"', self.html)
        self.assertIn('id="dossier-fascinating"', self.html)
        self.assertIn('id="dossier-timeline"', self.html)
        self.assertIn("dossier-nav-chip", self.html)
        self.assertIn("timeline-arc-summary", self.html)
        self.assertIn("What if Minnesota took Ball?", self.html)

    def test_featured_forks_and_timeline_story_helpers(self) -> None:
        for symbol in (
            "renderFeaturedForks",
            "loadFeaturedFork",
            "featuredForkList",
            "renderMostFascinatingScenario",
            "mostFascinatingScenario",
            "seasonBeatProse",
            "timelineArcSummary",
            "hydrateFromLocation",
            "onChaos",
            "onShare",
            "chooseChaosScenarioKey",
            "compactTokenFromPlayerIds",
            "writeScenarioUrl",
        ):
            self.assertIn(f"function {symbol}", self.app_js, symbol)
        self.assertIn("featured-card", self.app_js)
        self.assertIn("interestingScenariosPanel", self.app_js)
        self.assertIn("SCENARIO_QUERY_PARAM", self.app_js)
        self.assertIn(".featured-grid", self.app_css)
        self.assertIn(".interesting-scenarios", self.app_css)
        self.assertIn(".fascinating-scenario", self.app_css)
        self.assertIn(".share-control", self.app_css)
        self.assertIn(".visually-hidden", self.app_css)
        # Closed <details> must hide non-summary children (Chromium flex-summary leak).
        self.assertIn(
            ".quiet-details:not([open]) > *:not(summary)",
            self.app_css,
        )
        self.assertIn(".timeline-arc-summary", self.app_css)
        self.assertIn("Rookie year", self.app_js)

    def test_js_still_does_not_own_model_or_landscape_math(self) -> None:
        for symbol in BANNED_JS_MODEL_SYMBOLS:
            self.assertNotIn(symbol, self.app_js, symbol)
        for symbol in ("buildScenarioLandscape", "chaos_score", "scoreLandscape"):
            self.assertNotIn(symbol, self.app_js, symbol)


if __name__ == "__main__":
    unittest.main()
