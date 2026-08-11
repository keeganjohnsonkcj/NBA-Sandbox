# Team Intelligence calibration audit — v1.1.1

| Scenario | Status | Ranking fixture? | Architecture | Notes |
|----------|--------|------------------|--------------|-------|
| 1 | **valid** | Yes | `causal_braid` | D>A>B>C — trade hinge + Indiana identity |
| 2 | **invalid_prompt_qualitative_only** | No | — | Edwards still Minnesota #1; option A false for board |
| 3 | **valid** | Yes | `singular_hero_with_rabbit_holes` | A>D>B>C — GSW bridge; prompt needed team mapping |
| 4 | **valid** | Yes | `identity_hero_with_transaction_scaffolding` | D>A>C>B |
| 5 | **valid** | Yes | `singular_gsw_hero_with_memphis_support` | D>C>A>B |
| 6 | **valid** | Yes | `singular_edwards_identity_hero_with_broad_support` | B>D>A>C — raw text contaminated by S4 paste; normalized from clarified judgment |
| 7 | **valid** (research-gated) | Partial (hero=D only) | `avdija_downstream_afterlife_hero` | No full ranking fabricated; Portland afterlife needs evidence gate |
| 8 | **invalid_prompt_qualitative_only** | No | — | Wiseman/Ball unchanged baselines offered as competing covers |

## Counts

- Valid ranking fixtures: **5** (scenarios 1, 3, 4, 5, 6)
- Valid research-gated hero without full ranking: **1** (scenario 7)
- Invalid / qualitative-only: **2** (scenarios 2, 8)
- Raw contamination flags: scenarios **6**, **7**

## Regression obligations

- Semantic board mapping tests for invalid Scenarios 2 and 8
- Unchanged-pick-as-hero rejection
- False “team loses player it still drafts” rejection
- Gold A lock unchanged
