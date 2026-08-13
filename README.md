# NBA Sandbox

**NBA Sandbox** is the **internal codename and long-term umbrella vision** for an alternate NBA timeline explorer platform.

**Redraft Lab: 2020** is the **first MVP branch** inside that vision—and the only shippable product surface we are building now. It is not a separate project.

| Layer | Role |
|-------|------|
| **NBA Sandbox** | Internal umbrella / long-term platform vision |
| **Redraft Lab: 2020** | First shippable branch (UI title + current architecture focus) |

Do **not** build generic multi-lab platform infrastructure or other labs yet. Future branches stay in `docs/roadmap.md` and `docs/future-ideas.md` only.

Redraft Lab: 2020 lets you rewrite the 2020 Top 3, then read a **plausible five-year alternate timeline** (standings through **2024–25**) with an outcome-first Results Brain hero that may reference dated editorial/historical consequences through the **2026 offseason**. It is an alternate-history NBA sandbox — not a fantasy league, prediction oracle, or game-by-game sports simulator. Analysis uses a **scenario builder**, **deterministic draft diff**, **static local data pack**, **transparent assumption layer**, and a **deterministic mock report** (`deterministic_mock_v1`) rendered as a **timeline results view** (verdict → rewrite → season arc → team fallout → why → trust).

## Final MVP definition (locked)

| Lock | Value |
|------|--------|
| Umbrella (internal) | **NBA Sandbox** |
| UI title / first branch | **Redraft Lab: 2020** |
| Product branch focus | Redraft Lab only — no other labs in build scope |
| Draft year | 2020 only |
| Rewrite mode | Top 3 Rewrite only |
| Draft order | Fixed |
| Editable picks | 1–3 |
| Read-only context | Picks **4–14** (real outcomes) |
| Player pool | 15-name curated board (see `docs/mvp-decisions.md`) |
| Horizon | Dossier prose through **2022–23**; **five-year standings fallout through 2024–25**; editorial consequence context through the **2026 offseason** (no 2025–26 standings math) |
| Movement | Stay-with-drafter; **no exceptions** |
| Data | Static local JSON in app and export — **no live APIs at runtime** |
| Report | Schema-validated deterministic mock → **2025 League Fallout Dashboard** |
| Model type | Directional heuristic overlay — plausible simulated timelines OK; **not** a fake-precise game-by-game season engine |
| Franchise Impact | Prose for ≤3 affected teams — not a scorecard |

### How MVP analysis works

1. **Scenario builder** — rewrite picks 1–3 from the curated board  
2. **Deterministic draft diff** — code vs real 2020 Top 3  
3. **Static local data pack** — board, standings, and hand-authored knowledge inputs under `data/`  
4. **Transparent assumption layer** — fixed manifesto (horizon, stay-with-drafter, etc.)  
5. **Deterministic mock report** — schema-validated `TimelineReport` (no LLM calls)  
6. **Win-delta fallout** — simplified deltas + re-sorted standings for a plausible timeline arc, not possession-, injury-, or game-level simulation  

**Python is the authoritative scenario/report generator.** The local app generates reports on
demand. The offline export ships a **precomputed scenario cache** — Python-generated report
envelopes for all `15 × 14 × 13 = 2,730` valid Top 3 scenarios
(`data/generated/redraft2020/top3-scenario-cache.json`) — plus a compact **Scenario Landscape**
insight layer derived from that cache
(`data/generated/redraft2020/scenario-landscape.json`). `app/static/demo-engine.js` is a thin
cache adapter that owns no model math and does not rank landscape cards. Neither path uses live
APIs or LLM calls. See `docs/data-model.md` for the cache/landscape formats and
`app/export/README.md` for the build steps.

### Knowledge layer (current)

After **Knowledge Layer Pass v1**, the static pack separates:

- **Source-backed facts** (`verified=true`) — picks 1–14 outcomes, draft slot ownership, 2024–25 standings, franchise index
- **Internal model assumptions** (`verified=false`) — impact scores, fit tags, timeline windows, consensus blurbs, displacement value judgments, win deltas / fallout estimates
- **Mixed rows** (dataset `verified=false`) — curated-board identity facts plus interpretive profiles; displacement path facts plus value-lost tiers

