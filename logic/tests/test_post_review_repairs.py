"""Focused regressions for the first post-review repair batch (E1/E2/E3/T1)."""

from __future__ import annotations

import json
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[2]
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

from logic.redraft2020.data_pack import load_data_pack
from logic.redraft2020.displacement import build_displacement_section
from logic.redraft2020.lead_story import build_lead_story, _clause_from_headline
from logic.redraft2020.league_fallout import build_league_fallout
from logic.redraft2020.pipeline import build_draft_diff_from_scenario
from logic.redraft2020.report_generator import build_timeline_report_from_scenario
from logic.redraft2020.win_delta import build_standings_delta_section

C32 = {
    "scenario_id": "repair-c32",
    "selections": [
        {"pick_number": 1, "player_id": "desmond-bane"},
        {"pick_number": 2, "player_id": "tyrese-haliburton"},
        {"pick_number": 3, "player_id": "tyrese-maxey"},
    ],
}
C15 = {
    "scenario_id": "repair-c15",
    "selections": [
        {"pick_number": 1, "player_id": "tyrese-maxey"},
        {"pick_number": 2, "player_id": "tyrese-haliburton"},
        {"pick_number": 3, "player_id": "desmond-bane"},
    ],
}
SOFT1 = {
    "scenario_id": "repair-soft1",
    "selections": [
        {"pick_number": 1, "player_id": "tyrese-haliburton"},
        {"pick_number": 2, "player_id": "tyrese-maxey"},
        {"pick_number": 3, "player_id": "lamelo-ball"},
    ],
}
SOFT2 = {
    "scenario_id": "repair-soft2",
    "selections": [
        {"pick_number": 1, "player_id": "tyrese-haliburton"},
        {"pick_number": 2, "player_id": "desmond-bane"},
        {"pick_number": 3, "player_id": "lamelo-ball"},
    ],
}
SOFT3 = {
    "scenario_id": "repair-soft3",
    "selections": [
        {"pick_number": 1, "player_id": "desmond-bane"},
        {"pick_number": 2, "player_id": "tyrese-maxey"},
        {"pick_number": 3, "player_id": "lamelo-ball"},
    ],
}
PARTIAL = {
    "scenario_id": "repair-partial",
    "selections": [
        {"pick_number": 1, "player_id": "anthony-edwards"},
        {"pick_number": 2, "player_id": "desmond-bane"},
        {"pick_number": 3, "player_id": "tyrese-maxey"},
    ],
}
HALI_WISEMAN_WILLIAMS = {
    "scenario_id": "repair-emdash",
    "selections": [
        {"pick_number": 1, "player_id": "tyrese-haliburton"},
        {"pick_number": 2, "player_id": "james-wiseman"},
        {"pick_number": 3, "player_id": "patrick-williams"},
    ],
}


def _story(scenario: dict):
    pack = load_data_pack()
    diff = build_draft_diff_from_scenario(scenario)
    standings = build_standings_delta_section(diff, pack)
    displacement = build_displacement_section(diff, pack)
    return pack, diff, standings, displacement, build_lead_story(
        diff, pack, standings, displacement
    )


class E1PartialCascadeSummaryTest(unittest.TestCase):
    def test_partial_board_names_movers_and_pick_slots(self) -> None:
        _, _, _, _, story = _story(PARTIAL)
        cascade = next(
            c
            for c in story["candidates"]
            if c.get("candidate_class") == "whole_board_cascade"
        )
        summary = cascade.get("summary") or ""
        self.assertIn("Bane at No. 2", summary)
        self.assertIn("Maxey at No. 3", summary)
        self.assertTrue(summary.startswith("Bane at No. 2 and Maxey at No. 3 land"))
        self.assertNotIn("The rewritten Top 3 lands together", summary)

    def test_full_three_pick_order_bit_unchanged(self) -> None:
        _, _, _, _, story = _story(C32)
        # Results Brain v2: Maxey organizational spine owns the hero; cascade
        # still carries the three-pick order bit in its own summary.
        cascade = next(
            c
            for c in story["candidates"]
            if c.get("candidate_class") == "whole_board_cascade"
        )
        summary = cascade.get("summary") or ""
        self.assertTrue(
            summary.startswith(
                "Bane goes first, Haliburton second, and Maxey third"
            ),
            msg=summary,
        )
        self.assertEqual(
            story["lead"].get("candidate_id"),
            "editorial-chain:maxey-philadelphia-lebron-2026",
        )


