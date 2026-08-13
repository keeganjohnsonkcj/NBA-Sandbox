# 2020 Team Intelligence Pack — Architecture & Schema

**Status:** Research corpus v1.1 (Results Brain expansion phase)  
**Horizon:** 2020 Draft through 2026 offseason (editorial/historical)  
**Standings model:** Unchanged; still locked through 2024–25  
**Activation:** New story seeds remain `inactive` / `may_lead=false`; live spines activate only via reviewed editorial-event-chains after calibration  
**Depth honesty:** `deep` / `researched` / `scaffold` / `skeleton` — schema completeness ≠ research depth  
**Calibration:** `data/teams/intelligence/calibration/` — raw human responses, normalized judgments, editorial doctrine, evidence matrix, fixtures

## Architecture decision

### Why a companion pack

Results Brain v2 already has strong, narrow companions:

| Existing artifact | Job |
|-------------------|-----|
| `impact-model.json` | Numerical / tier inputs for win-delta |
| `historical-ripples.json` | Compact erasure events for lead candidates |
| `editorial-context.json` | Time-scoped human/org characterizations |
| `editorial-event-chains.json` | Dated causal spines that may assemble hero packages |
| `top3-context.json` / `timeline-context.json` | Short pre-draft / window labels for prose |
| `verification-notes.json` | Source registry + dataset trust policy |

Stuffing large qualitative team timelines into impact-model or ripple rows would:

1. Break the numerical/editorial separation.
2. Make reviews unreadable.
3. Tempt the engine to treat research notes as live lead weights.

**Decision:** store a **Team Intelligence Pack** under `data/teams/intelligence/` as companion research data. It does **not** retune lead-story weights and is **not** loaded into `lead_story` / `editorial_brain` scoring in this phase.

### File layout

```text
data/teams/intelligence/
  README.md
  index.json                          # coverage index for all 30 teams
  calibration/                        # human calibration synthesis (not live weights)
    human-responses-v1.1.1-raw.md
    normalized-results-v1.1.1.json
    editorial-doctrine-v1.md
    calibration-audit-v1.1.1.md
    evidence-matrix-v1.json
    fixtures-v1.1.1.json
  meta/
    reaction-taxonomy.json            # audience lanes + reaction timing
    source-quality-taxonomy.json      # inspectable source-quality fields
    story-patterns.json               # reusable consequence patterns (not headlines)
  teams/<team_id>.json                # one validated record per franchise
  source-intake/
    GUIDE.md                          # nontechnical intake instructions
    watchlist-template.json
    watchlist.json                    # Keegan-supplied rows (may be sparse)
```

Builder-owned audits (regenerable; do not hand-edit as source of truth):

```text
data/generated/redraft2020/team-intelligence-coverage-audit.json
data/generated/redraft2020/team-intelligence-source-audit.json
```

The source audit records offline URL verification statuses for intelligence sources. Quality gate checks freshness/consistency of the checked-in audit; it does not fetch URLs at runtime.

Human-facing reports:

```text
docs/reports/team-intelligence-opportunity-report.md
docs/reports/human-calibration-packet-team-intelligence-v1.1.1.md
docs/reports/team-intelligence-calibration-manual-checklist-v1.1.1.md
```

### Relationship to Results Brain v2

```text
Team Intelligence Pack (research ledger + newsroom notes)
        │
        │  human calibration → doctrine + evidence matrix
        ▼
editorial-context / editorial-event-chains / historical-ripples
        │
        ▼
editorial_brain + lead_story  →  hero_package
```

After calibration synthesis:

- Keep `story_seeds[].status = "inactive"` and `may_lead = false` unless an explicit separate activation flips them.
- Narrow live activation uses reviewed `editorial-event-chains.json` spines only (Haliburton identity braid, Edwards Minnesota identity, GSW–Bane bridge; Avdija Portland remains research-gated).
- Gold A Maxey→Philly→2026 LeBron remains locked.
- Do not invent alternate destinations outside the user-selected Top 3.
- Do not declare invented titles, Finals, or ring counts as fact.

### Reuse conventions

