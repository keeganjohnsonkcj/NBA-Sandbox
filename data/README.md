# Data

**Static local data pack** for **Redraft Lab: 2020** (first branch under the NBA Sandbox umbrella).

## Principles

- **Source-backed historical facts** and **internal model assumptions** both live here — labeled separately
- Assumptions about product rules also live in `docs/mvp-decisions.md`; speculation only in schema-validated reports
- **No live APIs** at runtime — local files only
- Reference sources (Basketball Reference, NBA.com, RealGM, carefully scoped Wikipedia) may be used while **building/checking** the pack
- Registry of citations and dataset confidence: `sources/verification-notes.json`

## What `verified` means

| Flag | Meaning |
|------|---------|
| `verified: true` | Reviewed static input whose listed fields are historical / source-backed facts, with a clear source trail. Does **not** certify alternate-timeline claims. |
| `verified: false` | Contains internal model assumptions, interpretive summaries, or mixed fact+judgment fields that must not be presented as sourced historical fact. |

Model assumptions can still be useful: they power a **transparent directional heuristic overlay**. They remain uncertain on purpose.

## Fact vs assumption (after Knowledge Layer Pass v1)

| Kind | Examples | Typical flag |
|------|----------|--------------|
| Source-backed historical fact | Picks 1–14 outcomes, draft slot ownership, 2024–25 standings, franchise conference index | `verified: true` |
| Mixed fact + assumption | Curated-board identity + profiles; displacement path + value-lost tier | row/dataset `verified: false` with `verified_fields` listed |
| Internal model assumption | Impact scores, fit tags, timeline windows, consensus blurbs, win deltas, fallout estimates | `verified: false` |

Runtime and export still read **static local JSON only**. Source review is authoring-time only.

## Pack index

See `pack-meta.json` for file list and verification status.

| Path | Contents |
|------|----------|
| `drafts/2020/picks.json` | Fixed pick slots 1–14 + holding teams + editable flags |
| `drafts/2020/meta.md` | Slot-file notes + verification checklist |
| `drafts/2020/consensus.json` | Interpretive class consensus (assumption) |
| `reality/2020/actual-draft.json` | Real player selected at picks 1–14 |
| `reality/2020/sources.md` | Reality verification policy |
| `players/2020/curated-board.json` | Locked 15-player Top 3 selectable board (mixed) |
| `players/2020/impact-model.json` | Hand-authored impact scores (assumption) |
| `players/2020/displacement.json` | Path facts + value-lost judgments (mixed) |
| `teams/2020/top3-context.json` | Summer/pre-draft context for MIN / GSW / CHA (assumption) |
| `teams/2020/fit-tags.json` | Fit vocabulary (assumption) |
| `teams/timeline-context.json` | Franchise window labels (assumption) |
| `teams/franchise-index.json` | Shared 30-team conference index |
| `standings/` | Shared actual East/West standings 2020-21…2024-25 |
| `sources/verification-notes.json` | Citation registry + dataset confidence |
| `generated/` | **Build products — do not hand-edit** (see below) |

## Generated data

`generated/redraft2020/` holds build products only:

| File | Role |
|------|------|
| `top3-scenario-cache.json` | Python-generated report envelopes for all `15 × 14 × 13 = 2,730` valid Top 3 scenarios |
| `scenario-landscape.json` | Compact Scenario Landscape v1 insight cards ranked from that cache |

Both are reproducible from the hand-authored files above plus `logic/redraft2020/`. They contain no
facts that are not already sourced here, and they introduce no new model math beyond ranking cached
fields.

```bash
python3 tools/build_scenario_cache.py                 # rebuild cache
python3 tools/build_scenario_cache.py --check         # verify cache is current
python3 tools/build_scenario_landscape.py             # rebuild landscape
python3 tools/build_scenario_landscape.py --check     # verify landscape is current
python3 tools/quality_gate.py                         # recommended pre-publish path
```

The offline export embeds both files so the shipped HTML never recomputes the model or landscape
rankings in JavaScript. Format docs: `docs/data-model.md`.

## Status

**Knowledge Layer Pass v1** — baseline draft, franchise, and **2024–25** standings facts are reviewed static inputs; **2020–21…2023–24** standings are unverified provisional baselines; impact/fit/displacement/consensus remain clearly labeled internal model assumptions.