class E2EmDashCapitalizationTest(unittest.TestCase):
    def test_clause_helper_demotes_article_only(self) -> None:
        self.assertEqual(
            _clause_from_headline("The Haliburton-for-Sabonis trade disappears"),
            "the Haliburton-for-Sabonis trade disappears",
        )
        # Proper-noun openings stay intact.
        self.assertEqual(
            _clause_from_headline("Memphis never gets Desmond Bane beside its young core"),
            "Memphis never gets Desmond Bane beside its young core",
        )

    def test_loss_plus_ripple_headline_demotes_the_after_emdash(self) -> None:
        _, _, _, _, story = _story(HALI_WISEMAN_WILLIAMS)
        headlines = [c.get("headline") or "" for c in story["candidates"]]
        matched = [
            h
            for h in headlines
            if "replaces Anthony Edwards with Tyrese Haliburton —" in h
        ]
        self.assertTrue(matched, headlines)
        for h in matched:
            self.assertIn("— the Haliburton-for-Sabonis trade disappears", h)
            self.assertNotIn("— The Haliburton-for-Sabonis", h)


class E3CascadeQuickVerdictFramingTest(unittest.TestCase):
    def _result_line(self, scenario: dict):
        pack = load_data_pack()
        diff = build_draft_diff_from_scenario(scenario)
        standings = build_standings_delta_section(diff, pack)
        displacement = build_displacement_section(diff, pack)
        lf = build_league_fallout(diff, pack, standings, displacement)
        return lf.get("result_line") or "", lf

    def test_cascade_result_line_stays_on_surface(self) -> None:
        """Cascade framing remains inspectable; Maxey boards may hero a deeper spine."""
        for scenario in (C15, C32, SOFT1, SOFT2, SOFT3):
            result_line, lf = self._result_line(scenario)
            lead = (lf.get("lead_story") or {}).get("lead") or {}
            cands = (lf.get("lead_story") or {}).get("candidates") or []
            cascade = next(
                (
                    c
                    for c in cands
                    if str(c.get("candidate_id") or "").startswith("board-cascade:")
                ),
                None,
            )
            self.assertIsNotNone(cascade, msg=scenario["scenario_id"])
            self.assertTrue(
                (cascade.get("headline") or "").startswith(
                    ("Three picks erase", "This Top 3 erases")
                ),
                msg=scenario["scenario_id"],
            )
            # First summary sentence must survive pick-slot abbreviations (No. N).
            self.assertFalse(
                result_line.startswith(("Haliburton at No. Certainty", "Bane at No. Certainty")),
                msg=result_line,
            )
            self.assertNotIn("Certainty: certain", result_line)
            self.assertNotIn("gain +", result_line)
            self.assertNotIn("Warriors gain", result_line)
            # Spotlights still carry the drafting-team win result.
            winner = lf.get("biggest_winner") or {}
            self.assertTrue(winner.get("short_name") or winner.get("team_name"))
            self.assertIsNotNone(winner.get("peak_win_delta"))
            # Hero package declaration is outcome-first when present.
            hero = lead.get("hero_package") or {}
            if hero.get("declaration"):
                self.assertFalse(str(hero["declaration"]).strip().endswith("?"))


class E4SoftMarginStillWinsTest(unittest.TestCase):
    def test_deeper_spines_outrank_soft_margin_cascades(self) -> None:
        """Results Brain v2: dated spines beat cascades that used to soft-win.

        Soft-margin cascade preference remains covered by synthetic tests in
        test_whole_board_cascade.py; these calibration boards now prefer the
        deeper Maxey/Bane organizational candidates when present.
        """
        for scenario in (SOFT1, SOFT2, SOFT3):
            _, _, _, _, story = _story(scenario)
            lead = story["lead"]
            self.assertIn(
                lead.get("candidate_class"),
                {
                    "dated_editorial_projection",
                    "organizational_identity_chain",
                },
            )
            cands = story.get("candidates") or []
            cascade = next(
                c for c in cands if c.get("candidate_class") == "whole_board_cascade"
            )
            self.assertGreater(
                float(lead.get("total_score") or 0),
                float(cascade.get("total_score") or 0),
            )


