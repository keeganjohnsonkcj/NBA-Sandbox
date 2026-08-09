# Data model (conceptual)

**Status:** Aligned to locked MVP (`docs/mvp-decisions.md`). Static local files only — **no live APIs**.

## Draft year

| Field | Notes |
|-------|--------|
| `id` | `2020` |
| `ui_title` | `Redraft Lab: 2020` |
| `status` | `mvp` |

## Draft pick

| Field | Notes |
|-------|--------|
| `year` | 2020 |
| `pick_number` | Overall pick |
| `team_id` | Team holding pick in real history (**fixed**) |
| `round` | 1 or 2 |
| `editable_in_mvp` | `true` only for 1–3 |
| `show_readonly_context` | `true` for picks 4–14 |

## Player (curated board)

Locked selectable set (15):

Anthony Edwards, James Wiseman, LaMelo Ball, Patrick Williams, Isaac Okoro, Onyeka Okongwu, Killian Hayes, Obi Toppin, Deni Avdija, Devin Vassell, Tyrese Haliburton, Aaron Nesmith, Cole Anthony, Tyrese Maxey, Desmond Bane.

| Field | Notes |
|-------|--------|
| `id` | Stable id |
| `name` | Display name |
| `on_curated_board` | `true` for the 15 above |
| `position` | Coarse labels (implementation detail) |
| `bio_facts` | Short historical facts only |

## Team

| Field | Notes |
|-------|--------|
| `id` | Franchise id |
| `name` | Display name |
| `2020_context` | Light summer-2020 snapshot for teams holding picks 1–3 (minimum) |

## Real-world outcome

| Field | Notes |
|-------|--------|
| `pick_number` | |
| `player_id` | Actual selection |
| `source` | Citation note (BR / NBA.com/stats / RealGM / Wikipedia, etc.) |
| `verified` | Hand-checked flag / date |

Minimum for editor: reality for picks **1–14**. Full draft order optional beyond that.

## Alternate draft result (scenario)

| Field | Notes |
|-------|--------|
| `scenario_id` | |
| `mode` | `top3` |
| `selections[]` | `{ pick_number: 1|2|3, player_id }` from curated board |

## Draft diff (deterministic)

See `docs/report-schema.md` (`WhatChanged`). Code-only.

## Timeline report

See `docs/report-schema.md` (`TimelineReport`). Horizon string covers dossier through 2022–23 **and** standings fallout through 2024–25.

## Scenario cache (Scenario Engine v2)

**Generated artifact — do not hand-edit:** `data/generated/redraft2020/top3-scenario-cache.json`
Builder: `tools/build_scenario_cache.py` · Module: `logic/redraft2020/scenario_cache.py`

**Python is the authoritative scenario/report generator.** The cache is every report Python can
produce for this lab, precomputed once, so the offline export can *read* reports instead of
recomputing them in JavaScript. It is not a new model and it changes no numbers — it is the same
directional heuristic overlay, serialized.

15 curated players over 3 editable picks, ordered and without duplicates, is
`15 × 14 × 13 = 2,730` scenarios. Every one is present.

### Scenario key

The ordered Top 3, written longhand — position in the key is the pick number:

```
p1=<player_id>|p2=<player_id>|p3=<player_id>
p1=anthony-edwards|p2=james-wiseman|p3=lamelo-ball    # baseline reality
```

Boring on purpose: readable in a diff, stable across rebuilds, and trivially rebuildable from the
three selected player ids in JavaScript. Scenario ordering in the file is
`itertools.permutations(meta.player_ids, 3)`, and `meta.player_ids` is the curated board sorted by
real draft slot then name — the same order the editor shows.

### Document shape

| Field | Notes |
|-------|--------|
| `cache_version` | `top3-scenario-cache-v1` |
| `meta` | generator id, mode/year, editable picks, key format, board ids, scenario count, baseline key, pack verification status, encoding name, honesty notes |
| `scenario_keys[]` | 2,730 keys in stable order |
| `encoding` | the interned report envelopes (below) |

Each cached value is a complete report envelope — `ok`, `generator`, `draft_diff_ok`, `report`,
`validation` — exactly what the local report route returns, so the shared renderer sees one schema.
Two differences, both deliberate: `report.scenario_id` is the scenario key, and source URLs are
stripped from `report.source_status` so an offline file cannot imply a live fetch.

### Wire format: `structural-intern-v1`

2,730 full envelopes are ~344 MB of JSON, which is not shippable in a single HTML file. They
overlap heavily, though — same methodology block, same source status, mostly the same standings
rows. So the cache stores them **hash-consed**: every distinct sub-value appears in a node table
once and is referenced by integer index. Lossless, model-agnostic, ~4.3 MB, and roughly 20 lines
to rehydrate on either side (`decode_document` in Python, `deref` in `demo-engine.js`).

Node table entries are tagged arrays:

