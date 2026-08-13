# Report schema (MVP)

**Status:** Locked + standings fallout extension  
**Umbrella:** NBA Sandbox · **Branch:** Redraft Lab: 2020  
**Generator (current):** `deterministic_mock_v1` (+ `transparent_win_delta_v1` standings overlay)

---

## Top-level object

```txt
TimelineReport
  scenario_id: string
  title_context: "Redraft Lab: 2020"
  horizon: "dossier through 2022-23; standings fallout through 2024-25 (2020-21…2024-25)"
  # Numerical/standings horizon stays above. Editorial consequence context is
  # carried on lead_story.editorial_consequence_horizon (through 2026 offseason).
  material_change: boolean
  confidence: "Medium" | "Low"
  confidence_rationale: string[]          # max 3
  what_changed: WhatChanged
  summary: string                         # max ~120 words
  paths_added: Bullet[]                   # max 3; draft-board additions (not fallout winners)
  paths_forgone: Bullet[]                 # max 3; draft-board paths forgone (not fallout losers)
  butterfly_effects: Bullet[]             # max 3; speculation
  franchise_impact: FranchiseBlurb[]      # max 3
  appendix: { facts, assumptions, speculation }
  standings_delta: StandingsDelta         # required; no-shift stub if unchanged
  basketball_brain: BasketballBrain       # Basketball Brain v1 explanations
  reality_vs_rewrite: RealityVsRewrite    # Reality vs Rewrite Board v1
```

## BasketballBrain (v1)

```txt
BasketballBrain
  model: "basketball_brain_v1"
  trust_label: "Internal model assumption"
  note: string                            # honesty disclaimer
  explanations: BrainExplanation[]        # one per changed Top 3 pick; empty on baseline

BrainExplanation
  team_id, team_name, pick_number
  alt_player_id, real_player_id
  alt_archetype_label, real_archetype_label
  fit_summary, role_gain, role_loss, runway_note
  translation_risk, translation_risk_level  # Low|Medium|High risk label (not title odds)
  basketball_reasons: string[]
  confidence: "Medium" | "Low"            # never exceeds report.confidence
  trust_label: "Internal model assumption"
```

Static inputs: `data/players/2020/archetypes.json`, `data/teams/2020/environments.json`.
Python owns generation (`logic/redraft2020/basketball_brain.py`). JS only renders.

## Displacement / Value Removed (v2)

```txt
DisplacementSection
  model: "displacement_context_v2"
  summary, scope_note, confidence: "Low"
  trust_label: "Internal model assumption"
  conference_landscape_changes: boolean
  entries: DisplacementEntry[]            # empty when no outside-Top-3 pull

DisplacementEntry
  player_id, player_name
  to_pick, to_team_id, to_team_name
  original_pick, original_team_*, eventual_team_*
  real_world_team_id/name, real_world_role
  value_type, lost_value_tier / value_lost_tier
  direct_or_downstream: "direct" | "downstream"
  path_removed_summary, value_lost_summary, why_it_mattered
  basketball_value_tags[], headline, effect_kind
  confidence, confidence_note, trust_label
```

Static input: `data/players/2020/displacement.json`.
Python owns generation (`logic/redraft2020/displacement.py`). JS only renders.

## Lead Story Selector (v2) — Results Brain

`league_fallout.headline` is chosen by deterministic Lead Story Selector, not by max `impact_score`.

```txt
league_fallout.lead_story
  model: "lead_story_v2"
  editorial_consequence_horizon: {
    label, start_year, end_year, note
  }
  lead: LeadCandidate
  candidates: LeadCandidate[]            # inspectable ranking
  invariant_applied: boolean
  representation_gaps: {class, status, note}[]

LeadCandidate
  candidate_id, headline, summary, causal_path
  category, certainty: certain|strong_inference|speculative
  scope: drafting_team|league
  total_score, dimensions{}, bonuses[], penalties[]
  hero_package?: HeroPackage             # present on the selected lead

HeroPackage                              # Python-owned; JS renders only
  kicker: string
  declaration: string                    # outcome-first; mirrors headline
  impact_summary: string
  closing_bow: string|null
  time_span: {start_year, end_year, label}
  impact_domains: string[]
  causal_receipts: Receipt[]             # max 4
    year, label, text
    tier: fact|sourced_characterization|strong_inference|editorial_projection
    source_ids: string[]
  rabbit_holes: RabbitHole[]             # max 3; distinct causal clusters
    title, summary, years[], teams[], players[]
    certainty, impact_domain, candidate_id
  confidence: Medium|Low
  terminal_claim_tier / declaration_claim_tier
    fact|sourced_characterization|strong_inference|editorial_projection
    # Lead claim trust pill; distinct from lead.certainty (historical dependency)
```


