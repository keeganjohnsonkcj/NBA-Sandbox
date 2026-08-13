# App — Redraft Lab: 2020

Minimal **local** UI for the first NBA Sandbox branch. Wired to the existing Python logic (`deterministic_mock_v1`).

This surface is **Redraft Lab: 2020 only**: a **directional heuristic five-year fallout dashboard** (through **2024–25**), not a true season simulator. Runtime reads **static local JSON** only. There are **no live APIs**, **no LLM calls**, **no accounts**, **no trades/cap engine**, and **no other draft years**.

## Run locally

From the repo root:

```bash
python3 app/server.py
```

Then open:

**http://127.0.0.1:8765/**

Optional custom port:

```bash
python3 app/server.py 9000
```

## What it does

1. Loads the static 2020 data pack (including the hand-authored knowledge layer; inputs currently `verified=false`)  
2. Lets you rewrite picks 1–3 from the curated 15-player board  
3. Shows picks 4–14 as read-only context  
4. Calls `build_timeline_report_from_scenario` (deterministic mock + win-delta fallout)  
5. Renders the schema-validated report as the **2025 League Fallout Dashboard**  

Core dossier prose is anchored through **2022–23**; standings fallout uses seasons **2020–21 … 2024–25**. Some knowledge fields are scaffolded in the pack/payload and are not yet central UI drivers.

## API (local only)

These endpoints are served by the local Python process from static files. They are **not** live NBA/stats APIs.

| Method | Path | Purpose |
|--------|------|---------|
| GET | `/api/bootstrap` | Board, Top 3 defaults, read-only 4–14, assumptions |
| POST | `/api/report` | `{ "selections": [ {pick_number, player_id}, ... ] }` → report envelope |

The local server keeps generating reports on demand — it is the authoritative path, and running it
live is the simplest, safest option. The offline export cannot do that, so it reads a precomputed
cache of the same Python output instead; `logic/tests/test_scenario_cache.py` asserts the two agree
on everything the dashboard renders.

The exported HTML contains neither of these paths. It is a plain file with no server behind it.

Optional offline collectors (`nba_api`, `sportsipy`) live under `tools/collectors/` only. This app never imports them.

## Explicit non-goals (still)

- Live APIs · LLM calls · accounts · social-network sharing · trades · salary cap · full season simulation · other years · multi-lab shell · polished design system  

## Files

- `server.py` — tiny stdlib HTTP server  
- `static/index.html` · `app.css` — page shell and styles  
- `static/app.js` — the dashboard renderer, shared by the local app and the offline export  
- `static/api-adapter.js` — local-only data source; the **only** file that calls `fetch` (to this server)  
- `static/demo-engine.js` — offline data source for the export; installs the same adapter interface over the embedded 2,730-scenario cache. Validates picks, builds the scenario key, returns the cached envelope — **no model math**  
- `export/` — standalone HTML builder + shareable demo (see `export/README.md`)  

`app.js` never talks to the network. It reads whatever `window.REDRAFT_ADAPTER` was
installed before it loaded, which is why the exported HTML can ship with zero fetch calls.
