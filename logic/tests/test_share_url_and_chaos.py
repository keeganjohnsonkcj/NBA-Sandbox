"""Shareable scenario URLs and curated Chaos control."""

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
APP_DIR = REPO_ROOT / "app"
if str(APP_DIR) not in sys.path:
    sys.path.insert(0, str(APP_DIR))

from server import bootstrap_payload, load_chaos_pool
from logic.redraft2020.scenario_cache import (
    load_scenario_cache,
    parse_scenario_key,
    scenario_key,
)
from logic.redraft2020.scenario_url import (
    QUERY_PARAM,
    compact_token_from_player_ids,
    compact_token_from_scenario_key,
    player_ids_from_compact_token,
    scenario_key_from_compact_token,
    try_player_ids_from_compact_token,
)

APP_JS = REPO_ROOT / "app" / "static" / "app.js"
INDEX_HTML = REPO_ROOT / "app" / "static" / "index.html"
EXPORT_BUILDER = REPO_ROOT / "app" / "export" / "build_demo_html.py"
CHAOS_POOL_PATH = REPO_ROOT / "app" / "chaos_pool.json"

FAMOUS_FORK_KEYS = (
    "p1=lamelo-ball|p2=anthony-edwards|p3=james-wiseman",
    "p1=anthony-edwards|p2=lamelo-ball|p3=james-wiseman",
    "p1=desmond-bane|p2=tyrese-haliburton|p3=tyrese-maxey",
)
GOLD_A_KEY = "p1=tyrese-haliburton|p2=tyrese-maxey|p3=desmond-bane"
BASELINE_KEY = "p1=anthony-edwards|p2=james-wiseman|p3=lamelo-ball"

MALFORMED_TOKENS = (
    "",
    "anthony-edwards",
    "anthony-edwards.james-wiseman",
        "anthony-edwards.james-wiseman.lamelo-ball.desmond-bane",
        "anthony-edwards.james-wiseman.james-wiseman",
        "Anthony-Edwards.james-wiseman.lamelo-ball",
        "p1=anthony-edwards|p2=james-wiseman|p3=lamelo-ball",
        "anthony-edwards.james-wiseman.lamelo ball",
    "anthony-edwards..lamelo-ball",
    "anthony-edwards.james-wiseman.",
)


def _app_js_without_init() -> str:
    app_js = APP_JS.read_text(encoding="utf-8")
    if not app_js.rstrip().endswith("init();"):
        raise AssertionError("app.js no longer ends with init(); harness needs updating")
    return app_js.rstrip()[: -len("init();")].rstrip() + "\n"


def _run_node(script: str) -> dict:
    node = shutil.which("node")
    if not node:
        raise unittest.SkipTest("node not available")
    with tempfile.TemporaryDirectory() as tmp:
        path = Path(tmp) / "harness.js"
        path.write_text(script, encoding="utf-8")
        result = subprocess.run(
            [node, str(path)], capture_output=True, text=True, check=False
        )
    if result.returncode != 0:
        raise AssertionError(f"node harness failed:\n{result.stderr}\n{result.stdout}")
    lines = [ln for ln in result.stdout.splitlines() if ln.startswith("{") or ln.startswith("[")]
    if not lines:
        raise AssertionError(f"node harness produced no JSON:\n{result.stdout}")
    return json.loads(lines[-1])


