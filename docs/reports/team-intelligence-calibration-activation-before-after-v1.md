# Human Calibration Synthesis — before/after hero packages

**Date:** 2026-08-11  
**Scope:** Editorial activation after Team Intelligence human calibration v1.1.1  
**Gold A:** unchanged (`maxey-philadelphia-lebron-2026`)

## Activated spines (`may_lead=true`)

| Chain | Architecture | Evidence gate |
|-------|--------------|---------------|
| `haliburton-trade-indiana-identity-braid` | `causal_braid` | Live — trade fact + Indiana identity |
| `edwards-minnesota-franchise-identity` | `singular_edwards_identity_hero_with_broad_support` | Live — franchise-face identity; Gobert branch research-only |
| `gsw-bane-two-era-bridge` | `singular_hero_with_rabbit_holes` | Live — GSW bridge; Memphis support; rivalry/Orlando rabbit holes |
| `maxey-philadelphia-lebron-2026` | (locked Gold A) | Unchanged |

## Research-only / demoted

| Chain | Status |
|-------|--------|
| `avdija-washington-portland-afterlife` | `may_lead=false`, research-gated until Portland sourcing clears |
| `bane-warriors-grizzlies-rivalry-personality` | `may_lead=false` rabbit-hole support |

## Fixture before → after

| Fixture | Before (pre-activation) | After | Expected architecture |
|---------|-------------------------|-------|------------------------|
| S1 Hali / Wiseman / Ball | trade-ripple / board ripple | **Hali identity braid** | `causal_braid` |
| S3 Wiseman / Bane / Avdija | Bane rivalry personality | **GSW–Bane bridge** | `singular_hero_with_rabbit_holes` |
| S4 Hali / Ball / Okongwu | trade-ripple | **Hali identity braid** | `identity_hero_with_transaction_scaffolding` |
| S5 Edwards / Bane / Wiseman | Bane rivalry personality | **GSW–Bane bridge** | `singular_gsw_hero_with_memphis_support` |
| S6 Hali / Edwards / Bane | Bane rivalry (or Hali braid) | **Edwards Minnesota identity** | `singular_edwards_identity_hero_with_broad_support` |
| S7 Okongwu / Vassell / Avdija | complementary Top3 | **complementary** (Avdija gated; Edwards omission Supporting-only) | `avdija_downstream_afterlife_hero` research-gated |
| Gold A Hali / Maxey / Bane | Maxey→Philly→LeBron | **Maxey→Philly→LeBron** | locked |
| Gold C Edwards / Bane / Ball | Bane rivalry | **GSW–Bane bridge** (rivalry Supporting) | singular GSW hero |

Edwards path-erasure leads only when Edwards is **reassigned inside the Top 3** (S6). Mere omission remains Supporting so quiet boards and stronger braids are not overridden.

## Package-selection fields added

On eligible editorial-event-chain candidates:

- `package_architecture`
- `package_signals`: `causal_coherence`, `shared_hinge_strength`, `downstream_connectivity`, `bundle_complexity`, `independent_hero_collision`, `reader_cognitive_load`
- `trigger_reassigned_in_top3` (path-erasure context)
- Scoring bonus `singular_franchise_face_dominance` only when a singular franchise-face architecture is visibly reassigned inside the Top 3 (prevents Edwards from beating Hali/GSW on boards where Edwards is merely omitted)

## Invalid scenarios

S2 and S8 remain `invalid_prompt_qualitative_only` — qualitative doctrine preserved; no numeric calibration fixtures.
