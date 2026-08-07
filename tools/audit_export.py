#!/usr/bin/env python3
"""
Offline audit for the standalone HTML export.

The export is the artifact we actually hand to people, so it has to prove three
things without being opened in a browser: it never reaches the network, it never
ships an over-claim, and it still carries a complete, Python-generated scenario
cache for the dashboard to read.

Usage:
    python3 tools/audit_export.py [path-to-html]
"""

from __future__ import annotations

import json
import re
import sys
from pathlib import Path
from typing import Any, Dict, List

REPO = Path(__file__).resolve().parents[1]
if str(REPO) not in sys.path:
    sys.path.insert(0, str(REPO))

from logic.redraft2020.data_pack import load_data_pack  # noqa: E402
from logic.redraft2020.report_schema import (  # noqa: E402
    BANNED_PHRASES,
    CONFIDENCE_BANDS,
    REQUIRED_TOP_LEVEL,
)
from logic.redraft2020.scenario_cache import (  # noqa: E402
    CACHE_VERSION,
    ENCODING_NAME,
    board_player_ids,
    decode_document,
    expected_scenario_count,
    parse_scenario_key,
)
from logic.redraft2020.scenario_landscape import (  # noqa: E402
    INSIGHT_ORDER,
    LANDSCAPE_VERSION,
    load_scenario_landscape,
)

DEFAULT_EXPORT = REPO / "app" / "export" / "redraft-lab-2020-demo.html"

# Anything here would mean the "offline" file quietly depends on a server.
NETWORK_PATTERNS = (
    r"\bfetch\s*\(",
    r"XMLHttpRequest",
    r"new\s+WebSocket",
    r"navigator\.sendBeacon",
    r"EventSource\s*\(",
    r"import\s*\(",
    r"<script[^>]+src=",
    r"<link[^>]+href=",
    r"@import\s",
    r"https?://",
)

REQUIRED_MARKERS = (
    "REDRAFT_ADAPTER",
    "DEMO_BOOTSTRAP",
    "DEMO_SCENARIO_CACHE",
    "DEMO_SCENARIO_LANDSCAPE",
    "Scenario Landscape",
    "league_fallout_v1",
    "displacement_context_v2",
    "reality_vs_rewrite_v1",
    "transparent_win_delta_v1",
    "Directional model, not a prediction.",
    "Rankings inside this sandbox timeline model",
)

# The export is a cache reader. If any of these reappear in the exported
# JavaScript, model math has been re-duplicated outside Python.
BANNED_JS_MODEL_SYMBOLS = (
    "function pyRound(",
    "function buildStandingsDelta(",
    "function buildLeagueFallout(",
    "function buildDisplacement(",
    "function buildImpactCards(",
    "function fitScore(",
    "function buildDemoReport(",
    "function buildScenarioLandscape(",
    "function scoreLandscape(",
    "chaos_score =",
)


def extract_cache(html: str) -> Dict[str, Any]:
    match = re.search(r"^const DEMO_SCENARIO_CACHE = (\{.*\});$", html, re.MULTILINE)
    if not match:
        raise ValueError("DEMO_SCENARIO_CACHE literal not found in export")
    return json.loads(match.group(1))


def extract_landscape(html: str) -> Dict[str, Any]:
    match = re.search(
        r"^const DEMO_SCENARIO_LANDSCAPE = (\{.*\});$", html, re.MULTILINE
    )
    if not match:
        raise ValueError("DEMO_SCENARIO_LANDSCAPE literal not found in export")
    return json.loads(match.group(1))


def audit_landscape(landscape: Dict[str, Any], cache: Dict[str, Any]) -> List[str]:
    """Confirm the embedded landscape is complete, keyed, and cache-backed."""
    problems: List[str] = []
    if landscape.get("landscape_version") != LANDSCAPE_VERSION:
        problems.append(
            f"embedded landscape version {landscape.get('landscape_version')!r} "
            f"!= {LANDSCAPE_VERSION!r}"
        )

    insights = landscape.get("insights") or []
    meta = landscape.get("meta") or {}
    insight_ids = [row.get("id") for row in insights if isinstance(row, dict)]
    if insight_ids != list(INSIGHT_ORDER):
        problems.append(
            f"embedded landscape insight ids {insight_ids!r} != {list(INSIGHT_ORDER)!r}"
        )
    if meta.get("insight_count") != len(INSIGHT_ORDER):
        problems.append(
            f"embedded landscape insight_count {meta.get('insight_count')!r} "
            f"!= {len(INSIGHT_ORDER)}"
        )

    cache_keys = set(cache.get("scenario_keys") or [])
    board = set((cache.get("meta") or {}).get("player_ids") or [])
    for insight in insights:
        if not isinstance(insight, dict):
            problems.append("embedded landscape contains a non-object insight")
            continue
        key = insight.get("scenario_key")
        if key not in cache_keys:
            problems.append(f"landscape insight {insight.get('id')!r} has unknown key {key!r}")
            continue
        try:
            player_ids = parse_scenario_key(key)
        except ValueError as exc:
            problems.append(str(exc))
            continue
        picks = insight.get("picks") or []
        if len(picks) != 3:
            problems.append(f"landscape insight {insight.get('id')!r} missing pick rows")
            continue
        for pick, player_id in zip(picks, player_ids):
            if pick.get("player_id") != player_id:
                problems.append(
                    f"landscape insight {insight.get('id')!r} pick rows disagree with scenario key"
                )
                break
            if player_id not in board:
                problems.append(
                    f"landscape insight {insight.get('id')!r} references off-board player {player_id!r}"
                )
        confidence = insight.get("confidence")
        if confidence not in CONFIDENCE_BANDS:
            problems.append(
                f"landscape insight {insight.get('id')!r} has illegal confidence {confidence!r}"
            )

    try:
        on_disk = load_scenario_landscape()
    except FileNotFoundError as exc:
        problems.append(str(exc))
        return problems
    if landscape != on_disk:
        problems.append("embedded landscape does not match data/generated scenario-landscape.json")

    return problems