```
[0, value]                          scalar (string / number / bool / null)
[1, ref, ref, ...]                  array, in order
[2, key_tuple_id, ref, ref, ...]    object, keys from encoding.key_tuples
```

The cache carries **no build-time timestamps** and no machine-local paths, so two
builds of the same source tree are byte-identical. Pack fields that look like dates
(for example `source_status.accessed_date` from `data/sources/verification-notes.json`)
are curated static metadata, not a clock reading at build time.
`tools/build_scenario_cache.py --check` verifies the committed file against a fresh build.

## Scenario Landscape v1

**Generated artifact — do not hand-edit:** `data/generated/redraft2020/scenario-landscape.json`  
Builder: `tools/build_scenario_landscape.py` · Module: `logic/redraft2020/scenario_landscape.py`

Scenario Landscape is a compact insight layer over the full Top 3 scenario cache. It ranks a fixed
set of cards (most chaotic Top 3, biggest franchise winner/loser, largest 2025 conference
reshuffle, most value removed elsewhere, cleanest contender runway, biggest franchise identity
swing) using fields already present on cached report envelopes. It does **not** introduce a new
simulator, title odds, or prediction engine — only “largest movement inside the current transparent
heuristic overlay.”

```bash
python3 tools/build_scenario_landscape.py
python3 tools/build_scenario_landscape.py --check --quiet
```

The offline export embeds the landscape JSON statically (`DEMO_SCENARIO_LANDSCAPE`). JavaScript may
render cards and load the referenced Top 3 into the dropdowns; it must not recalculate landscape
rankings. Recommended pre-publish path: `python3 tools/quality_gate.py`.

## Data verification policy

- Build and edit the pack offline from public references (Basketball Reference, NBA.com, RealGM; Wikipedia only for low-stakes cross-checks).
- Ship/read **local checked files** only at runtime.
- No live API dependency in MVP. No LLM calls in the runtime or the export.
- `tools/collectors/` (`nba_api`, `sportsipy`) are **offline authoring tools only**. They are never
  imported by `logic/`, `app/`, the scenario cache builder, or the export;
  `logic/tests/test_knowledge_layer.py` enforces that boundary.
- `data/generated/` holds build products only. Everything in it is reproducible from
  hand-authored `data/` files plus the Python model — never edited by hand.

### Knowledge Layer Pass v1

Registry: `data/sources/verification-notes.json`.

| `verified` | Meaning |
|------------|---------|
| `true` | Reviewed static input; listed `verified_fields` are source-backed historical facts. Does **not** certify alternate timelines. |
| `false` | Internal model assumption, interpretive summary, or mixed fact+judgment row. Useful for a transparent directional heuristic overlay; still uncertain. |

| `input_kind` | Examples |
|--------------|----------|
| `source_backed_fact` | `actual-draft.json`, `picks.json`, `standings/2024-25.json`, franchise index |
| `mixed_fact_and_assumption` | curated board (identity + profiles); displacement (path + value-lost) |
| `internal_model_assumption` | impact scores, fit tags, timeline windows, consensus, player archetypes |
| `mixed_fact_and_assumption` | curated board; displacement; team environments |

Player impact scores, fit tags, identity shifts, win deltas, displacement judgments, archetypes, and Basketball Brain fit explanations must **not** be marked `verified: true` merely because they are informed by basketball knowledge.

### Basketball Brain v1

| File | Role |
|------|------|
| `data/players/2020/archetypes.json` | Structured role profiles for all 15 curated board players |
| `data/teams/2020/environments.json` | Team need / runway profiles (Top 3 + select destinations) |
| `logic/redraft2020/basketball_brain.py` | Deterministic fit explanations on the report |

Explanation layer only — no new win-delta math, no JS inference, no LLM.

### Value Removed v2

`data/players/2020/displacement.json` + `logic/redraft2020/displacement.py` deepen Ripple Effects:

- path / destination identities remain mixed fact+assumption
- `path_removed_summary`, `why_it_mattered`, `value_type`, tags, and direct/downstream labels are model judgments
- No draft re-sim, no invented replacement trades, no series/title claims

### Lead Story Selector v1

`data/players/2020/historical-ripples.json` + `logic/redraft2020/lead_story.py` rank which consequence leads the dossier:

- exact erased transactions / routing can be `certain`
- franchise-path changes are usually `strong_inference`
- title / drought / free-agent success claims stay `speculative` and non-lead
- editorial calibration: `tools/calibrate_lead_story.py` → `data/generated/redraft2020/lead-story-calibration.md`

### Reality vs Rewrite Board v1

`logic/redraft2020/reality_vs_rewrite.py` builds a compact 3-row Top 3 comparison from the draft diff:

- Reality / Your Timeline labels per pick
- Movement cues only describe Top 3 placement (no cascade into picks 4–14)
- Optional ripple cue points at Value Removed details without duplicating that section

## Explicit non-goals (data)

Live API sync · full metric warehouses as blockers · cap tables · development-physics tables
