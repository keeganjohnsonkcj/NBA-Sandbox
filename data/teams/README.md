# Teams data

Franchise context for Franchise Impact **prose** (≤3 teams per report).

## Files

| File | Contains | Kind |
|------|----------|------|
| `2020/top3-context.json` | Minnesota, Golden State, Charlotte pre-draft context | Internal model assumption |
| `2020/fit-tags.json` | Fit vocabulary for Top 3 holders | Internal model assumption |
| `2020/environments.json` | Basketball Brain team need / runway profiles | Mixed fact + assumption |
| `timeline-context.json` | 2020 vs 2025 window/identity labels | Internal model assumption |
| `franchise-index.json` | 30-team conference index | Source-backed fact |
| `intelligence/` | 2020→2026 Team Intelligence Pack (companion research corpus) | Mixed fact + characterization + inactive seeds |

## Team Intelligence Pack

Companion research for Results Brain expansion (`docs/team-intelligence-schema.md`).

- One record per franchise under `intelligence/teams/<team_id>.json`
- Priority A = deep; Priority B = verified league-context skeleton
- Story seeds stay `inactive` / `may_lead=false` until human calibration
- Not loaded into live lead-story scoring in this phase
- Audit: `python3 tools/build_team_intelligence_audit.py`

## Per-team fields (`top3-context`)

- Identity: `team_id`, `team_name`, `draft_pick_held_2020` (aligned with source-backed slots)
- Assumptions: `roster_direction_2020`, `team_need_at_draft`, `development_environment`,
  `why_real_pick_made_sense`, `timeline_changing_player_profile`, building-direction prose
- `source_notes`, `verified` (false — interpretive context)

## Rules

- Static local data — **no live APIs**
- Not a scorecard or all-30 model
- Context describes franchises **entering the Nov 2020 draft**

## Status

Knowledge Layer Pass v1 — franchise index verified; Top 3 context / fit / timeline remain assumptions.

Basketball Brain v1 — `environments.json` covers Top 3 plus a few displacement destinations; not all-30.

Team Intelligence Pack v1 — all-30 coverage with honest depth labels; research corpus only.
