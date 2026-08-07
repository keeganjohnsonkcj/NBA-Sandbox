# Players data

Curated selectable board and knowledge inputs for **Redraft Lab: 2020** Top 3 Rewrite.

## Files

| File | Contains | Kind |
|------|----------|------|
| `2020/curated-board.json` | All 15 locked board players | Mixed fact + assumption |
| `2020/impact-model.json` | Impact tiers, scores, identity value | Internal model assumption |
| `2020/displacement.json` | Real-world path + Value Removed v2 judgments | Mixed fact + assumption |
| `2020/archetypes.json` | Basketball Brain role profiles | Internal model assumption |

## Curated-board fields

**Source-backed identity (`fact_fields`):**

- `player_id`, `name`, `position`
- `original_pick`, `original_team_id` / `original_team_name`

**Internal model assumptions (`assumption_fields`):**

- `archetype_tags`
- `pre_draft_profile`
- `real_world_outcome_summary` (interpretive prose through **2022–23**)
- optional `draft_night_note` (e.g. Bane)

Row-level `verified` stays **false** because assumption fields share the object. Identity facts are still listed under `verified_fields` in `data/sources/verification-notes.json`.

## Rules

- Only these 15 ids may appear in picks 1–3
- Static local data — **no live APIs**
- Impact scores, displacement value tiers, and fit-driven win effects are **not** historical facts

## Status

Knowledge Layer Pass v1 — identity facts source-backed; profiles/scores/judgments remain assumptions.

Basketball Brain v1 — `archetypes.json` feeds deterministic fit explanations; still `verified=false`.

Value Removed v2 — `displacement.json` adds role, value type, path-removed summary, why-it-mattered, tags, and direct/downstream labels for Ripple Effects.
