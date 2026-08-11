# Team Intelligence Pack (2020 → 2026 offseason)

Companion research corpus for Results Brain expansion. **Not** a live lead-scoring input in this phase.

## Purpose

Help the newsroom understand, per franchise:

- what the organization was trying to build;
- which players mattered beyond box scores;
- which draft choices created later trades, contracts, rivalries, identities, and windows;
- how removing a player breaks historical dependencies;
- how media, locals, analytics writers, and fans understood events then and later;
- which claims are facts vs characterizations vs inferences vs projections.

## Layout

| Path | Role |
|------|------|
| `index.json` | 30-team coverage index |
| `teams/<team_id>.json` | One validated franchise record |
| `calibration/` | Human calibration synthesis (raw, normalized, doctrine, fixtures) |
| `meta/reaction-taxonomy.json` | Audience lanes + reaction timing |
| `meta/source-quality-taxonomy.json` | Source-quality fields |
| `meta/story-patterns.json` | Reusable consequence patterns |
| `source-intake/` | Keegan watchlist intake |

## Build / audit

```bash
python3 tools/build_team_intelligence_audit.py
python3 tools/build_team_intelligence_audit.py --check
```

Writes `data/generated/redraft2020/team-intelligence-coverage-audit.json`.

## Rules

- Static local JSON only (network-free runtime/export).
- New `story_seeds` stay `inactive` / `may_lead: false` as research ledger entries.
- Narrow live activation uses reviewed editorial-event-chains after calibration; see `calibration/editorial-doctrine-v1.md`.
- Do not invent exact alternate trades, destinations, titles, Finals, or ring counts as facts.
- Prefer extending existing Results Brain candidate classes over taxonomy bloat.
- Depth is honest: Priority A = deep; Priority B = verified league-context skeleton.

See `docs/team-intelligence-schema.md` for the full architecture decision.