- Team IDs match `franchise-index.json`.
- Claim tiers match Results Brain v2: `fact` | `sourced_characterization` | `strong_inference` | `editorial_projection`.
- Source IDs must resolve in `verification-notes.json` (factual_sources or editorial extensions).
- Concise original paraphrases only — no article text.
- Network-free runtime/export: pack is static local JSON.
- Coverage depth is explicit (`deep` / `standard` / `skeleton`) — do not pretend equal research.

## Team record schema

Each `teams/<team_id>.json` contains:

### Identity (`identity`)

| Field | Notes |
|-------|-------|
| `team_id`, `team_name` | Must match franchise index |
| `conference`, `division` | League geography |
| `research_depth` | `deep` \| `researched` \| `scaffold` \| `skeleton` |
| `coverage_status` | `priority_a_round1` \| `priority_a_scaffold` \| `priority_b_league_context` |
| `coverage_dimensions` | Schema completeness vs timeline/human/reaction/source/hinge/calibration readiness |
| `coverage_start`, `coverage_end` | Usually `2020-draft` → `2026-offseason` |
| `competitive_phase_2020` | Controlled label + note |
| `organizational_direction_2020` | What they were trying to build |
| `core_players_2020` | Player IDs or stable name keys |
| `coach_2020`, `decision_makers_2020` | Named roles |
| `public_roster_priorities` | Sourced/public priorities |
| `draft_assets_and_constraints` | Picks, protections, conveying notes |
| `immediate_basketball_needs` | Need list |
| `team_identity_style` | Style / identity note |
| `locker_room_foundation` | Cultural foundation entering 2020 |
| Interpretive claims | Each carries `claim_tier`, `confidence`, `source_ids` |

### Timeline (`timeline_events[]`)

Dated events 2020 → 2026 offseason. Fields:

`event_id`, `date`, `year`, `season_id`, `event_type`, `teams`, `players`, `description`, `source_ids`, `claim_tier`, `certainty`, `required_prior_event_id`, `downstream_event_ids`, `impact_domains`, `counterfactual_candidate`, `lead_eligibility` (`inactive_support_only` \| `inactive_future_lead` \| `support_only` — never auto-live)

### Human context (`human_context[]`)

Time-scoped organizational/human notes with explicit separation:

- `source_said` — direct characterization paraphrase
- `multi_source_agreement` — what independent sources broadly agreed
- `brain_inference` — Results Brain inference
- `editorial_projection` — house projection (if any)
- `cannot_safely_conclude` — hard limits

Never treat a flattering profile as a universal personality fact.

### Hinges (`hinges[]`)

Causal structure, not trivia:

`hinge_id`, `required_prior_facts`, `causal_nodes`, `broken_path`, `teams_reached`, `players_reached`, `immediate_team_impact`, `league_impact`, `long_range_consequence`, `human_organizational_consequence`, `source_ids`, `terminal_claim_tier`, `confidence`, `cannot_safely_conclude`

### Reactions (`reactions[]`)

Audience-scoped responses with timing, sentiment, independence, consensus label, usage limits.

### Story seeds (`story_seeds[]`)

Research-backed pattern instances. Default:

```json
{ "status": "inactive", "may_lead": false, "pattern_id": "...", "recommended_status": "needs_research" }
```

## Controlled vocabularies

See `data/teams/intelligence/meta/` for reaction lanes, source-quality fields, and story patterns.

## Validation invariants

Implemented in `logic/redraft2020/team_intelligence.py`:

1. Unique IDs across events, hinges, reactions, seeds, human-context rows.
2. Valid team/player/event references.
3. Valid claim tiers and coverage statuses.
4. All `source_ids` resolve in the registry.
5. Chronological `required_prior` chains; no loops; no dangling downstream IDs.
6. Potentially lead-worthy material cannot rest solely on generic hub sources.
7. Consensus reactions require multiple independent sources (or must be labeled weaker).
8. No projection labeled as `fact`.
9. No unsupported universal personality claims (`universal_trait: true` forbidden).
10. Coverage-status honesty: skeleton packs must declare major gaps.
11. No network URLs required at runtime.
12. No invented exact alternate trade/destination/title/Finals/ring claims marked as `fact`.

## Non-goals (this phase)

- Retuning lead-story weights or diversity penalties
- Suppressing Maxey / changing Gold A
- Making new chains lead-eligible
- Results UI redesign
- Reopening numerical standings horizon
- Committing / pushing / opening a PR