Static inputs: `data/players/2020/historical-ripples.json`,
`data/players/2020/editorial-context.json`,
`data/players/2020/editorial-event-chains.json`.
Python owns generation (`logic/redraft2020/lead_story.py`). Winner/loser spotlights remain drafting-team fallout.
Governing questions: (1) which individual consequence has the highest score, (2) does a deeper dated organizational spine outrank a broader restatement, and (3) does the complete rewrite create a larger connected whole-board cascade that is more important than any single consequence? Categories compete; none is automatic. Cascade remains available as supporting context when a deeper spine leads.

## RealityVsRewrite (v1)

```txt
RealityVsRewrite
  model: "reality_vs_rewrite_v1"
  label: "Reality vs Rewrite"
  subtitle: "Top 3 Comparison"
  reality_label / timeline_label
  summary, context_note                 # context_note refuses draft cascade
  rows: CompareRow[3]                   # always picks 1–3

CompareRow
  pick_number, team_id, team_name, team_short
  real_player_id/name, alt_player_id/name
  changed, status_label
  movement_cue: Stayed at pick | Moved within Top 3 | Pulled into Top 3
  real_player_cue: Displaced from Top 3 | Moved within Top 3 | null
  ripple_cue: optional short pointer into Ripple Effects
```

Python owns generation (`logic/redraft2020/reality_vs_rewrite.py`) from the draft diff.
No draft cascade; picks 4–14 stay real-history context only.

## StandingsDelta

```txt
StandingsDelta
  model: "transparent_win_delta_v1"
  seasons: ["2020-21", ... "2024-25"]
  material_standings_shift: boolean
  actual_standings_reference: object      # path + baseline_trust per season (not a second library)
  projected_adjusted_standings: object|null
    # season_id -> { east: StandingRow[15], west: StandingRow[15] }
  affected_team_win_deltas: TeamWinDelta[]
  impact_cards: ImpactCard[]              # UI scan cards; empty when no shift
  final_horizon_standings: FinalHorizon   # 2024-25 quick visual (actual or adjusted)
  playoff_seed_notes: string[]
  unaffected_teams_note: string
  how_this_estimate_works: string[]       # transparency bullets for UI
  uncertainty_notes: string[]
  confidence: "Medium" | "Low"

ImpactCard
  team_id, team_name, conference
  peak_season, peak_win_delta, peak_delta_label
  actual_seed, adjusted_seed
  actual_wins, adjusted_wins
  confidence: "Medium" | "Low"
  uncertainty_note: string

TeamWinDelta.by_season[].components (transparency only)
  alt_season_curve, real_season_curve   # always both; rookies may differ; later seasons repeat the shared multiplier
  # No legacy single season_curve field — win_delta = round(alt_peak×alt_curve − real_peak×real_curve) (clamped)


FinalHorizon
  season_id: "2024-25"
  note: string                            # not-a-simulation disclaimer
  east / west: HorizonRow[15]
    # seed, team_id, team_name, wins, losses,
    # actual_seed, actual_wins, actual_losses, win_delta, affected
```

Shared standings library files: `data/standings/*.json` (NBA Sandbox reusable shape).

UI: report shows **Projected Standings After 5 Years** (2024-25 East/West) as the quick visual, plus “Standings Fallout” impact cards and optional expanded Baseline vs Modeled Adjustment tables.

---

## Report envelope

Both delivery paths return the same envelope, so the shared renderer sees one schema:

```txt
ReportEnvelope
  ok: boolean
  generator: "deterministic_mock_v1"
  draft_diff_ok: boolean
  report: TimelineReport | null
  validation: { errors: string[], warnings: string[] }
```

**Python owns this shape.** `logic/redraft2020/report_generator.py` is the only thing that builds
it. The local app generates envelopes on demand; the offline export serves precomputed ones from
the scenario cache (see `docs/data-model.md`). No JavaScript reimplementation of the model exists in
either path, and `logic/tests/test_scenario_cache.py` asserts cached envelopes equal freshly
generated ones field-for-field.

---

## Locked rules (unchanged + new)

1. `what_changed.changes` = changed picks only  
2. Unchanged Top 3 → calm report + `material_standings_shift: false`  
3. Confidence never exceeds Medium  
4. Deterministic mock only (**no LLM calls** in app or export)  
5. No `section_labels`  
6. Standings overlay is **not** a simulation engine — transparent labeled deltas only  
7. Unaffected teams keep baseline wins; conferences stay East/West; adjusted tables are modeled outputs
8. Python is the single generator. The export reads cached Python output; it never recomputes  
9. Cached reports strip `source_status` URLs so an offline file cannot imply a live fetch  

---

## Explicit non-goals

Full season sim · live APIs · LLM calls · Lottery · trades/cap · accounts/sharing · fake precision win totals · other years

## Source Status Extension

Timeline reports now include `methodology` and `source_status` sections. `methodology` explains how the model thinks in plain English. `source_status` separates verified baseline datasets from internal model assumptions and carries source IDs/access date metadata from `data/sources/verification-notes.json`.

