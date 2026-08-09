# Redraft Lab: 2020 — standalone demo export

## What this is

`redraft-lab-2020-demo.html` is a **shareable Internal concept demo** of Redraft Lab: 2020.

It is a single HTML file with embedded CSS, JS, and **static** demo data so someone can open it locally without installing anything or running a server.

**Python is the authoritative scenario/report generator.** As of Scenario Engine v2 the export
carries a *precomputed scenario cache* — a Python-generated report envelope for all **2,730**
valid Top 3 scenarios (`data/generated/redraft2020/top3-scenario-cache.json`) — plus Scenario
Landscape v1 (`scenario-landscape.json`), a compact insight layer ranked from that cache.
`demo-engine.js` is a thin cache adapter with no model math and no landscape ranking logic. The
export is therefore a snapshot of Python's output rather than a second implementation of the model.

Same product rules as the local app: **2020 Top 3 only**, **directional heuristic five-year fallout through 2024–25** (not a season simulator), **static local data only**, **no live APIs**, **no LLM calls**, **no accounts / trades / cap / other years**. `nba_api` and `sportsipy` are not used here; they exist only as optional collectors under `tools/collectors/`.

## How to open it

1. Send your brother this file:
   `app/export/redraft-lab-2020-demo.html`
2. He double-clicks it (or opens it in Chrome/Safari/Firefox).
3. No Python, localhost, internet, or build step required.

## What works

- Redraft Lab: 2020 title + Internal concept demo labeling
- Top 3 dropdowns (curated 15-player board) as the primary action, plus Run timeline
- Collapsed **Interesting Scenarios** accordion (Famous forks + Scenario Landscape cards; click to load a Top 3)
- Read-only picks 4–14
- Run timeline → alternate-timeline results (rewrite → verdict → Most Fascinating Scenario → 5-year arc → teams → why → trust)
- Big headline result, biggest winner / biggest loser / most changed identity, compact key metrics
- East and West standings side by side with Home court / Playoff / Play-in / Lottery bands,
  concise row notes (`Warriors 7→2 +7W`, `Hornets 14→15 -6W`, `Wolves 6→8 -2W`), and a
  “Show all 15” toggle
- Season chips for **2020–21 … 2024–25** (default **2024–25**)
- Value removed elsewhere (displacement context) when a pick is pulled off his real path
- Expandable detail: pick-by-pick swing, actual vs adjusted tables, methodology, appendix
- Assumptions / data warnings and the “How this estimate works” transparency note
- Offline-only: no APIs, no logos, no external scripts or links

## How it shares the real UI

The export inlines the same `app/static/app.css` and `app/static/app.js` the local app
serves. The only substitution is the data source: `demo-engine.js` installs
`window.REDRAFT_ADAPTER` over the embedded scenario cache, so the shared renderer never
notices there is no server. The export never includes `api-adapter.js`, which means the
shipped file contains no `fetch` call at all — `tools/audit_export.py` enforces that.

## Scenario Engine v2: how the export gets its reports

Two embedded literals, in this order:

| Literal | Contents |
|---------|----------|
| `DEMO_BOOTSTRAP` | The editor payload: editable picks 1–3, read-only picks 4–14, curated 15-player board, assumptions, disclaimer, landscape pointer. Same shape the local bootstrap route returns, with source URLs stripped. |
| `DEMO_SCENARIO_CACHE` | All 2,730 Python-generated report envelopes, structurally interned. |
| `DEMO_SCENARIO_LANDSCAPE` | Scenario Landscape v1 insight cards derived from the cache. |

`demo-engine.js` does exactly four things, and nothing else:

1. hands `DEMO_BOOTSTRAP` to the shared renderer
2. validates the selected picks client-side (duplicates, board membership, all three filled)
3. builds the scenario key — `p1=<player_id>|p2=<player_id>|p3=<player_id>`
4. rehydrates the cached envelope for that key and returns it

There is deliberately **no** JavaScript copy of the win-delta, fit, displacement, impact-card,
standings-sorting, or league-fallout-prose logic. That duplication used to be the main source of
local-vs-export drift, and `tools/audit_export.py` now fails the build if those functions
reappear in the shipped file. See `docs/data-model.md` for the cache format.

## What is intentionally rough

- Win deltas are a transparent directional heuristic overlay / static standings adjustment — plausible simulated timelines, **not** a game-by-game season engine or prediction oracle
- Baseline draft facts and **2024–25** standings are reviewed static inputs; **2020–21 through 2023–24**
  standings are unverified provisional baselines; impact scores, fit tags, timelines,
  and displacement value judgments remain hand-authored **`verified=false`** internal model assumptions
- Results page follows a front-office dossier order (Results Page Format Pass v1): verdict → rewrite →
  league fallout → 2025 conference board → ripple/value removed → team dossiers → trust
- Sticky dossier jump nav (Mobile Dossier Scan Pass v1) preserves that hierarchy for long-scroll / mobile reading
- Basketball Brain v1 fit blurbs are embedded in cached reports and rendered by shared `app.js` (no JS inference)
- Value Removed v2 ripple cards use enriched displacement fields from the Python report payload
- Reality vs Rewrite Board v1 compares Real 2020 Board vs Your Timeline for picks 1–3 only (no draft cascade)
- Some knowledge fields are scaffolded in the data pack but are not yet central UI drivers
- The cache covers Top 3 rewrites only; picks 4–14 remain read-only historical context
- No NBA logos / trademarked marks

## Real local app (full version)

From the repo root:

```bash
python3 app/server.py
```

Then open `http://127.0.0.1:8765/`

## Regenerating this HTML

**If the model or the data pack changed, rebuild the scenario cache first** — the export embeds
it verbatim and will otherwise ship stale reports:

```bash
python3 tools/build_scenario_cache.py         # ~20s, writes data/generated/redraft2020/
python3 tools/build_scenario_landscape.py     # derive landscape from the cache
python3 app/export/build_demo_html.py         # or the wrapper: build_export.py
python3 tools/audit_export.py
```

If only UI copy or CSS changed, the cache/landscape are still valid and you can skip the first
two steps. `build_demo_html.py` fails with a clear message if either generated file is missing.

Everything at once, including `dist/index.html` and the zip:

```bash
python3 tools/build_release.py --rebuild-cache
# or, if the cache/landscape are already current:
python3 tools/build_release.py
```

Recommended pre-publish path:

```bash
python3 tools/quality_gate.py
```

Default release builds verify the on-disk scenario cache and landscape against fresh rebuilds
before embedding them. Pass `--skip-cache-check` / `--skip-landscape-check` only when you
intentionally trust artifacts you just built.

The audit fails on any network reference (`fetch`, `XMLHttpRequest`, external `src`/`href`,
`http(s)://`), any banned over-claim phrase, a leaked source URL, an incomplete or unreadable
scenario cache, a missing/stale landscape embed, or duplicated model math in the exported
JavaScript.

## Source and Model Notes

The standalone HTML includes methodology and Facts vs Assumptions sections. Source URLs are kept
in the repo source registry but stripped from both the bootstrap payload and every cached report,
so the file has no internet dependency and cannot imply a live fetch. No live APIs and no LLM
calls are involved at build time or at read time. The builder is `build_demo_html.py`;
`build_export.py` is a compatibility wrapper for audit/checklist commands.
