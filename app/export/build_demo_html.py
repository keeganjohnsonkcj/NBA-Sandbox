#!/usr/bin/env python3
"""
Build a shareable standalone HTML demo for Redraft Lab: 2020.

Output: app/export/redraft-lab-2020-demo.html

The export reuses the real UI (app/static/app.css + app.js) and swaps only the
data source: demo-engine.js installs window.REDRAFT_ADAPTER so app.js renders
from data embedded in this file instead of the local Python API. No network, no
live APIs, no LLM calls — the file must work when opened offline.

Scenario Engine v2: what gets embedded is the precomputed scenario cache
(data/generated/redraft2020/top3-scenario-cache.json), which holds a Python-
generated report envelope for all 2,730 valid Top 3 scenarios, plus the compact
Scenario Landscape insight document derived from that cache. The export is a
reader of those artifacts, so no model math is reimplemented in JavaScript.
Build the cache/landscape first:

    python3 tools/build_scenario_cache.py
    python3 tools/build_scenario_landscape.py
"""

from __future__ import annotations

import json
import re
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
if str(REPO) not in sys.path:
    sys.path.insert(0, str(REPO))

from app.server import bootstrap_payload  # noqa: E402
from logic.redraft2020.mock_report import sanitize_source_status  # noqa: E402
from logic.redraft2020.scenario_cache import default_cache_path  # noqa: E402
from logic.redraft2020.scenario_landscape import (  # noqa: E402
    default_landscape_path,
    load_scenario_landscape,
)

STATIC = REPO / "app" / "static"
OUT = Path(__file__).resolve().parent / "redraft-lab-2020-demo.html"
CSS_PATH = STATIC / "app.css"
ENGINE_PATH = STATIC / "demo-engine.js"
APP_JS_PATH = STATIC / "app.js"
CACHE_PATH = default_cache_path()
LANDSCAPE_PATH = default_landscape_path()


def inline_json(text: str) -> str:
    """
    Make a JSON document safe to paste into an inline <script> literal.

    JSON permits raw U+2028/U+2029; a JavaScript source file does not treat them
    as ordinary string content. They can only occur inside a JSON string, where
    `\\u2028` is an exactly equivalent escape, so this is lossless.
    """
    return text.replace("\u2028", "\\u2028").replace("\u2029", "\\u2029")


def read_scenario_cache_json() -> str:
    """
    Read the generated scenario cache verbatim.

    Embedding the file's own text (rather than a re-serialized copy) keeps the
    shipped export and data/generated/redraft2020/top3-scenario-cache.json
    provably the same document.
    """
    if not CACHE_PATH.exists():
        raise SystemExit(
            f"Scenario cache not found at {CACHE_PATH}.\n"
            "Build it first: python3 tools/build_scenario_cache.py"
        )
    return CACHE_PATH.read_text(encoding="utf-8")


def inline_script(text: str) -> str:
    """Keep an inline <script> from being closed early by string content."""
    return re.sub(r"</(script)", r"<\\/\1", text, flags=re.IGNORECASE)


DEMO_BANNER_CSS = """
.demo-banner {
  margin: 0 0 1rem;
  padding: 0.75rem 0.9rem;
  border: 1px solid var(--line);
  background: rgba(242, 184, 75, 0.10);
  color: var(--muted);
  font-size: 0.86rem;
}
.demo-banner strong { color: var(--gold); }
"""