def audit_cache(cache: Dict[str, Any]) -> List[str]:
    """Check the embedded cache is complete, keyed sanely, and readable."""
    problems: List[str] = []

    if cache.get("cache_version") != CACHE_VERSION:
        problems.append(
            f"embedded cache version {cache.get('cache_version')!r} != {CACHE_VERSION!r}"
        )

    meta = cache.get("meta") or {}
    encoding = cache.get("encoding") or {}
    keys = cache.get("scenario_keys") or []

    if encoding.get("name") != ENCODING_NAME:
        problems.append(f"unexpected cache encoding: {encoding.get('name')!r}")
    for table in ("nodes", "key_tuples", "roots"):
        if not encoding.get(table):
            problems.append(f"embedded cache missing/empty encoding table: {table}")

    # player_count is self-reported, so derive the bar from the board itself —
    # and cross-check that board against the live curated pack when available.
    board = meta.get("player_ids") or []
    if len(board) != len(set(board)):
        problems.append("embedded cache board repeats a player id")
    if meta.get("player_count") != len(board):
        problems.append(
            f"embedded cache player_count {meta.get('player_count')!r} "
            f"disagrees with {len(board)} board ids"
        )
    try:
        live_board = board_player_ids(load_data_pack())
    except Exception as exc:  # pragma: no cover - missing pack in a stripped tree
        live_board = None
        problems.append(f"could not load curated board for audit cross-check: {exc}")
    if live_board is not None and board != live_board:
        problems.append(
            "embedded cache player_ids do not match the curated 2020 board "
            f"(cache has {len(board)}, pack has {len(live_board)})"
        )

    expected = expected_scenario_count(len(board) if live_board is None else len(live_board))
    if len(keys) != expected or meta.get("scenario_count") != expected:
        problems.append(
            f"embedded cache holds {len(keys)} scenarios "
            f"(meta says {meta.get('scenario_count')}), expected {expected}"
        )
    if len(set(keys)) != len(keys):
        problems.append("embedded cache has duplicate scenario keys")
    if len(encoding.get("roots") or []) != len(keys):
        problems.append("embedded cache root count does not match scenario key count")

    baseline = meta.get("baseline_scenario_key")
    if not baseline or baseline not in set(keys):
        problems.append(f"baseline reality scenario missing from cache: {baseline!r}")

    if problems:
        return problems

    # The artifact only matters if a report actually comes back out of it.
    try:
        picks = parse_scenario_key(baseline)
    except ValueError as exc:
        return [str(exc)]
    if len(set(picks)) != len(picks):
        problems.append(f"baseline scenario key repeats a player: {baseline!r}")

    root = encoding["roots"][keys.index(baseline)]
    try:
        envelope = decode_document(encoding, root)
    except Exception as exc:  # pragma: no cover - corrupt cache
        return [f"embedded cache failed to decode baseline scenario: {exc}"]

    if not envelope.get("ok") or not isinstance(envelope.get("report"), dict):
        problems.append("embedded cache baseline envelope is not a successful report")
        return problems

    report = envelope["report"]
    for key in REQUIRED_TOP_LEVEL:
        if key not in report:
            problems.append(f"cached report missing required section: {key}")

    for row in (report.get("source_status") or {}).get("factual_sources") or []:
        if row.get("url"):
            problems.append(f"source URL leaked into export: {row.get('name')}")

    return problems


def audit(path: Path) -> List[str]:
    problems: List[str] = []
    if not path.exists():
        return [f"missing export: {path}"]

    html = path.read_text(encoding="utf-8")

    for pattern in NETWORK_PATTERNS:
        for hit in re.finditer(pattern, html, re.IGNORECASE):
            line = html.count("\n", 0, hit.start()) + 1
            problems.append(f"network reference {pattern!r} at line {line}")

    for marker in REQUIRED_MARKERS:
        if marker not in html:
            problems.append(f"missing required marker: {marker}")

    lowered = html.lower()
    for phrase in BANNED_PHRASES:
        if phrase.lower() in lowered:
            problems.append(f"over-claim phrase shipped in export: {phrase!r}")

    for symbol in BANNED_JS_MODEL_SYMBOLS:
        if symbol in html:
            problems.append(
                f"duplicated model math shipped in export JavaScript: {symbol!r}"
            )

    try:
        cache = extract_cache(html)
    except ValueError as exc:
        problems.append(str(exc))
        return problems

    problems.extend(audit_cache(cache))

    try:
        landscape = extract_landscape(html)
    except ValueError as exc:
        problems.append(str(exc))
        return problems

    problems.extend(audit_landscape(landscape, cache))
    return problems


def main() -> int:
    path = Path(sys.argv[1]) if len(sys.argv) > 1 else DEFAULT_EXPORT
    problems = audit(path)
    if problems:
        print(f"Offline export audit FAILED for {path}")
        for problem in problems:
            print(f"  - {problem}")
        return 1
    size_kb = path.stat().st_size / 1024
    html = path.read_text(encoding="utf-8")
    cache = extract_cache(html)
    landscape = extract_landscape(html)
    print(f"Offline export audit PASSED for {path}")
    print(f"  - {size_kb:.0f} KB, single file, zero network references")
    print(
        f"  - {cache['meta']['scenario_count']} precomputed scenarios, "
        "no model math in JavaScript"
    )
    print(
        f"  - {landscape['meta']['insight_count']} scenario landscape insights embedded"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