class T1ResetWiringTest(unittest.TestCase):
    def test_app_js_reset_uses_generate_path(self) -> None:
        app_js = (REPO_ROOT / "app" / "static" / "app.js").read_text(encoding="utf-8")
        self.assertIn("async function onReset()", app_js)
        self.assertIn("await onGenerate()", app_js)
        self.assertIn('$("resetBtn").addEventListener("click", onReset)', app_js)
        self.assertIn("reportRequestSeq", app_js)
        self.assertIn("syncReportStaleState", app_js)
        self.assertIn("setPickControlsEnabled(false)", app_js)
        self.assertIn("Historical dependency:", app_js)
        self.assertIn("Modeled fallout:", app_js)
        self.assertIn("renderDossierHeader(report)", app_js)
        # Verdict leads; rewrite is evidence below.
        verdict_at = app_js.index("renderDossierHeader(report)")
        rewrite_at = app_js.index("renderRewriteBoard(report)")
        self.assertLess(verdict_at, rewrite_at)
        # Old clear-only reset path must not remain as the click handler.
        self.assertNotIn(
            '$("resetBtn").addEventListener("click", () => {\n    renderEditor(true);\n    clearReport();\n  })',
            app_js,
        )
        app_css = (REPO_ROOT / "app" / "static" / "app.css").read_text(encoding="utf-8")
        self.assertIn(".ghost-btn:focus-visible", app_css)
        export_builder = (
            REPO_ROOT / "app" / "export" / "build_demo_html.py"
        ).read_text(encoding="utf-8")
        self.assertIn('id="editPicksBtn"', export_builder)
        self.assertIn('id="staleReportBanner"', export_builder)

    def test_baseline_envelope_still_reality_holds(self) -> None:
        envelope = build_timeline_report_from_scenario(
            {
                "scenario_id": "repair-baseline",
                "selections": [
                    {"pick_number": 1, "player_id": "anthony-edwards"},
                    {"pick_number": 2, "player_id": "james-wiseman"},
                    {"pick_number": 3, "player_id": "lamelo-ball"},
                ],
            }
        )
        self.assertTrue(envelope["ok"])
        lf = envelope["report"]["league_fallout"]
        self.assertEqual(lf.get("headline"), "Reality holds")

    def test_reset_request_failure_clears_stale_report(self) -> None:
        """Behavioral: Reset + throwing requestReport must not keep an old dossier."""
        node = shutil.which("node")
        if not node:
            raise unittest.SkipTest("node not available")

        app_js = (REPO_ROOT / "app" / "static" / "app.js").read_text(encoding="utf-8")
        if not app_js.rstrip().endswith("init();"):
            self.fail("app.js no longer ends with init(); harness needs updating")
        app_js_no_init = app_js.rstrip()[: -len("init();")].rstrip() + "\n"

        harness = r"""
const els = {};

function makeEl(id) {
  const el = {
    id: id || "",
    tagName: "DIV",
    hidden: false,
    disabled: false,
    textContent: "",
    className: "",
    children: [],
    options: [],
    style: {},
    _innerHTML: "",
    _value: "",
    selected: false,
    addEventListener() {},
    appendChild(child) {
      this.children.push(child);
      if (child && this.tagName === "SELECT") this.options.push(child);
      return child;
    },
    querySelector(sel) {
      if (sel === "select") {
        return this.children.find((c) => c.tagName === "SELECT") || null;
      }
      return null;
    },
  };
  Object.defineProperty(el, "innerHTML", {
    get() { return this._innerHTML; },
    set(html) {
      this._innerHTML = String(html == null ? "" : html);
      this.children = [];
      if (!this._innerHTML) return;
      const match = this._innerHTML.match(/id="(pick-\d+)"/);
      if (match) {
        const select = document.createElement("select");
        select.id = match[1];
        els[match[1]] = select;
        this.children.push(select);
      }
    },
  });
  Object.defineProperty(el, "value", {
    get() { return this._value || ""; },
    set(v) {
      this._value = String(v);
      for (const opt of this.options || []) {
        opt.selected = opt.value === this._value;
      }
    },
  });
  return el;
}

for (const id of [
  "metaLine", "packWarnText", "assumptionsPanel", "assumptionsList",
  "editablePicks", "readonlyPicks", "featuredGroup", "featuredGrid",
  "landscapeGroup", "landscapeGrid", "interestingScenariosPanel",
  "editorError", "generateBtn", "resetBtn", "reportPanel", "reportRoot",
  "warningsPanel", "warningsList", "noChangeCallout", "materialBadge",
  "editPicksBtn", "staleReportBanner",
]) {
  els[id] = makeEl(id);
}

global.window = global;
global.document = {
  getElementById(id) {
    if (!els[id]) els[id] = makeEl(id);
    return els[id];
  },
  createElement(tag) {
    const el = makeEl(tag);
    el.tagName = String(tag).toUpperCase();
    return el;
  },
  querySelector() {
    return null;
  },
};

const REALITY = ["anthony-edwards", "james-wiseman", "lamelo-ball"];
const ALT = ["desmond-bane", "tyrese-haliburton", "tyrese-maxey"];
const board = [
  { player_id: "anthony-edwards", name: "Anthony Edwards", position: "SG", original_pick: 1 },
  { player_id: "james-wiseman", name: "James Wiseman", position: "C", original_pick: 2 },
  { player_id: "lamelo-ball", name: "LaMelo Ball", position: "PG", original_pick: 3 },
  { player_id: "desmond-bane", name: "Desmond Bane", position: "SG", original_pick: 30 },
  { player_id: "tyrese-haliburton", name: "Tyrese Haliburton", position: "PG", original_pick: 12 },
  { player_id: "tyrese-maxey", name: "Tyrese Maxey", position: "PG", original_pick: 21 },
];

window.REDRAFT_ADAPTER = {
  async loadBootstrap() {
    return {
      editable_picks: [
        { pick_number: 1, team_id: "min", team_name: "Minnesota", real_player_id: REALITY[0] },
        { pick_number: 2, team_id: "gsw", team_name: "Golden State", real_player_id: REALITY[1] },
        { pick_number: 3, team_id: "cha", team_name: "Charlotte", real_player_id: REALITY[2] },
      ],
      curated_board: board,
      readonly_picks: [],
      featured_forks: [],
      scenario_landscape: { insights: [] },
      assumptions: [],
      prediction_disclaimer: "test",
    };
  },
  async requestReport() {
    throw new Error("audit forced failure");
  },
};

"""
        script = (
            harness
            + app_js_no_init
            + r"""
(async () => {
  bootstrap = await adapter.loadBootstrap();
  renderEditor(true);
  // Simulate an alternate timeline already on screen.
  for (let i = 0; i < 3; i++) {
    $(`pick-${i + 1}`).value = ALT[i];
  }
  activeReport = { scenario_id: "stale-alt", headline: "STALE CASCADE" };
  $("reportPanel").hidden = false;
  $("reportRoot").innerHTML = "<h3>STALE CASCADE</h3>";
  $("warningsPanel").hidden = false;
  $("warningsList").innerHTML = "<li>stale warning</li>";

  await onReset();

  const picks = currentSelections().map((s) => s.player_id);
  console.log(JSON.stringify({
    picks,
    reportHidden: $("reportPanel").hidden,
    reportRoot: $("reportRoot").innerHTML,
    activeReportIsNull: activeReport === null,
    warningsHidden: $("warningsPanel").hidden,
    warningsHtml: $("warningsList").innerHTML,
    errorHidden: $("editorError").hidden,
    errorText: $("editorError").textContent,
    reportRequestSeq,
  }));
})().catch((err) => { console.error(err); process.exit(1); });
"""
        )
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "reset_stale_report_harness.js"
            path.write_text(script, encoding="utf-8")
            result = subprocess.run(
                [node, str(path)], capture_output=True, text=True, check=False
            )
        if result.returncode != 0:
            self.fail(f"node harness failed:\n{result.stderr}\n{result.stdout}")
        lines = [ln for ln in result.stdout.splitlines() if ln.startswith("{")]
        self.assertTrue(lines, msg=result.stdout)
        state = json.loads(lines[-1])

        self.assertEqual(
            state["picks"],
            ["anthony-edwards", "james-wiseman", "lamelo-ball"],
        )
        self.assertTrue(state["reportHidden"])
        self.assertEqual(state["reportRoot"], "")
        self.assertTrue(state["activeReportIsNull"])
        self.assertTrue(state["warningsHidden"])
        self.assertEqual(state["warningsHtml"], "")
        self.assertFalse(state["errorHidden"])
        self.assertEqual(state["errorText"], "audit forced failure")
        self.assertGreaterEqual(state["reportRequestSeq"], 1)

    def test_stale_banner_clears_when_submitted_picks_restored(self) -> None:
        """Behavioral: diverge → stale; restore exact submitted picks → not stale."""
        node = shutil.which("node")
        if not node:
            raise unittest.SkipTest("node not available")

        app_js = (REPO_ROOT / "app" / "static" / "app.js").read_text(encoding="utf-8")
        if not app_js.rstrip().endswith("init();"):
            self.fail("app.js no longer ends with init(); harness needs updating")
        app_js_no_init = app_js.rstrip()[: -len("init();")].rstrip() + "\n"

        harness = r"""
const els = {};

function makeEl(id) {
  const el = {
    id: id || "",
    tagName: "DIV",
    hidden: false,
    disabled: false,
    textContent: "",
    className: "",
    children: [],
    options: [],
    style: {},
    _innerHTML: "",
    _value: "",
    selected: false,
    addEventListener() {},
    scrollIntoView() {},
    focus() {},
    appendChild(child) {
      this.children.push(child);
      if (child && this.tagName === "SELECT") this.options.push(child);
      return child;
    },
    querySelector(sel) {
      if (sel === "select") {
        return this.children.find((c) => c.tagName === "SELECT") || null;
      }
      return null;
    },
    querySelectorAll() {
      return [];
    },
  };
  Object.defineProperty(el, "innerHTML", {
    get() { return this._innerHTML; },
    set(html) {
      this._innerHTML = String(html == null ? "" : html);
      this.children = [];
      if (!this._innerHTML) return;
      const match = this._innerHTML.match(/id="(pick-\d+)"/);
      if (match) {
        const select = document.createElement("select");
        select.id = match[1];
        els[match[1]] = select;
        this.children.push(select);
      }
    },
  });
  Object.defineProperty(el, "value", {
    get() { return this._value || ""; },
    set(v) {
      this._value = String(v);
      for (const opt of this.options || []) {
        opt.selected = opt.value === this._value;
      }
    },
  });
  return el;
}

for (const id of [
  "metaLine", "packWarnText", "assumptionsPanel", "assumptionsList",
  "editablePicks", "readonlyPicks", "featuredGroup", "featuredGrid",
  "landscapeGroup", "landscapeGrid", "interestingScenariosPanel",
  "editorError", "generateBtn", "resetBtn", "reportPanel", "reportRoot",
  "warningsPanel", "warningsList", "noChangeCallout", "materialBadge",
  "editPicksBtn", "staleReportBanner",
]) {
  els[id] = makeEl(id);
}

global.window = global;
global.document = {
  getElementById(id) {
    if (!els[id]) els[id] = makeEl(id);
    return els[id];
  },
  createElement(tag) {
    const el = makeEl(tag);
    el.tagName = String(tag).toUpperCase();
    return el;
  },
  querySelector() {
    return null;
  },
  querySelectorAll() {
    return [];
  },
};

const REALITY = ["anthony-edwards", "james-wiseman", "lamelo-ball"];
const ALT = ["desmond-bane", "tyrese-haliburton", "tyrese-maxey"];
const board = [
  { player_id: "anthony-edwards", name: "Anthony Edwards", position: "SG", original_pick: 1 },
  { player_id: "james-wiseman", name: "James Wiseman", position: "C", original_pick: 2 },
  { player_id: "lamelo-ball", name: "LaMelo Ball", position: "PG", original_pick: 3 },
  { player_id: "desmond-bane", name: "Desmond Bane", position: "SG", original_pick: 30 },
  { player_id: "tyrese-haliburton", name: "Tyrese Haliburton", position: "PG", original_pick: 12 },
  { player_id: "tyrese-maxey", name: "Tyrese Maxey", position: "PG", original_pick: 21 },
];

window.REDRAFT_ADAPTER = {
  async loadBootstrap() {
    return {
      editable_picks: [
        { pick_number: 1, team_id: "min", team_name: "Minnesota", real_player_id: REALITY[0] },
        { pick_number: 2, team_id: "gsw", team_name: "Golden State", real_player_id: REALITY[1] },
        { pick_number: 3, team_id: "cha", team_name: "Charlotte", real_player_id: REALITY[2] },
      ],
      curated_board: board,
      readonly_picks: [],
      featured_forks: [],
      scenario_landscape: { insights: [] },
      assumptions: [],
      prediction_disclaimer: "test",
    };
  },
  async requestReport(sels) {
    return {
      ok: true,
      validation: { warnings: [], errors: [] },
      report: {
        material_change: true,
        confidence: "Medium",
        league_fallout: {
          result_kind: "material",
          headline: "Bound report",
          result_line: "Bound result",
          confidence: "Low",
          lead_story: { lead: { certainty: "certain" } },
          biggest_winner: null,
          biggest_loser: null,
          most_changed_identity: null,
          conference_fallout: { east: { rows: [] }, west: { rows: [] } },
          key_metrics: [],
          value_removed_elsewhere: { entries: [] },
        },
        standings_delta: { impact_cards: [], seasons: {} },
        what_changed: { changes: [] },
        basketball_brain: { explanations: [] },
        reality_vs_rewrite: {
          summary: "",
          context_note: "",
          rows: [
            { pick_number: 1, changed: true },
            { pick_number: 2, changed: true },
            { pick_number: 3, changed: true },
          ],
        },
        scenario_id: "p1=desmond-bane|p2=tyrese-haliburton|p3=tyrese-maxey",
        appendix: { assumptions: [], speculation: [], facts: [] },
        confidence_rationale: [],
      },
    };
  },
};

function staleSnapshot() {
  const panel = $("reportPanel");
  const banner = $("staleReportBanner");
  return {
    reportStale,
    bannerHidden: !banner || banner.hidden,
    panelIsStale: String(panel.className || "").split(/\s+/).includes("is-stale"),
    picks: currentSelections().map((s) => s.player_id),
  };
}
"""
        script = (
            harness
            + app_js_no_init
            + r"""
(async () => {
  bootstrap = await adapter.loadBootstrap();
  renderEditor(true);
  for (let i = 0; i < 3; i++) {
    $(`pick-${i + 1}`).value = ALT[i];
  }
  await onGenerate();
  const afterRun = staleSnapshot();

  $("pick-2").value = REALITY[1];
  syncReportStaleState();
  const afterDiverge = staleSnapshot();

  $("pick-2").value = ALT[1];
  syncReportStaleState();
  const afterRestore = staleSnapshot();

  console.log(JSON.stringify({ afterRun, afterDiverge, afterRestore }));
})().catch((err) => { console.error(err); process.exit(1); });
"""
        )
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "stale_restore_harness.js"
            path.write_text(script, encoding="utf-8")
            result = subprocess.run(
                [node, str(path)], capture_output=True, text=True, check=False
            )
        if result.returncode != 0:
            self.fail(f"node harness failed:\n{result.stderr}\n{result.stdout}")
        lines = [ln for ln in result.stdout.splitlines() if ln.startswith("{")]
        self.assertTrue(lines, msg=result.stdout)
        state = json.loads(lines[-1])

        submitted = ["desmond-bane", "tyrese-haliburton", "tyrese-maxey"]
        diverged = ["desmond-bane", "james-wiseman", "tyrese-maxey"]

        self.assertEqual(state["afterRun"]["picks"], submitted)
        self.assertFalse(state["afterRun"]["reportStale"])
        self.assertTrue(state["afterRun"]["bannerHidden"])
        self.assertFalse(state["afterRun"]["panelIsStale"])

        self.assertEqual(state["afterDiverge"]["picks"], diverged)
        self.assertTrue(state["afterDiverge"]["reportStale"])
        self.assertFalse(state["afterDiverge"]["bannerHidden"])
        self.assertTrue(state["afterDiverge"]["panelIsStale"])

        self.assertEqual(state["afterRestore"]["picks"], submitted)
        self.assertFalse(state["afterRestore"]["reportStale"])
        self.assertTrue(state["afterRestore"]["bannerHidden"])
        self.assertFalse(state["afterRestore"]["panelIsStale"])


if __name__ == "__main__":
    unittest.main()