BROWSER_HARNESS = r"""
const els = {};
const historyStack = [];
let historyIndex = -1;
let loc = new URL(START_HREF);

function syncLocation(href) {
  loc = new URL(href, loc.href);
}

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
    querySelectorAll() { return []; },
    scrollIntoView() {},
    focus() {},
    setAttribute() {},
    getAttribute() { return ""; },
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
  "editorError", "generateBtn", "resetBtn", "chaosBtn", "chaosHint",
  "shareBtn", "shareStatus", "reportHeading",
  "editorError", "reportPanel", "reportRoot",
  "warningsPanel", "warningsList", "noChangeCallout", "materialBadge",
  "editPicksBtn", "staleReportBanner",
]) {
  els[id] = makeEl(id);
}
els.reportPanel.hidden = true;
els.shareBtn.hidden = true;
els.editorError.hidden = true;
els.staleReportBanner.hidden = true;
els.noChangeCallout.hidden = true;
els.warningsPanel.hidden = true;

global.window = global;
Object.defineProperty(window, "navigator", {
  configurable: true,
  writable: true,
  value: {
    clipboard: {
      async writeText(text) {
        global.__copied = String(text);
      },
    },
  },
});
global.document = {
  title: "Redraft Lab: 2020",
  body: makeEl("body"),
  getElementById(id) {
    if (!els[id]) els[id] = makeEl(id);
    return els[id];
  },
  createElement(tag) {
    const el = makeEl(tag);
    el.tagName = String(tag).toUpperCase();
    return el;
  },
  querySelector() { return null; },
  querySelectorAll() { return []; },
};
Object.defineProperty(window, "location", {
  get() {
    return {
      href: loc.href,
      pathname: loc.pathname,
      search: loc.search,
      hash: loc.hash,
      origin: loc.origin,
    };
  },
});
window.history = {
  get state() {
    return historyIndex >= 0 ? historyStack[historyIndex].state : null;
  },
  pushState(state, title, url) {
    const next = new URL(String(url), loc.href);
    historyStack.splice(historyIndex + 1);
    historyStack.push({ state, href: next.href });
    historyIndex = historyStack.length - 1;
    syncLocation(next.href);
  },
  replaceState(state, title, url) {
    const next = new URL(String(url), loc.href);
    const entry = { state, href: next.href };
    if (historyIndex >= 0) historyStack[historyIndex] = entry;
    else {
      historyStack.push(entry);
      historyIndex = 0;
    }
    syncLocation(next.href);
  },
};
window.matchMedia = () => ({ matches: false });

async function historyBack() {
  if (historyIndex <= 0) return false;
  historyIndex -= 1;
  syncLocation(historyStack[historyIndex].href);
  await onPopState();
  return true;
}

async function historyForward() {
  if (historyIndex >= historyStack.length - 1) return false;
  historyIndex += 1;
  syncLocation(historyStack[historyIndex].href);
  await onPopState();
  return true;
}

const REALITY = ["anthony-edwards", "james-wiseman", "lamelo-ball"];
const board = [
  { player_id: "anthony-edwards", name: "Anthony Edwards", position: "SG", original_pick: 1 },
  { player_id: "james-wiseman", name: "James Wiseman", position: "C", original_pick: 2 },
  { player_id: "lamelo-ball", name: "LaMelo Ball", position: "PG", original_pick: 3 },
  { player_id: "desmond-bane", name: "Desmond Bane", position: "SG", original_pick: 30 },
  { player_id: "tyrese-haliburton", name: "Tyrese Haliburton", position: "PG", original_pick: 12 },
  { player_id: "tyrese-maxey", name: "Tyrese Maxey", position: "PG", original_pick: 21 },
  { player_id: "onyeka-okongwu", name: "Onyeka Okongwu", position: "C", original_pick: 6 },
  { player_id: "deni-avdija", name: "Deni Avdija", position: "SF", original_pick: 9 },
  { player_id: "devin-vassell", name: "Devin Vassell", position: "SG", original_pick: 11 },
];

function headlineFor(ids) {
  return `headline:${ids.join(".")}`;
}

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
      chaos_pool: CHAOS_POOL,
      scenario_landscape: { insights: [] },
      assumptions: [],
      prediction_disclaimer: "test",
    };
  },
  async requestReport(sels) {
    const ids = [1, 2, 3].map((n) => sels.find((row) => row.pick_number === n).player_id);
    return {
      ok: true,
      validation: { warnings: [], errors: [] },
      report: {
        material_change: ids.join("|") !== REALITY.join("|"),
        confidence: "Medium",
        scenario_id: `p1=${ids[0]}|p2=${ids[1]}|p3=${ids[2]}`,
        league_fallout: {
          result_kind: ids.join("|") === REALITY.join("|") ? "baseline" : "material",
          headline: headlineFor(ids),
          result_line: "Bound result",
          confidence: "Low",
          lead_story: {
            lead: {
              certainty: "certain",
              hero_package: { declaration: headlineFor(ids), kicker: "Quick verdict" },
            },
          },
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
            { pick_number: 1, changed: ids[0] !== REALITY[0] },
            { pick_number: 2, changed: ids[1] !== REALITY[1] },
            { pick_number: 3, changed: ids[2] !== REALITY[2] },
          ],
        },
        appendix: { assumptions: [], speculation: [], facts: [] },
        confidence_rationale: [],
      },
    };
  },
};

function snapshot() {
  return {
    href: window.location.href,
    search: window.location.search,
    pathname: window.location.pathname,
    picks: currentSelections().map((row) => row.player_id),
    reportHidden: Boolean($("reportPanel").hidden),
    headline: ((activeReport || {}).league_fallout || {}).headline || "",
    errorHidden: Boolean($("editorError").hidden),
    errorText: $("editorError").textContent || "",
    shareHidden: Boolean($("shareBtn").hidden),
    shareStatus: $("shareStatus").textContent || "",
    copied: global.__copied || "",
    lastChaosKey,
  };
}
"""


class CompactTokenTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.cache = load_scenario_cache()
        cls.keys = list(cls.cache["scenario_keys"])

    def test_every_cache_key_round_trips(self) -> None:
        self.assertEqual(len(self.keys), 2730)
        tokens = []
        for key in self.keys:
            token = compact_token_from_scenario_key(key)
            self.assertEqual(scenario_key_from_compact_token(token), key)
            self.assertEqual(
                player_ids_from_compact_token(token), parse_scenario_key(key)
            )
            tokens.append(token)
        self.assertEqual(len(tokens), len(set(tokens)))
        self.assertEqual(len(set(tokens)), 2730)

    def test_player_ids_do_not_contain_the_compact_separator(self) -> None:
        for player_id in self.cache["meta"]["player_ids"]:
            self.assertNotIn(".", player_id)
            compact_token_from_player_ids(
                [player_id, "anthony-edwards", "james-wiseman"]
                if player_id not in {"anthony-edwards", "james-wiseman"}
                else [player_id, "lamelo-ball", "desmond-bane"]
            )

    def test_malformed_tokens_fail_closed(self) -> None:
        for token in MALFORMED_TOKENS:
            self.assertIsNone(try_player_ids_from_compact_token(token), token)

    def test_query_param_name_is_stable(self) -> None:
        self.assertEqual(QUERY_PARAM, "s")
        app_js = APP_JS.read_text(encoding="utf-8")
        self.assertIn('const SCENARIO_QUERY_PARAM = "s"', app_js)


class ChaosPoolTest(unittest.TestCase):
    def test_pool_is_explicit_cache_backed_and_not_famous(self) -> None:
        pool = load_chaos_pool()
        cache = load_scenario_cache()
        keys = pool["scenario_keys"]
        self.assertGreaterEqual(len(keys), 5)
        self.assertEqual(len(keys), len(set(keys)))
        cache_keys = set(cache["scenario_keys"])
        blocked = set(FAMOUS_FORK_KEYS) | {GOLD_A_KEY, BASELINE_KEY}
        for key in keys:
            self.assertIn(key, cache_keys, key)
            self.assertNotIn(key, blocked, key)
            parse_scenario_key(key)

    def test_bootstrap_exposes_the_same_pool(self) -> None:
        payload = bootstrap_payload()
        self.assertEqual(payload["chaos_pool"], load_chaos_pool())

    def test_choose_avoids_immediate_repeat(self) -> None:
        pool = load_chaos_pool()["scenario_keys"]
        node = shutil.which("node")
        if not node:
            raise unittest.SkipTest("node not available")
        script = (
            "function chooseChaosScenarioKey(pool, lastKey, currentKey, rand) {\n"
            "  const keys = (pool || []).filter(Boolean);\n"
            "  if (!keys.length) return '';\n"
            "  const avoid = {};\n"
            "  if (lastKey) avoid[lastKey] = true;\n"
            "  if (currentKey) avoid[currentKey] = true;\n"
            "  let choices = keys.filter((key) => !avoid[key]);\n"
            "  if (!choices.length) choices = keys.filter((key) => key !== lastKey);\n"
            "  if (!choices.length) choices = keys;\n"
            "  const roll = typeof rand === 'function' ? rand() : Math.random();\n"
            "  const index = Math.floor(roll * choices.length);\n"
            "  return choices[Math.min(Math.max(index, 0), choices.length - 1)];\n"
            "}\n"
            f"const pool = {json.dumps(pool)};\n"
            "const first = chooseChaosScenarioKey(pool, '', '', () => 0);\n"
            "const second = chooseChaosScenarioKey(pool, first, first, () => 0);\n"
            "console.log(JSON.stringify({ first, second, same: first === second }));\n"
        )
        out = _run_node(script)
        self.assertIn(out["first"], pool)
        self.assertIn(out["second"], pool)
        if len(pool) > 1:
            self.assertFalse(out["same"])


