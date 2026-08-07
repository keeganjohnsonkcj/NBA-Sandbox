# Logic

Lightweight modules for **Redraft Lab: 2020** (first branch under the NBA Sandbox umbrella). Directional heuristic fallout — **not** a simulation engine. Not a multi-lab framework. No live APIs. No LLM calls.

```txt
scenario → draft-diff → assumptions → deterministic mock report + win-delta fallout
```

## Implementation package

Importable Python package (stdlib only):

`logic/redraft2020/`

| Module | Role |
|--------|------|
| `data_pack.py` | Load static JSON under `data/` |
| `scenario.py` | Validate / normalize Top 3 scenarios |
| `draft_diff.py` | Deterministic Top 3 vs reality diff |
| `assumptions.py` | Locked assumption manifesto |
| `knowledge.py` | Accessors for hand-authored knowledge (model assumptions stay `verified=false`) |
| `mock_report.py` | Deterministic TimelineReport prose |
| `win_delta.py` | Transparent standings fallout (not a sim engine) |
| `displacement.py` | Value-removed-elsewhere context |
| `league_fallout.py` | 2025 League Fallout Dashboard payload |
| `report_schema.py` | Caps + `validate_timeline_report` |
| `report_generator.py` | Diff → mock report → schema validation |
| `pipeline.py` | Scenario → draft diff |
| `scenario_cache.py` | Scenario Engine v2 — precompute all 2,730 Top 3 reports for the offline export |
| `scenario_landscape.py` | Scenario Landscape v1 — rank compact insight cards from the scenario cache |
| `cli.py` | CLI (`--diff-only` or default report envelope) |

**This package is the authoritative generator.** The local app calls it per request; the offline
export ships its precomputed output (`scenario_cache.py` →
`data/generated/redraft2020/top3-scenario-cache.json`, plus
`scenario_landscape.py` → `scenario-landscape.json`). No model math is reimplemented in
JavaScript.

Hyphenated folders (`scenario-builder/`, etc.) keep product docs; code lives in `redraft2020/` so imports stay simple.

## Run

From repo root:

```bash
python3 -m logic.redraft2020.cli logic/examples/sample_top3_scenario.json
python3 -m logic.redraft2020.cli --diff-only logic/examples/sample_top3_scenario.json
python3 -m unittest discover -s logic/tests

# rebuild the precomputed scenario cache (~20s) / verify it is current
python3 tools/build_scenario_cache.py
python3 tools/build_scenario_cache.py --check

# derive / verify Scenario Landscape from the cache
python3 tools/build_scenario_landscape.py
python3 tools/build_scenario_landscape.py --check

# recommended pre-publish path
python3 tools/quality_gate.py
```

## Explicit non-goals (current milestones)

External LLM · live APIs · season simulation · Lottery mode · accounts/sharing/trades/cap · other years