BODY = """
  <main class="app-shell">
    <div class="demo-banner">
      <strong>Plausible alternate-history sandbox.</strong>
      Static local data. Not a prediction engine. No live APIs — open this file offline.
    </div>
    <header class="topbar">
      <div>
        <p class="eyebrow">NBA Sandbox</p>
        <h1>Redraft Lab: 2020</h1>
      </div>
      <p class="meta" id="metaLine">Loading...</p>
    </header>

    <section class="draft-stage">
      <div class="stage-copy">
        <p class="eyebrow">Top 3 Rewrite</p>
        <h2>Rewrite the Top 3. Open an alternate timeline.</h2>
        <p>Keep the 2020 draft order fixed, swap picks 1-3, then read a plausible five-year arc through 2024–25.</p>
        <p class="microcopy" id="packWarnText">Static local sandbox. Plausible timelines — not exact season predictions.</p>
      </div>
      <div class="draft-board">
        <div id="editorError" class="error" hidden></div>
        <div id="editablePicks" class="picks"></div>
        <div class="actions">
          <button type="button" id="resetBtn" aria-label="Reset to the real 2020 Top 3">Reset</button>
          <button type="button" id="chaosBtn" title="Show me a wild NBA butterfly effect" aria-describedby="chaosHint">Chaos</button>
          <span id="chaosHint" class="visually-hidden">Show me a wild NBA butterfly effect</span>
          <button type="button" id="generateBtn" class="primary">Run timeline</button>
        </div>
      </div>
    </section>

    <section class="utility-row scenarios-row">
      <details class="quiet-details interesting-scenarios" id="interestingScenariosPanel" hidden>
        <summary>Interesting Scenarios</summary>
        <p class="hint">
          Explore famous what-ifs and fascinating Top 3 combinations.
        </p>
        <div class="interesting-scenarios-body">
          <div class="interesting-group" id="featuredGroup" hidden>
            <p class="interesting-group-label">Famous forks</p>
            <p class="interesting-group-note">
              One click loads a classic “what if” and runs the timeline.
            </p>
            <div id="featuredRoot" class="featured-grid"></div>
          </div>
          <div class="interesting-group" id="landscapeGroup" hidden>
            <p class="interesting-group-label">Interesting Top 3 rewrites</p>
            <p class="interesting-group-note">
              Rankings inside this sandbox timeline model — interesting rewrites, not exact season predictions.
            </p>
            <div id="landscapeRoot" class="landscape-grid"></div>
          </div>
        </div>
      </details>
    </section>

    <section class="utility-row">
      <details class="quiet-details">
        <summary>Picks 4-14 historical board</summary>
        <p class="hint">
          Real picks 4–14 are context only. They are not recalculated. Useful for
          understanding value removed / displacement — not a full alternate board.
        </p>
        <div id="readonlyPicks" class="readonly"></div>
      </details>
      <details class="quiet-details" id="assumptionsPanel" hidden>
        <summary>Model notes</summary>
        <ul id="assumptionsList"></ul>
      </details>
    </section>

    <section class="system-note" id="warningsPanel" hidden>
      <h2>Review notes</h2>
      <ul id="warningsList"></ul>
    </section>

    <section class="report-panel" id="reportPanel" hidden>
      <div class="report-header">
        <div>
          <p class="eyebrow">Alternate timeline</p>
          <h2 id="reportHeading" tabindex="-1">Your 2020–25 rewrite</h2>
        </div>
        <div class="report-header-actions">
          <p id="materialBadge" class="badge"></p>
          <div class="share-control">
            <button type="button" id="shareBtn" class="ghost-btn" hidden aria-label="Share this scenario link">Share</button>
            <p id="shareStatus" class="share-status" role="status" aria-live="polite"></p>
          </div>
          <button type="button" id="editPicksBtn" class="ghost-btn">Edit picks</button>
        </div>
      </div>
      <p id="staleReportBanner" class="stale-banner" hidden>
        Picks changed — this report no longer matches the editor. Run timeline again.
      </p>
      <div id="noChangeCallout" class="callout" hidden></div>
      <div id="reportRoot"></div>
    </section>
  </main>
"""


def read_scenario_landscape_json() -> str:
    """Read the generated landscape artifact verbatim for offline embedding."""
    if not LANDSCAPE_PATH.exists():
        raise SystemExit(
            f"Scenario landscape not found at {LANDSCAPE_PATH}.\n"
            "Build it first: python3 tools/build_scenario_landscape.py"
        )
    return LANDSCAPE_PATH.read_text(encoding="utf-8")


def main() -> int:
    bootstrap = bootstrap_payload()
    if bootstrap.get("source_status"):
        bootstrap["source_status"] = sanitize_source_status(bootstrap["source_status"])
    # Prefer the on-disk landscape artifact so export and generated file match.
    bootstrap["scenario_landscape"] = load_scenario_landscape(LANDSCAPE_PATH)

    css = CSS_PATH.read_text(encoding="utf-8")
    engine_js = inline_script(ENGINE_PATH.read_text(encoding="utf-8"))
    app_js = inline_script(APP_JS_PATH.read_text(encoding="utf-8"))
    bootstrap_json = json.dumps(bootstrap, separators=(",", ":"))
    cache_json = inline_json(inline_script(read_scenario_cache_json()))
    landscape_json = inline_json(inline_script(read_scenario_landscape_json()))

    html = f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="utf-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1" />
  <meta name="description" content="Rewrite the 2020 NBA Top 3 and read a plausible five-year alternate timeline. Not a prediction engine." />
  <meta name="theme-color" content="#090b0f" />
  <title>Redraft Lab: 2020</title>
  <style>
{css}
{DEMO_BANNER_CSS}
  </style>
</head>
<body>
{BODY}
  <script>
const DEMO_BOOTSTRAP = {bootstrap_json};
const DEMO_SCENARIO_CACHE = {cache_json};
const DEMO_SCENARIO_LANDSCAPE = {landscape_json};
{engine_js}
  </script>
  <script>
{app_js}
  </script>
</body>
</html>
"""
    OUT.write_text(html, encoding="utf-8")
    print(f"Wrote {OUT}")
    print(f"  - scenario cache: {CACHE_PATH.stat().st_size} bytes embedded")
    print(f"  - scenario landscape: {LANDSCAPE_PATH.stat().st_size} bytes embedded")
    print(f"  - size: {OUT.stat().st_size} bytes")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