class ShareUrlAndChaosBehaviorTest(unittest.TestCase):
    def _script(self, body: str, start_href: str, chaos_pool: dict | None = None) -> str:
        pool = chaos_pool if chaos_pool is not None else load_chaos_pool()
        return (
            f"const START_HREF = {json.dumps(start_href)};\n"
            f"const CHAOS_POOL = {json.dumps(pool)};\n"
            + BROWSER_HARNESS
            + _app_js_without_init()
            + body
        )

    def test_js_encoder_matches_python_for_every_cache_key(self) -> None:
        cache = load_scenario_cache()
        keys = list(cache["scenario_keys"])
        expected = {
            key: compact_token_from_scenario_key(key) for key in keys
        }
        script = (
            "function compactTokenFromPlayerIds(playerIds) {\n"
            "  const ids = (playerIds || []).map((id) => String(id || '').trim());\n"
            "  if (ids.length !== 3) return '';\n"
            "  const valid = /^[a-z0-9]+(?:-[a-z0-9]+)*$/;\n"
            "  if (ids.some((id) => !valid.test(id))) return '';\n"
            "  if (new Set(ids).size !== 3) return '';\n"
            "  return ids.join('.');\n"
            "}\n"
            "function playerIdsFromScenarioKey(key) {\n"
            "  const parts = String(key || '').split('|');\n"
            "  if (parts.length !== 3) return null;\n"
            "  const ids = [];\n"
            "  for (let i = 0; i < 3; i += 1) {\n"
            "    const prefix = `p${i + 1}=`;\n"
            "    if (parts[i].indexOf(prefix) !== 0) return null;\n"
            "    const id = parts[i].slice(prefix.length);\n"
            "    if (!id) return null;\n"
            "    ids.push(id);\n"
            "  }\n"
            "  if (new Set(ids).size !== 3) return null;\n"
            "  return ids;\n"
            "}\n"
            f"const keys = {json.dumps(keys)};\n"
            "const out = {};\n"
            "for (const key of keys) {\n"
            "  out[key] = compactTokenFromPlayerIds(playerIdsFromScenarioKey(key));\n"
            "}\n"
            "console.log(JSON.stringify(out));\n"
        )
        got = _run_node(script)
        self.assertEqual(got, expected)
        self.assertEqual(len(set(got.values())), 2730)

    def test_fresh_session_hydration_and_github_pages_base_path(self) -> None:
        token = compact_token_from_scenario_key(
            "p1=lamelo-ball|p2=anthony-edwards|p3=james-wiseman"
        )
        href = f"https://example.github.io/redraft-lab-2020/?s={token}"
        body = r"""
(async () => {
  historyStack.push({ state: null, href: START_HREF });
  historyIndex = 0;
  bootstrap = await adapter.loadBootstrap();
  renderEditor(true);
  await hydrateFromLocation({ replaceInvalid: true });
  console.log(JSON.stringify(snapshot()));
})().catch((err) => { console.error(err); process.exit(1); });
"""
        out = _run_node(self._script(body, href))
        self.assertEqual(out["picks"], ["lamelo-ball", "anthony-edwards", "james-wiseman"])
        self.assertFalse(out["reportHidden"])
        self.assertEqual(out["headline"], "headline:lamelo-ball.anthony-edwards.james-wiseman")
        self.assertTrue(out["pathname"].endswith("/redraft-lab-2020/"))
        self.assertIn("s=lamelo-ball.anthony-edwards.james-wiseman", out["search"])
        self.assertFalse(out["shareHidden"])

    def test_malformed_url_fails_safe_and_clears_query(self) -> None:
        href = "https://example.github.io/redraft-lab-2020/?s=not-a-player.james-wiseman.lamelo-ball"
        body = r"""
(async () => {
  historyStack.push({ state: null, href: START_HREF });
  historyIndex = 0;
  bootstrap = await adapter.loadBootstrap();
  renderEditor(true);
  await hydrateFromLocation({ replaceInvalid: true });
  console.log(JSON.stringify(snapshot()));
})().catch((err) => { console.error(err); process.exit(1); });
"""
        out = _run_node(self._script(body, href))
        self.assertTrue(out["reportHidden"])
        self.assertFalse(out["errorHidden"])
        self.assertIn("valid 2020 Top 3", out["errorText"])
        self.assertEqual(out["picks"], ["anthony-edwards", "james-wiseman", "lamelo-ball"])
        self.assertEqual(out["search"], "")

    def test_invalid_url_after_a_valid_scenario_clears_the_report(self) -> None:
        href = "https://example.github.io/redraft-lab-2020/"
        body = r"""
(async () => {
  historyStack.push({ state: null, href: START_HREF });
  historyIndex = 0;
  bootstrap = await adapter.loadBootstrap();
  renderEditor(true);
  $("pick-1").value = "lamelo-ball";
  $("pick-2").value = "anthony-edwards";
  $("pick-3").value = "james-wiseman";
  await onGenerate();
  history.replaceState(null, "", "/redraft-lab-2020/?s=not-a-player.james-wiseman.lamelo-ball");
  await hydrateFromLocation({ replaceInvalid: true });
  console.log(JSON.stringify(snapshot()));
})().catch((err) => { console.error(err); process.exit(1); });
"""
        out = _run_node(self._script(body, href))
        self.assertTrue(out["reportHidden"])
        self.assertFalse(out["errorHidden"])
        self.assertIn("valid 2020 Top 3", out["errorText"])
        self.assertEqual(out["picks"], ["anthony-edwards", "james-wiseman", "lamelo-ball"])
        self.assertEqual(out["search"], "")
        self.assertTrue(out["shareHidden"])

    def test_generate_reset_back_forward_and_share(self) -> None:
        href = "https://example.github.io/redraft-lab-2020/"
        body = r"""
(async () => {
  historyStack.push({ state: null, href: START_HREF });
  historyIndex = 0;
  bootstrap = await adapter.loadBootstrap();
  renderEditor(true);
  $("pick-1").value = "lamelo-ball";
  $("pick-2").value = "anthony-edwards";
  $("pick-3").value = "james-wiseman";
  await onGenerate();
  const afterGenerate = snapshot();
  await onShare();
  const afterShare = snapshot();
  await onReset();
  const afterReset = snapshot();
  await historyBack();
  const afterBack = snapshot();
  await historyForward();
  const afterForward = snapshot();
  console.log(JSON.stringify({ afterGenerate, afterShare, afterReset, afterBack, afterForward }));
})().catch((err) => { console.error(err); process.exit(1); });
"""
        out = _run_node(self._script(body, href))
        self.assertIn("s=lamelo-ball.anthony-edwards.james-wiseman", out["afterGenerate"]["search"])
        self.assertFalse(out["afterGenerate"]["reportHidden"])
        self.assertIn("s=lamelo-ball.anthony-edwards.james-wiseman", out["afterShare"]["copied"])
        self.assertEqual(out["afterShare"]["shareStatus"], "Link copied.")
        self.assertEqual(out["afterReset"]["search"], "")
        self.assertFalse(out["afterReset"]["reportHidden"])
        self.assertEqual(out["afterReset"]["picks"], ["anthony-edwards", "james-wiseman", "lamelo-ball"])
        self.assertIn("s=lamelo-ball.anthony-edwards.james-wiseman", out["afterBack"]["search"])
        self.assertEqual(out["afterBack"]["picks"], ["lamelo-ball", "anthony-edwards", "james-wiseman"])
        self.assertEqual(out["afterForward"]["search"], "")
        self.assertEqual(out["afterForward"]["picks"], ["anthony-edwards", "james-wiseman", "lamelo-ball"])

    def test_dropdown_changes_do_not_write_history(self) -> None:
        href = "https://example.github.io/redraft-lab-2020/"
        body = r"""
(async () => {
  historyStack.push({ state: null, href: START_HREF });
  historyIndex = 0;
  bootstrap = await adapter.loadBootstrap();
  renderEditor(true);
  $("pick-1").value = "lamelo-ball";
  const afterDropdown = snapshot();
  console.log(JSON.stringify({ afterDropdown, historyLength: historyStack.length }));
})().catch((err) => { console.error(err); process.exit(1); });
"""
        out = _run_node(self._script(body, href))
        self.assertEqual(out["afterDropdown"]["search"], "")
        self.assertEqual(out["historyLength"], 1)

    def test_chaos_from_empty_manual_and_shared_then_reset(self) -> None:
        pool = load_chaos_pool()
        body = r"""
(async () => {
  historyStack.push({ state: null, href: "https://example.github.io/redraft-lab-2020/" });
  historyIndex = 0;
  syncLocation("https://example.github.io/redraft-lab-2020/");
  bootstrap = await adapter.loadBootstrap();
  renderEditor(true);
  await onChaos();
  const fromEmpty = snapshot();
  const emptyShare = shareableScenarioHref(activeReportSelections);
  $("pick-1").value = "lamelo-ball";
  $("pick-2").value = "anthony-edwards";
  $("pick-3").value = "james-wiseman";
  await onGenerate();
  const afterManual = snapshot();
  await onChaos();
  const afterManualChaos = snapshot();
  await onReset();
  const afterReset = snapshot();
  lastChaosKey = "";
  await onChaos();
  const first = lastChaosKey;
  await onChaos();
  const second = lastChaosKey;
  console.log(JSON.stringify({
    fromEmpty, emptyShare, afterManual, afterManualChaos, afterReset,
    first, second
  }));
})().catch((err) => { console.error(err); process.exit(1); });
"""
        out = _run_node(self._script(body, "https://example.github.io/redraft-lab-2020/", pool))
        pool_keys = set(pool["scenario_keys"])
        self.assertFalse(out["fromEmpty"]["reportHidden"])
        self.assertTrue(out["fromEmpty"]["search"].startswith("?s="))
        self.assertIn("s=", out["emptyShare"])
        self.assertIn("s=lamelo-ball.anthony-edwards.james-wiseman", out["afterManual"]["search"])
        self.assertIn(out["afterManualChaos"]["lastChaosKey"], pool_keys)
        self.assertNotEqual(
            out["afterManualChaos"]["lastChaosKey"],
            "p1=lamelo-ball|p2=anthony-edwards|p3=james-wiseman",
        )
        self.assertEqual(out["afterReset"]["search"], "")
        self.assertEqual(out["afterReset"]["picks"], ["anthony-edwards", "james-wiseman", "lamelo-ball"])
        self.assertIn(out["first"], pool_keys)
        self.assertIn(out["second"], pool_keys)
        if len(pool_keys) > 1:
            self.assertNotEqual(out["first"], out["second"])

    def test_share_url_for_every_chaos_candidate(self) -> None:
        pool = load_chaos_pool()
        cases = []
        for key in pool["scenario_keys"]:
            ids = parse_scenario_key(key)
            cases.append(
                {
                    "key": key,
                    "ids": ids,
                    "token": compact_token_from_player_ids(ids),
                }
            )
        body = (
            f"const CASES = {json.dumps(cases)};\n"
            r"""
(async () => {
  historyStack.push({ state: null, href: START_HREF });
  historyIndex = 0;
  bootstrap = await adapter.loadBootstrap();
  renderEditor(true);
  const out = [];
  for (const row of CASES) {
    applyPlayerIdsToEditor(row.ids);
    await onGenerate();
    out.push({
      key: row.key,
      search: window.location.search,
      href: shareableScenarioHref(activeReportSelections),
      picks: currentSelections().map((s) => s.player_id),
      headline: ((activeReport || {}).league_fallout || {}).headline || "",
    });
  }
  console.log(JSON.stringify(out));
})().catch((err) => { console.error(err); process.exit(1); });
"""
        )
        rows = _run_node(
            self._script(body, "https://example.github.io/redraft-lab-2020/", pool)
        )
        self.assertEqual(len(rows), len(cases))
        for row, expected in zip(rows, cases):
            self.assertEqual(row["picks"], expected["ids"])
            self.assertEqual(row["search"], f"?s={expected['token']}")
            self.assertTrue(row["href"].endswith(f"/redraft-lab-2020/?s={expected['token']}"))
            self.assertEqual(row["headline"], f"headline:{'.'.join(expected['ids'])}")

    def test_shell_copy_keeps_share_and_chaos_controls(self) -> None:
        index_html = INDEX_HTML.read_text(encoding="utf-8")
        builder = EXPORT_BUILDER.read_text(encoding="utf-8")
        for needle in (
            'id="chaosBtn"',
            'id="shareBtn"',
            'id="shareStatus"',
            'id="reportHeading"',
            "Show me a wild NBA butterfly effect",
        ):
            self.assertIn(needle, index_html, needle)
            self.assertIn(needle, builder, needle)


if __name__ == "__main__":
    unittest.main()