`verified: true` means a reviewed static input with a source trail — not alternate-timeline certainty. Runtime still reads local JSON only. Details: `data/README.md` and `data/sources/verification-notes.json`. Some fields remain scaffolded for the payload or methodology notes and are **not yet central UI drivers** (for example `why_this_mattered`, second-contract / league-value labels, and draft-consensus blurbs).

**Basketball Brain v1** adds structured archetypes (`data/players/2020/archetypes.json`) and team environments (`data/teams/2020/environments.json`), then Python builds deterministic fit explanations (`fit_summary`, role gain/loss, runway, translation risk) on each material rewrite. That layer explains basketball fit — it does **not** change win-delta math and is not a player simulator.

### Data collection helpers (offline only)

`nba_api` and `sportsipy` are **optional offline collection helpers** under `tools/collectors/`. The runtime app and the standalone export **do not import or call them**. Desired path: collectors → reviewed local JSON → app/export reads static JSON only. See `tools/collectors/README.md` and `requirements-collectors.txt`.

## Intentionally out of scope (MVP)

Lottery Rewrite · other draft years · **other labs / multi-lab platform shell** · accounts · sharing · trades · salary-cap engine · fake-precise full season simulation (game-by-game / injuries / rotations / box scores) · multiplayer · live APIs · LLM calls · numeric franchise scorecards · all-30-team modeling

See `docs/mvp-decisions.md`, `docs/PRD.md`, and `docs/roadmap.md`.

## Folder guide

Folders are scoped to **Redraft Lab: 2020** for now (under the NBA Sandbox umbrella). No generic lab-router or multi-branch app shell.

| Path | Purpose |
|------|---------|
| `docs/` | Umbrella vision + Redraft Lab MVP specs, roadmap, future ideas |
| `data/` | Static 2020 historical + knowledge pack (no live APIs at runtime) |
| `data/generated/` | Build products only — the 2,730-scenario cache and Scenario Landscape. Never hand-edited |
| `logic/` | Scenario builder, draft diff, assumptions, win-delta, deterministic mock report, scenario cache, landscape |
| `prompts/` | Unused LLM prompt drafts only — runtime does not call an LLM |
| `app/` | Local UI + offline export for **Redraft Lab: 2020** |
| `tools/` | Scenario cache/landscape builders, export audit, release build, quality gate |
| `tools/collectors/` | Optional offline data helpers (`nba_api` / `sportsipy`) |
| `design/` | Voice, wireframes, report examples for this branch |

## Current status

**Logic + local UI + offline export available.** Open the app with `python3 app/server.py` → http://127.0.0.1:8765/

The primary surface is picks 1–3 + **Run timeline**. Collapsed **Interesting Scenarios** holds Famous forks (Ball to Minnesota, Warriors skip Wiseman, later stars Top 3) and landscape Top 3 cards — one click loads a rewrite and runs the timeline. Public hosting notes: `docs/demo-hosting.md`.

Rebuild the shareable artifacts:

```bash
python3 tools/build_scenario_cache.py         # only if the model or data pack changed (~20s)
python3 tools/build_scenario_landscape.py     # derive Scenario Landscape from the cache
python3 tools/build_lead_audits.py            # lead-distribution + board-calibration audits
python3 app/export/build_demo_html.py
python3 tools/audit_export.py
# or all of it, including dist/ and the zip (default: verifies cache + landscape freshness):
python3 tools/build_release.py
# force a cache (+ landscape) rebuild:
python3 tools/build_release.py --rebuild-cache
```

Recommended pre-publish command (unit tests → cache check → landscape check → lead-audit check → export audit → release build):

```bash
python3 tools/quality_gate.py
```

Run the tests:

```bash
python3 -m unittest discover -s logic/tests
```

No live APIs, no LLM calls. Draft/franchise facts and **2024–25** standings are reviewed static inputs; **2020–21…2023–24** standings are unverified provisional baselines; model-assumption rows remain `verified=false` on purpose.
