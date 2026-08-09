# Lead Story Selector — Editorial Calibration Report

**Status:** Awaiting human labels — do not tune from this file yet.
**Model:** `lead_story_v1`
**Governing question:** What is the most important and compelling piece of recognizable NBA reality that changes in this scenario?

## Product principle (corrected)

The selector must compare all defensible consequences and choose the most consequential, specific, surprising, recognizable, and fan-relevant change. It must **not** systematically favor erased trades, multi-team reach, league-wide scope, drafting-team improvement, or franchise-identity stories.

Invariant meaning used here: *a generic local improvement cannot beat a clearly stronger, well-supported consequence.* It does **not** mean every league-wide candidate beats every local candidate.

## Candidate-class coverage

| Class | Status | Example scenarios | Note |
|---|---|---|---|
| `franchise_loses_drafted_star` | represented | C02, C04, C06, C09, C10, C12 | — |
| `franchise_gains_different_star` | represented | C01, C03, C04, C07, C09, C11 | — |
| `downstream_trade_erased` | represented | C01, C06, C07, C10, C11, C14 | — |
| `bad_draft_or_extension_avoided` | represented | C02, C11, C14, C23, C27, C28 | — |
| `cap_flexibility_from_avoided_contract` | represented | C02, C14, C23, C27, C30 | — |
| `franchise_era_or_identity_disappears` | represented | C01, C02, C04, C05, C06, C07 | — |
| `contender_window_changes` | represented | C01, C04, C07, C08, C09, C11 | — |
| `displaced_player_lands_elsewhere` | cannot_represent | — | Blocked by stay-with-drafter; do not invent alternate destinations. |
| `draft_night_routing_changes` | represented | C06, C07, C15, C27 | — |
| `local_roster_fit_is_biggest_story` | represented | C03, C04, C05, C09, C15, C17 | — |
| `negative_outcome_avoided` | represented | C08, C16 | — |
| `no_meaningful_downstream_ripple` | represented | C03, C04, C09, C17, C18, C19 | — |

## Ranking audit (pre-label)

- Lead category mix among 30 material scenarios: downstream_trade=10, franchise_turning_point=7, traded_pick_cascade=3, roster_construction=3, avoided_contract=2, player_career=2, negative_outcome_avoided=2, immediate_fit=1
- Lead scope mix: league=22, drafting_team=8
- Multi-team candidates won the lead in 13/30 material scenarios (43%).
- Named historical-ripple events won in 18/30 (60%).
- Drafting-team leads: 8/30; of those, franchise-identity locals: 7.
- Invariant applied in 15/30 material scenarios.
- Scenarios with a speculative candidate in the top 3 by score: 0.
- AUDIT FLAG: Named historical hinges win often. Confirm this reflects true consequence strength, not residual favoritism from the `named_certain_historical_event` +8 bonus or reach scoring.
- Cap-flexibility candidates did not win any lead in this set (good if they remain supporting/strong_inference only).
- Patrick Williams case (C02) lead: “Chicago never gives Patrick Williams his historical extension” (category=avoided_contract, certainty=certain, score=66.97, invariant=False).
- C02 top candidates: 66.97:Chicago never gives Patrick Williams his historical extension, 54.81:Hornets lose their franchise identity engine, 48.47:Chicago has more mid-2020s financial flexibility without the Williams extension, 44.91:Chicago no longer gets Williams as its long, switchable wing stabilizer., 21.02:Chicago uses the freed money to sign free agents and become more competitive
- Invariant semantics in this build: generic local runway/window copy is removed from contention only when a clearly stronger, well-supported alternative exists. League-wide/multi-team is NOT an automatic winner.
- Category multipliers are neutralized (all 1.0) for this calibration pass. Do not retune until human Gold/Good/Wrong labels are collected.

## Scenario dossier

n = 31 scenarios. Human-review columns are blank for labeling.

### C01 — GSW drafts Haliburton #2 (Edwards/LaMelo hold)

- **Bucket:** famous_downstream_trade
- **Why included:** Famous multi-team trade hinge vs Warriors runway language
- **Counterfactual selection:** #1 anthony-edwards, #2 tyrese-haliburton, #3 lamelo-ball
- **Selected lead headline:** The Haliburton-for-Sabonis trade disappears
- **Reader-facing explanation:** If Haliburton never reaches Sacramento, the exact trade that sent him to Indiana for Domantas Sabonis cannot occur.
- **Consequence category:** `downstream_trade`
- **Candidate class:** `downstream_trade_erased`
- **Certainty:** `certain`
- **Scope:** `league`
- **Full causal path:** Golden State Warriors draft Tyrese Haliburton at pick 2. Counterfactual drafting team selects Haliburton → he never becomes Sacramento's draft asset → the February 2022 Haliburton-for-Sabonis package cannot be assembled → Indiana never receives that creation engine via that trade and Sacramento never receives Sabonis via that return.
- **Lead score:** 86.84 (components: historical_divergence=10.0, causal_reach=8.600000000000001, fan_relevance=10.0, specificity=9.0, surprise=9.0, franchise_identity=8.5, confidence=10.0, novelty=9.0)
- **Bonuses:** named_certain_historical_event (8.0)
- **Penalties:** None (penalty)
- **Ranking invariant affected result:** yes — Lead-result invariant: generic local improvement cannot outrank a clearly stronger, well-supported consequence.
- **Next four candidate stories:**
  1. **77.555** — Indiana no longer gets Haliburton as its franchise creation engine; Sacramento loses the asset that returned an All-Star big. (`downstream_trade` / `certain` / `league`)
     components: historical_divergence=10.0, causal_reach=9.700000000000001, fan_relevance=10.0, specificity=8.0, surprise=7.5, franchise_identity=8.5, confidence=10.0, novelty=9.0; bonuses: None (bonus); penalties: None (penalty)
  2. **63.845** — Indiana's Haliburton-centered roster direction changes (`franchise_turning_point` / `strong_inference` / `league`)
     components: historical_divergence=10.0, causal_reach=3.3000000000000003, fan_relevance=10.0, specificity=9.0, surprise=9.0, franchise_identity=7.5, confidence=8.0, novelty=9.0; bonuses: None (bonus); penalties: duplicate_cluster_rewrite (6.0)
  3. **60.17** — Sacramento's Sabonis-centered construction takes another route (`franchise_turning_point` / `strong_inference` / `league`)
     components: historical_divergence=9.5, causal_reach=3.3000000000000003, fan_relevance=10.0, specificity=9.0, surprise=9.0, franchise_identity=7.5, confidence=8.0, novelty=9.0; bonuses: None (bonus); penalties: duplicate_cluster_rewrite (9.0)
  4. **19.017** — Warriors gain the cleanest late-Steph runway (`contender_window` / `strong_inference` / `drafting_team`)
     components: historical_divergence=4.95, causal_reach=4.0, fan_relevance=9.0, specificity=2.5, surprise=1.2000000000000002, franchise_identity=7.5, confidence=6.4, novelty=0.0; bonuses: None (bonus); penalties: generic_local_window (12.0); repeated_dynasty_window_framing (8.0)
- **Stories current data could not represent:**
  - `displaced_player_lands_elsewhere` (cannot_represent): Stay-with-drafter reports erased history for players pulled into the Top 3; it does not invent alternate destinations for real Top 3 players who were not selected (james-wiseman).

**Human review**

| Verdict (Gold / Good / Correct but boring / Wrong lead / Unsupported) |  |
| Send-to-a-friend score (1–5) |  |
| Most important actual consequence |  |
| Better lead angle |  |
| Missing historical fact or dependency |  |
| Certainty correction |  |
| Notes |  |

### C02 — CHA drafts Patrick Williams #3 instead of LaMelo

- **Bucket:** patrick_williams_case
- **Why included:** Primary editorial calibration case — franchise centerpiece vs Bulls extension/cap
- **Counterfactual selection:** #1 anthony-edwards, #2 james-wiseman, #3 patrick-williams
- **Selected lead headline:** Chicago never gives Patrick Williams his historical extension
- **Reader-facing explanation:** If Williams is consumed by the Top 3 rewrite, he is never on Chicago, so the exact extension Chicago later gave him cannot occur.
- **Consequence category:** `avoided_contract`
- **Candidate class:** `bad_draft_or_extension_avoided`
- **Certainty:** `certain`
- **Scope:** `league`
- **Full causal path:** Charlotte Hornets draft Patrick Williams at pick 3. Counterfactual Top 3 drafts Williams → he never reaches Chicago at pick 4 → Chicago cannot extend the player it never drafted → that exact contract obligation disappears.
- **Lead score:** 66.97 (components: historical_divergence=9.5, causal_reach=3.3000000000000003, fan_relevance=6.0, specificity=7.0, surprise=9.0, franchise_identity=2.5, confidence=10.0, novelty=9.0)
- **Bonuses:** named_certain_historical_event (8.0)
- **Penalties:** None (penalty)
- **Ranking invariant affected result:** no
- **Next four candidate stories:**
  1. **54.81** — Hornets lose their franchise identity engine (`franchise_turning_point` / `strong_inference` / `drafting_team`)
     components: historical_divergence=9.0, causal_reach=4.0, fan_relevance=9.0, specificity=6.0, surprise=1.9000000000000004, franchise_identity=7.5, confidence=6.4, novelty=7.0; bonuses: None (bonus); penalties: None (penalty)
  2. **48.47** — Chicago has more mid-2020s financial flexibility without the Williams extension (`cap_flexibility` / `strong_inference` / `league`)
     components: historical_divergence=7.5, causal_reach=3.3000000000000003, fan_relevance=6.0, specificity=7.0, surprise=9.0, franchise_identity=2.5, confidence=8.0, novelty=9.0; bonuses: None (bonus); penalties: duplicate_cluster_rewrite (6.0)
  3. **44.91** — Chicago no longer gets Williams as its long, switchable wing stabilizer. (`avoided_contract` / `strong_inference` / `league`)
     components: historical_divergence=3.5, causal_reach=5.5, fan_relevance=3.0, specificity=8.0, surprise=6.0, franchise_identity=2.5, confidence=6.4, novelty=9.0; bonuses: None (bonus); penalties: None (penalty)
  4. **21.02** — Chicago uses the freed money to sign free agents and become more competitive (`roster_construction` / `speculative` / `league`)
     components: historical_divergence=8.5, causal_reach=3.3000000000000003, fan_relevance=4.0, specificity=7.0, surprise=9.0, franchise_identity=2.5, confidence=4.0, novelty=9.0; bonuses: None (bonus); penalties: speculative_overreach (20.0); duplicate_cluster_rewrite (9.0)
- **Stories current data could not represent:**
  - `displaced_player_lands_elsewhere` (cannot_represent): Stay-with-drafter reports erased history for players pulled into the Top 3; it does not invent alternate destinations for real Top 3 players who were not selected (lamelo-ball).

**Human review**

| Verdict (Gold / Good / Correct but boring / Wrong lead / Unsupported) |  |
| Send-to-a-friend score (1–5) |  |
| Most important actual consequence |  |
| Better lead angle |  |
| Missing historical fact or dependency |  |
| Certainty correction |  |
| Notes |  |

### C03 — MIN drafts LaMelo #1 — Edwards leaves Minnesota

- **Bucket:** franchise_loses_star
- **Why included:** Franchise loses the star it actually drafted
- **Counterfactual selection:** #1 lamelo-ball, #2 james-wiseman, #3 anthony-edwards
- **Selected lead headline:** Timberwolves pay an identity tax in the win column
- **Reader-facing explanation:** LaMelo Ball over Anthony Edwards weakens creation — five-year shape softens without fake certainty.
- **Consequence category:** `immediate_fit`
- **Candidate class:** `local_roster_fit_is_biggest_story`
- **Certainty:** `strong_inference`
- **Scope:** `drafting_team`
- **Full causal path:** Pick 1: LaMelo Ball instead of Anthony Edwards on Minnesota Timberwolves → modeled -2 peak win delta and identity shift 1 (primary factor: creation).
- **Lead score:** 37.373 (components: historical_divergence=2.75, causal_reach=4.0, fan_relevance=4.0, specificity=5.0, surprise=3.3, franchise_identity=4.0, confidence=6.4, novelty=7.0)
- **Bonuses:** None (bonus)
- **Penalties:** None (penalty)
- **Ranking invariant affected result:** no
- **Next four candidate stories:**
  1. **35.888** — Hornets upgrade their offensive hub (`immediate_fit` / `strong_inference` / `drafting_team`)
     components: historical_divergence=1.6500000000000001, causal_reach=4.0, fan_relevance=4.0, specificity=5.0, surprise=3.3, franchise_identity=4.0, confidence=6.4, novelty=7.0; bonuses: None (bonus); penalties: None (penalty)
- **Stories current data could not represent:**
  - `displaced_player_lands_elsewhere` (cannot_represent): Stay-with-drafter reports erased history for players pulled into the Top 3; it does not invent alternate destinations for real Top 3 players who were not selected (anthony-edwards, lamelo-ball).

**Human review**

| Verdict (Gold / Good / Correct but boring / Wrong lead / Unsupported) |  |
| Send-to-a-friend score (1–5) |  |
| Most important actual consequence |  |
| Better lead angle |  |
| Missing historical fact or dependency |  |
| Certainty correction |  |
| Notes |  |

### C04 — CHA drafts Edwards #3 — Hornets lose LaMelo

- **Bucket:** franchise_loses_star
- **Why included:** Strong local franchise-identity loss
- **Counterfactual selection:** #1 james-wiseman, #2 lamelo-ball, #3 anthony-edwards
- **Selected lead headline:** Timberwolves pay an identity tax in the win column
- **Reader-facing explanation:** James Wiseman over Anthony Edwards weakens creation — five-year shape softens without fake certainty.
- **Consequence category:** `franchise_turning_point`
- **Candidate class:** `franchise_loses_drafted_star`
- **Certainty:** `strong_inference`
- **Scope:** `drafting_team`
- **Full causal path:** Pick 1: James Wiseman instead of Anthony Edwards on Minnesota Timberwolves → modeled -8 peak win delta and identity shift 7 (primary factor: creation).
- **Lead score:** 53.06 (components: historical_divergence=9.0, causal_reach=4.0, fan_relevance=9.0, specificity=5.0, surprise=1.2000000000000002, franchise_identity=7.5, confidence=6.4, novelty=7.0)
- **Bonuses:** None (bonus)
- **Penalties:** None (penalty)
- **Ranking invariant affected result:** yes — Lead-result invariant: generic local improvement cannot outrank a clearly stronger, well-supported consequence.
- **Next four candidate stories:**
  1. **35.888** — Hornets upgrade their offensive hub (`immediate_fit` / `strong_inference` / `drafting_team`)
     components: historical_divergence=1.6500000000000001, causal_reach=4.0, fan_relevance=4.0, specificity=5.0, surprise=3.3, franchise_identity=4.0, confidence=6.4, novelty=7.0; bonuses: None (bonus); penalties: None (penalty)
  2. **19.367** — Warriors gain the cleanest late-Steph runway (`contender_window` / `strong_inference` / `drafting_team`)
     components: historical_divergence=4.95, causal_reach=4.0, fan_relevance=9.0, specificity=2.5, surprise=1.5500000000000003, franchise_identity=7.5, confidence=6.4, novelty=0.0; bonuses: None (bonus); penalties: generic_local_window (12.0); repeated_dynasty_window_framing (8.0)
- **Stories current data could not represent:**
  - `displaced_player_lands_elsewhere` (cannot_represent): Stay-with-drafter reports erased history for players pulled into the Top 3; it does not invent alternate destinations for real Top 3 players who were not selected (anthony-edwards, james-wiseman, lamelo-ball).

**Human review**

| Verdict (Gold / Good / Correct but boring / Wrong lead / Unsupported) |  |
| Send-to-a-friend score (1–5) |  |
| Most important actual consequence |  |
| Better lead angle |  |
| Missing historical fact or dependency |  |
| Certainty correction |  |
| Notes |  |

### C05 — MIN drafts Maxey #1

- **Bucket:** homegrown_star_path
- **Why included:** Contender-adjacent star path removed from Philadelphia
- **Counterfactual selection:** #1 tyrese-maxey, #2 james-wiseman, #3 lamelo-ball
- **Selected lead headline:** Philadelphia loses Maxey's homegrown star path
- **Reader-facing explanation:** If Maxey is consumed by the Top 3 rewrite, Philadelphia never develops the speed-scoring bridge that became a max-level primary option beside its veterans.
- **Consequence category:** `player_career`
- **Candidate class:** `franchise_era_or_identity_disappears`
- **Certainty:** `certain`
- **Scope:** `league`
- **Full causal path:** Minnesota Timberwolves draft Tyrese Maxey at pick 1. Counterfactual drafting team selects Maxey → he never reaches Philadelphia at pick 21 → the Sixers' real second-side / eventual primary scoring bridge disappears from that franchise's horizon.
- **Lead score:** 78.595 (components: historical_divergence=10.0, causal_reach=3.3000000000000003, fan_relevance=10.0, specificity=8.0, surprise=9.0, franchise_identity=7.5, confidence=10.0, novelty=9.0)
- **Bonuses:** named_certain_historical_event (8.0)
- **Penalties:** None (penalty)
- **Ranking invariant affected result:** yes — Lead-result invariant: generic local improvement cannot outrank a clearly stronger, well-supported consequence.
- **Next four candidate stories:**
  1. **67.275** — Philadelphia loses Maxey's speed pressure and second-side scoring bridge. (`franchise_turning_point` / `strong_inference` / `league`)
     components: historical_divergence=10.0, causal_reach=5.5, fan_relevance=10.0, specificity=7.0, surprise=6.0, franchise_identity=7.5, confidence=8.0, novelty=9.0; bonuses: None (bonus); penalties: None (penalty)
  2. **62.12** — Philadelphia's offense has a softer floor without that homegrown creation (`franchise_turning_point` / `strong_inference` / `league`)
     components: historical_divergence=9.5, causal_reach=3.3000000000000003, fan_relevance=10.0, specificity=8.0, surprise=9.0, franchise_identity=7.5, confidence=8.0, novelty=9.0; bonuses: None (bonus); penalties: duplicate_cluster_rewrite (6.0)
  3. **41.808** — Timberwolves pay an identity tax in the win column (`immediate_fit` / `strong_inference` / `drafting_team`)
     components: historical_divergence=3.8500000000000005, causal_reach=4.0, fan_relevance=6.0, specificity=5.0, surprise=2.95, franchise_identity=5.0, confidence=6.4, novelty=7.0; bonuses: None (bonus); penalties: None (penalty)
- **Stories current data could not represent:**
  - `displaced_player_lands_elsewhere` (cannot_represent): Stay-with-drafter reports erased history for players pulled into the Top 3; it does not invent alternate destinations for real Top 3 players who were not selected (anthony-edwards).

**Human review**

| Verdict (Gold / Good / Correct but boring / Wrong lead / Unsupported) |  |
| Send-to-a-friend score (1–5) |  |
| Most important actual consequence |  |
| Better lead angle |  |
| Missing historical fact or dependency |  |
| Certainty correction |  |
| Notes |  |

### C06 — CHA drafts Bane #3

- **Bucket:** draft_night_routing
- **Why included:** Draft-night routing chain (Memphis)
- **Counterfactual selection:** #1 anthony-edwards, #2 james-wiseman, #3 desmond-bane
- **Selected lead headline:** Memphis never receives the Bane draft-night path
- **Reader-facing explanation:** Pulling Bane into the Top 3 erases the late-first-round / draft-night routing that put him next to Memphis's young core.
- **Consequence category:** `traded_pick_cascade`
- **Candidate class:** `draft_night_routing_changes`
- **Certainty:** `certain`
- **Scope:** `league`
- **Full causal path:** Charlotte Hornets draft Desmond Bane at pick 3. Counterfactual Top 3 consumes Bane → he is unavailable at the real late-first slot → Memphis never receives that movement shooter via the historical draft-night path → Memphis spacing/secondary-creation construction changes.
- **Lead score:** 83.425 (components: historical_divergence=10.0, causal_reach=7.5, fan_relevance=9.0, specificity=8.0, surprise=9.0, franchise_identity=8.5, confidence=10.0, novelty=9.0)
- **Bonuses:** named_certain_historical_event (8.0)
- **Penalties:** None (penalty)
- **Ranking invariant affected result:** no
- **Next four candidate stories:**
  1. **77.555** — Memphis loses Bane's low-maintenance shooting and playoff-fit wing value. (`downstream_trade` / `certain` / `league`)
     components: historical_divergence=10.0, causal_reach=9.700000000000001, fan_relevance=10.0, specificity=8.0, surprise=7.5, franchise_identity=8.5, confidence=10.0, novelty=9.0; bonuses: None (bonus); penalties: None (penalty)
  2. **61.695** — Memphis's shooting-and-spacing core is built differently (`franchise_turning_point` / `strong_inference` / `league`)
     components: historical_divergence=10.0, causal_reach=3.3000000000000003, fan_relevance=9.0, specificity=8.0, surprise=9.0, franchise_identity=7.5, confidence=8.0, novelty=9.0; bonuses: None (bonus); penalties: duplicate_cluster_rewrite (6.0)
  3. **52.62** — Boston loses a modest draft-night trade chip (`franchise_turning_point` / `strong_inference` / `league`)
     components: historical_divergence=5.5, causal_reach=3.3000000000000003, fan_relevance=9.0, specificity=8.0, surprise=9.0, franchise_identity=7.5, confidence=8.0, novelty=9.0; bonuses: None (bonus); penalties: duplicate_cluster_rewrite (9.0)
  4. **46.16** — Hornets lose their franchise identity engine (`franchise_turning_point` / `strong_inference` / `drafting_team`)
     components: historical_divergence=4.0, causal_reach=4.0, fan_relevance=6.0, specificity=6.0, surprise=3.3, franchise_identity=7.5, confidence=6.4, novelty=7.0; bonuses: None (bonus); penalties: None (penalty)
- **Stories current data could not represent:**
  - `displaced_player_lands_elsewhere` (cannot_represent): Stay-with-drafter reports erased history for players pulled into the Top 3; it does not invent alternate destinations for real Top 3 players who were not selected (lamelo-ball).

**Human review**

| Verdict (Gold / Good / Correct but boring / Wrong lead / Unsupported) |  |
| Send-to-a-friend score (1–5) |  |
| Most important actual consequence |  |
| Better lead angle |  |
| Missing historical fact or dependency |  |
| Certainty correction |  |
| Notes |  |

### C07 — GSW drafts Bane #2

- **Bucket:** draft_night_routing
- **Why included:** Famous effect vs dynasty-window framing competition
- **Counterfactual selection:** #1 anthony-edwards, #2 desmond-bane, #3 lamelo-ball
- **Selected lead headline:** Memphis never receives the Bane draft-night path
- **Reader-facing explanation:** Pulling Bane into the Top 3 erases the late-first-round / draft-night routing that put him next to Memphis's young core.
- **Consequence category:** `traded_pick_cascade`
- **Candidate class:** `draft_night_routing_changes`
- **Certainty:** `certain`
- **Scope:** `league`
- **Full causal path:** Golden State Warriors draft Desmond Bane at pick 2. Counterfactual Top 3 consumes Bane → he is unavailable at the real late-first slot → Memphis never receives that movement shooter via the historical draft-night path → Memphis spacing/secondary-creation construction changes.
- **Lead score:** 83.425 (components: historical_divergence=10.0, causal_reach=7.5, fan_relevance=9.0, specificity=8.0, surprise=9.0, franchise_identity=8.5, confidence=10.0, novelty=9.0)
- **Bonuses:** named_certain_historical_event (8.0)
- **Penalties:** None (penalty)
- **Ranking invariant affected result:** yes — Lead-result invariant: generic local improvement cannot outrank a clearly stronger, well-supported consequence.
- **Next four candidate stories:**
  1. **77.555** — Memphis loses Bane's low-maintenance shooting and playoff-fit wing value. (`downstream_trade` / `certain` / `league`)
     components: historical_divergence=10.0, causal_reach=9.700000000000001, fan_relevance=10.0, specificity=8.0, surprise=7.5, franchise_identity=8.5, confidence=10.0, novelty=9.0; bonuses: None (bonus); penalties: None (penalty)
  2. **61.695** — Memphis's shooting-and-spacing core is built differently (`franchise_turning_point` / `strong_inference` / `league`)
     components: historical_divergence=10.0, causal_reach=3.3000000000000003, fan_relevance=9.0, specificity=8.0, surprise=9.0, franchise_identity=7.5, confidence=8.0, novelty=9.0; bonuses: None (bonus); penalties: duplicate_cluster_rewrite (6.0)
  3. **52.62** — Boston loses a modest draft-night trade chip (`franchise_turning_point` / `strong_inference` / `league`)
     components: historical_divergence=5.5, causal_reach=3.3000000000000003, fan_relevance=9.0, specificity=8.0, surprise=9.0, franchise_identity=7.5, confidence=8.0, novelty=9.0; bonuses: None (bonus); penalties: duplicate_cluster_rewrite (9.0)
  4. **19.718** — Warriors gain the cleanest late-Steph runway (`contender_window` / `strong_inference` / `drafting_team`)
     components: historical_divergence=4.95, causal_reach=4.0, fan_relevance=9.0, specificity=2.5, surprise=1.9000000000000004, franchise_identity=7.5, confidence=6.4, novelty=0.0; bonuses: None (bonus); penalties: generic_local_window (12.0); repeated_dynasty_window_framing (8.0)
- **Stories current data could not represent:**
  - `displaced_player_lands_elsewhere` (cannot_represent): Stay-with-drafter reports erased history for players pulled into the Top 3; it does not invent alternate destinations for real Top 3 players who were not selected (james-wiseman).

**Human review**

| Verdict (Gold / Good / Correct but boring / Wrong lead / Unsupported) |  |
| Send-to-a-friend score (1–5) |  |
| Most important actual consequence |  |
| Better lead angle |  |
| Missing historical fact or dependency |  |
| Certainty correction |  |
| Notes |  |

### C08 — GSW drafts Hayes #2

- **Bucket:** weak_ripple
- **Why included:** Weak/negative-outcome-avoided ripple; local may deserve lead
- **Counterfactual selection:** #1 anthony-edwards, #2 killian-hayes, #3 lamelo-ball
- **Selected lead headline:** Detroit avoids the Hayes developmental dead end
- **Reader-facing explanation:** Pulling Hayes into the Top 3 erases Detroit's real developmental runway that produced no lasting value.
- **Consequence category:** `negative_outcome_avoided`
- **Candidate class:** `negative_outcome_avoided`
- **Certainty:** `certain`
- **Scope:** `league`
- **Full causal path:** Golden State Warriors draft Killian Hayes at pick 2. Counterfactual Top 3 consumes Hayes → Detroit never drafts him → the low-value developmental path disappears. This removes almost nothing durable and may help Detroit more than it hurts.
- **Lead score:** 61.77 (components: historical_divergence=6.5, causal_reach=3.3000000000000003, fan_relevance=4.0, specificity=8.0, surprise=9.0, franchise_identity=2.5, confidence=10.0, novelty=9.0)
- **Bonuses:** named_certain_historical_event (8.0)
- **Penalties:** None (penalty)
- **Ranking invariant affected result:** no
- **Next four candidate stories:**
  1. **46.35** — Detroit loses almost nothing durable when Hayes never arrives. (`negative_outcome_avoided` / `strong_inference` / `league`)
     components: historical_divergence=3.5, causal_reach=5.5, fan_relevance=3.0, specificity=8.0, surprise=6.0, franchise_identity=2.5, confidence=8.0, novelty=9.0; bonuses: None (bonus); penalties: None (penalty)
  2. **21.31** — Warriors flip roster identity more than the standings (`contender_window` / `strong_inference` / `drafting_team`)
     components: historical_divergence=0.0, causal_reach=4.0, fan_relevance=3.0, specificity=5.0, surprise=4.0, franchise_identity=3.5, confidence=6.4, novelty=3.0; bonuses: None (bonus); penalties: repeated_dynasty_window_framing (8.0)
- **Stories current data could not represent:**
  - `displaced_player_lands_elsewhere` (cannot_represent): Stay-with-drafter reports erased history for players pulled into the Top 3; it does not invent alternate destinations for real Top 3 players who were not selected (james-wiseman).

**Human review**

| Verdict (Gold / Good / Correct but boring / Wrong lead / Unsupported) |  |
| Send-to-a-friend score (1–5) |  |
| Most important actual consequence |  |
| Better lead angle |  |
| Missing historical fact or dependency |  |
| Certainty correction |  |
| Notes |  |

### C09 — Top 3 reshuffle only (LaMelo/Edwards/Wiseman)

- **Bucket:** local_proper_lead
- **Why included:** No outside pull — drafting-team improvement can correctly lead
- **Counterfactual selection:** #1 lamelo-ball, #2 anthony-edwards, #3 james-wiseman
- **Selected lead headline:** Hornets lose their franchise identity engine
- **Reader-facing explanation:** James Wiseman instead of LaMelo Ball costs Charlotte its offensive hub — playoff path gets harder in this directional model.
- **Consequence category:** `franchise_turning_point`
- **Candidate class:** `franchise_loses_drafted_star`
- **Certainty:** `strong_inference`
- **Scope:** `drafting_team`
- **Full causal path:** Pick 3: James Wiseman instead of LaMelo Ball on Charlotte Hornets → modeled -7 peak win delta and identity shift 6 (primary factor: creation).
- **Lead score:** 54.46 (components: historical_divergence=9.0, causal_reach=4.0, fan_relevance=9.0, specificity=6.0, surprise=1.5500000000000003, franchise_identity=7.5, confidence=6.4, novelty=7.0)
- **Bonuses:** None (bonus)
- **Penalties:** None (penalty)
- **Ranking invariant affected result:** yes — Lead-result invariant: generic local improvement cannot outrank a clearly stronger, well-supported consequence.
- **Next four candidate stories:**
  1. **37.373** — Timberwolves pay an identity tax in the win column (`immediate_fit` / `strong_inference` / `drafting_team`)
     components: historical_divergence=2.75, causal_reach=4.0, fan_relevance=4.0, specificity=5.0, surprise=3.3, franchise_identity=4.0, confidence=6.4, novelty=7.0; bonuses: None (bonus); penalties: None (penalty)
  2. **19.017** — Warriors gain the cleanest late-Steph runway (`contender_window` / `strong_inference` / `drafting_team`)
     components: historical_divergence=4.95, causal_reach=4.0, fan_relevance=9.0, specificity=2.5, surprise=1.2000000000000002, franchise_identity=7.5, confidence=6.4, novelty=0.0; bonuses: None (bonus); penalties: generic_local_window (12.0); repeated_dynasty_window_framing (8.0)
- **Stories current data could not represent:**
  - `displaced_player_lands_elsewhere` (cannot_represent): Stay-with-drafter reports erased history for players pulled into the Top 3; it does not invent alternate destinations for real Top 3 players who were not selected (anthony-edwards, james-wiseman, lamelo-ball).

**Human review**

| Verdict (Gold / Good / Correct but boring / Wrong lead / Unsupported) |  |
| Send-to-a-friend score (1–5) |  |
| Most important actual consequence |  |
| Better lead angle |  |
| Missing historical fact or dependency |  |
| Certainty correction |  |
| Notes |  |

### C10 — MIN drafts Nesmith #1

- **Bucket:** obscure_multi_team
- **Why included:** Technically multi-team / traded path, less famous than Haliburton
- **Counterfactual selection:** #1 aaron-nesmith, #2 james-wiseman, #3 lamelo-ball
- **Selected lead headline:** Indiana loses Nesmith's traded playoff-wing path
- **Reader-facing explanation:** If Nesmith is pulled into the Top 3, Boston never holds that trade chip and Indiana never receives the starting two-way wing path that followed.
- **Consequence category:** `downstream_trade`
- **Candidate class:** `downstream_trade_erased`
- **Certainty:** `certain`
- **Scope:** `league`
- **Full causal path:** Minnesota Timberwolves draft Aaron Nesmith at pick 1. Counterfactual Top 3 consumes Nesmith → Boston cannot include him in the later deal → Indiana never receives that playoff-wing contributor via the historical path.
- **Lead score:** 75.9 (components: historical_divergence=8.5, causal_reach=7.5, fan_relevance=6.0, specificity=8.0, surprise=9.0, franchise_identity=6.5, confidence=10.0, novelty=9.0)
- **Bonuses:** named_certain_historical_event (8.0)
- **Penalties:** None (penalty)
- **Ranking invariant affected result:** no
- **Next four candidate stories:**
  1. **67.58** — Indiana loses Nesmith's starting playoff-wing path; Boston loses a small piece of a larger trade. (`downstream_trade` / `certain` / `league`)
     components: historical_divergence=7.5, causal_reach=9.700000000000001, fan_relevance=6.0, specificity=8.0, surprise=7.5, franchise_identity=6.5, confidence=10.0, novelty=9.0; bonuses: None (bonus); penalties: None (penalty)
  2. **53.76** — Timberwolves pay an identity tax in the win column (`franchise_turning_point` / `strong_inference` / `drafting_team`)
     components: historical_divergence=9.0, causal_reach=4.0, fan_relevance=9.0, specificity=5.0, surprise=1.9000000000000004, franchise_identity=7.5, confidence=6.4, novelty=7.0; bonuses: None (bonus); penalties: None (penalty)
  3. **48.08** — Indiana's wing rotation is built without that Nesmith path (`roster_construction` / `strong_inference` / `league`)
     components: historical_divergence=7.5, causal_reach=3.3000000000000003, fan_relevance=6.0, specificity=8.0, surprise=9.0, franchise_identity=2.5, confidence=6.4, novelty=9.0; bonuses: None (bonus); penalties: duplicate_cluster_rewrite (6.0)
- **Stories current data could not represent:**
  - `displaced_player_lands_elsewhere` (cannot_represent): Stay-with-drafter reports erased history for players pulled into the Top 3; it does not invent alternate destinations for real Top 3 players who were not selected (anthony-edwards).

**Human review**

| Verdict (Gold / Good / Correct but boring / Wrong lead / Unsupported) |  |
| Send-to-a-friend score (1–5) |  |
| Most important actual consequence |  |
| Better lead angle |  |
| Missing historical fact or dependency |  |
| Certainty correction |  |
| Notes |  |

### C11 — GSW drafts Avdija #2

- **Bucket:** medium_downstream
- **Why included:** Named trade path, medium significance
- **Counterfactual selection:** #1 anthony-edwards, #2 deni-avdija, #3 lamelo-ball
- **Selected lead headline:** The Avdija trade path to Portland disappears
- **Reader-facing explanation:** Pulling Avdija into the Top 3 erases Washington's later trade chip and Portland's breakout starting-forward runway via that deal.
- **Consequence category:** `downstream_trade`
- **Candidate class:** `downstream_trade_erased`
- **Certainty:** `certain`
- **Scope:** `league`
- **Full causal path:** Golden State Warriors draft Deni Avdija at pick 2. Counterfactual Top 3 consumes Avdija → Washington never holds that asset → the historical Wizards-to-Blazers pathway cannot occur → Portland never receives that breakout connector via that trade.
- **Lead score:** 66.95 (components: historical_divergence=9.5, causal_reach=7.5, fan_relevance=7.0, specificity=8.0, surprise=9.0, franchise_identity=6.5, confidence=10.0, novelty=5.0)
- **Bonuses:** named_certain_historical_event (8.0)
- **Penalties:** repeated_dynasty_window_framing (8.0)
- **Ranking invariant affected result:** yes — Lead-result invariant: generic local improvement cannot outrank a clearly stronger, well-supported consequence.
- **Next four candidate stories:**
  1. **63.18** — Portland loses Avdija's breakout starting-forward runway; Washington loses the asset that returned him. (`avoided_contract` / `certain` / `league`)
     components: historical_divergence=7.5, causal_reach=9.700000000000001, fan_relevance=6.0, specificity=8.0, surprise=7.5, franchise_identity=2.5, confidence=10.0, novelty=9.0; bonuses: None (bonus); penalties: None (penalty)
  2. **51.97** — Portland's young-core forward construction changes (`roster_construction` / `strong_inference` / `league`)
     components: historical_divergence=8.5, causal_reach=3.3000000000000003, fan_relevance=7.0, specificity=8.0, surprise=9.0, franchise_identity=2.5, confidence=8.0, novelty=9.0; bonuses: None (bonus); penalties: duplicate_cluster_rewrite (6.0)
  3. **19.633** — Warriors gain the cleanest late-Steph runway (`contender_window` / `strong_inference` / `drafting_team`)
     components: historical_divergence=3.8500000000000005, causal_reach=4.0, fan_relevance=9.0, specificity=2.5, surprise=3.3, franchise_identity=7.5, confidence=6.4, novelty=0.0; bonuses: None (bonus); penalties: generic_local_window (12.0); repeated_dynasty_window_framing (8.0)
- **Stories current data could not represent:**
  - `displaced_player_lands_elsewhere` (cannot_represent): Stay-with-drafter reports erased history for players pulled into the Top 3; it does not invent alternate destinations for real Top 3 players who were not selected (james-wiseman).

**Human review**

| Verdict (Gold / Good / Correct but boring / Wrong lead / Unsupported) |  |
| Send-to-a-friend score (1–5) |  |
| Most important actual consequence |  |
| Better lead angle |  |
| Missing historical fact or dependency |  |
| Certainty correction |  |
| Notes |  |

### C12 — CHA drafts Vassell #3

- **Bucket:** extension_path
- **Why included:** Original-team extension / builder piece removed
- **Counterfactual selection:** #1 anthony-edwards, #2 james-wiseman, #3 devin-vassell
- **Selected lead headline:** San Antonio no longer gets Vassell as the wing built next to its young centerpiece.
- **Reader-facing explanation:** San Antonio loses the wing it was building next to its young centerpiece.
- **Consequence category:** `roster_construction`
- **Candidate class:** `franchise_era_or_identity_disappears`
- **Certainty:** `strong_inference`
- **Scope:** `league`
- **Full causal path:** Devin Vassell is drafted by Charlotte Hornets at pick 3 → never reaches San Antonio Spurs. This is next-window wing value more than a 2024-25 standings lever within this model.
- **Lead score:** 53.7 (components: historical_divergence=6.5, causal_reach=5.5, fan_relevance=6.0, specificity=8.0, surprise=6.0, franchise_identity=2.5, confidence=8.0, novelty=9.0)
- **Bonuses:** None (bonus)
- **Penalties:** None (penalty)
- **Ranking invariant affected result:** no
- **Next four candidate stories:**
  1. **53.16** — Hornets lose their franchise identity engine (`franchise_turning_point` / `strong_inference` / `drafting_team`)
     components: historical_divergence=7.0, causal_reach=4.0, fan_relevance=9.0, specificity=6.0, surprise=2.95, franchise_identity=7.5, confidence=6.4, novelty=7.0; bonuses: None (bonus); penalties: None (penalty)
- **Stories current data could not represent:**
  - `displaced_player_lands_elsewhere` (cannot_represent): Stay-with-drafter reports erased history for players pulled into the Top 3; it does not invent alternate destinations for real Top 3 players who were not selected (lamelo-ball).

**Human review**

| Verdict (Gold / Good / Correct but boring / Wrong lead / Unsupported) |  |
| Send-to-a-friend score (1–5) |  |
| Most important actual consequence |  |
| Better lead angle |  |
| Missing historical fact or dependency |  |
| Certainty correction |  |
| Notes |  |

### C13 — GSW drafts Maxey #2

- **Bucket:** warriors_window
- **Why included:** Dynasty/window framing vs Sixers star-path erasure
- **Counterfactual selection:** #1 anthony-edwards, #2 tyrese-maxey, #3 lamelo-ball
- **Selected lead headline:** Philadelphia loses Maxey's homegrown star path
- **Reader-facing explanation:** If Maxey is consumed by the Top 3 rewrite, Philadelphia never develops the speed-scoring bridge that became a max-level primary option beside its veterans.
- **Consequence category:** `player_career`
- **Candidate class:** `franchise_era_or_identity_disappears`
- **Certainty:** `certain`
- **Scope:** `league`
- **Full causal path:** Golden State Warriors draft Tyrese Maxey at pick 2. Counterfactual drafting team selects Maxey → he never reaches Philadelphia at pick 21 → the Sixers' real second-side / eventual primary scoring bridge disappears from that franchise's horizon.
- **Lead score:** 78.595 (components: historical_divergence=10.0, causal_reach=3.3000000000000003, fan_relevance=10.0, specificity=8.0, surprise=9.0, franchise_identity=7.5, confidence=10.0, novelty=9.0)
- **Bonuses:** named_certain_historical_event (8.0)
- **Penalties:** None (penalty)
- **Ranking invariant affected result:** yes — Lead-result invariant: generic local improvement cannot outrank a clearly stronger, well-supported consequence.
- **Next four candidate stories:**
  1. **67.275** — Philadelphia loses Maxey's speed pressure and second-side scoring bridge. (`franchise_turning_point` / `strong_inference` / `league`)
     components: historical_divergence=10.0, causal_reach=5.5, fan_relevance=10.0, specificity=7.0, surprise=6.0, franchise_identity=7.5, confidence=8.0, novelty=9.0; bonuses: None (bonus); penalties: None (penalty)
  2. **62.12** — Philadelphia's offense has a softer floor without that homegrown creation (`franchise_turning_point` / `strong_inference` / `league`)
     components: historical_divergence=9.5, causal_reach=3.3000000000000003, fan_relevance=10.0, specificity=8.0, surprise=9.0, franchise_identity=7.5, confidence=8.0, novelty=9.0; bonuses: None (bonus); penalties: duplicate_cluster_rewrite (6.0)
  3. **19.718** — Warriors gain the cleanest late-Steph runway (`contender_window` / `strong_inference` / `drafting_team`)
     components: historical_divergence=4.95, causal_reach=4.0, fan_relevance=9.0, specificity=2.5, surprise=1.9000000000000004, franchise_identity=7.5, confidence=6.4, novelty=0.0; bonuses: None (bonus); penalties: generic_local_window (12.0); repeated_dynasty_window_framing (8.0)
- **Stories current data could not represent:**
  - `displaced_player_lands_elsewhere` (cannot_represent): Stay-with-drafter reports erased history for players pulled into the Top 3; it does not invent alternate destinations for real Top 3 players who were not selected (james-wiseman).

**Human review**

| Verdict (Gold / Good / Correct but boring / Wrong lead / Unsupported) |  |
| Send-to-a-friend score (1–5) |  |
| Most important actual consequence |  |
| Better lead angle |  |
| Missing historical fact or dependency |  |
| Certainty correction |  |
| Notes |  |

### C14 — GSW drafts Haliburton #2, CHA takes Williams

- **Bucket:** warriors_window
- **Why included:** Multiple competitive leads: trade hinge + Charlotte identity + Bulls contract
- **Counterfactual selection:** #1 anthony-edwards, #2 tyrese-haliburton, #3 patrick-williams
- **Selected lead headline:** The Haliburton-for-Sabonis trade disappears
- **Reader-facing explanation:** If Haliburton never reaches Sacramento, the exact trade that sent him to Indiana for Domantas Sabonis cannot occur.
- **Consequence category:** `downstream_trade`
- **Candidate class:** `downstream_trade_erased`
- **Certainty:** `certain`
- **Scope:** `league`
- **Full causal path:** Golden State Warriors draft Tyrese Haliburton at pick 2. Counterfactual drafting team selects Haliburton → he never becomes Sacramento's draft asset → the February 2022 Haliburton-for-Sabonis package cannot be assembled → Indiana never receives that creation engine via that trade and Sacramento never receives Sabonis via that return.
- **Lead score:** 86.84 (components: historical_divergence=10.0, causal_reach=8.600000000000001, fan_relevance=10.0, specificity=9.0, surprise=9.0, franchise_identity=8.5, confidence=10.0, novelty=9.0)
- **Bonuses:** named_certain_historical_event (8.0)
- **Penalties:** None (penalty)
- **Ranking invariant affected result:** yes — Lead-result invariant: generic local improvement cannot outrank a clearly stronger, well-supported consequence.
- **Next four candidate stories:**
  1. **77.555** — Indiana no longer gets Haliburton as its franchise creation engine; Sacramento loses the asset that returned an All-Star big. (`downstream_trade` / `certain` / `league`)
     components: historical_divergence=10.0, causal_reach=9.700000000000001, fan_relevance=10.0, specificity=8.0, surprise=7.5, franchise_identity=8.5, confidence=10.0, novelty=9.0; bonuses: None (bonus); penalties: None (penalty)
  2. **66.97** — Chicago never gives Patrick Williams his historical extension (`avoided_contract` / `certain` / `league`)
     components: historical_divergence=9.5, causal_reach=3.3000000000000003, fan_relevance=6.0, specificity=7.0, surprise=9.0, franchise_identity=2.5, confidence=10.0, novelty=9.0; bonuses: named_certain_historical_event (8.0); penalties: None (penalty)
  3. **63.845** — Indiana's Haliburton-centered roster direction changes (`franchise_turning_point` / `strong_inference` / `league`)
     components: historical_divergence=10.0, causal_reach=3.3000000000000003, fan_relevance=10.0, specificity=9.0, surprise=9.0, franchise_identity=7.5, confidence=8.0, novelty=9.0; bonuses: None (bonus); penalties: duplicate_cluster_rewrite (6.0)
  4. **60.17** — Sacramento's Sabonis-centered construction takes another route (`franchise_turning_point` / `strong_inference` / `league`)
     components: historical_divergence=9.5, causal_reach=3.3000000000000003, fan_relevance=10.0, specificity=9.0, surprise=9.0, franchise_identity=7.5, confidence=8.0, novelty=9.0; bonuses: None (bonus); penalties: duplicate_cluster_rewrite (9.0)
- **Stories current data could not represent:**
  - `displaced_player_lands_elsewhere` (cannot_represent): Stay-with-drafter reports erased history for players pulled into the Top 3; it does not invent alternate destinations for real Top 3 players who were not selected (james-wiseman, lamelo-ball).

**Human review**

| Verdict (Gold / Good / Correct but boring / Wrong lead / Unsupported) |  |
| Send-to-a-friend score (1–5) |  |
| Most important actual consequence |  |
| Better lead angle |  |
| Missing historical fact or dependency |  |
| Certainty correction |  |
| Notes |  |

### C15 — MIN Maxey, GSW Haliburton, CHA Bane

- **Bucket:** multiple_competitive
- **Why included:** Three strong outside ripples compete
- **Counterfactual selection:** #1 tyrese-maxey, #2 tyrese-haliburton, #3 desmond-bane
- **Selected lead headline:** The Haliburton-for-Sabonis trade disappears
- **Reader-facing explanation:** If Haliburton never reaches Sacramento, the exact trade that sent him to Indiana for Domantas Sabonis cannot occur.
- **Consequence category:** `downstream_trade`
- **Candidate class:** `downstream_trade_erased`
- **Certainty:** `certain`
- **Scope:** `league`
- **Full causal path:** Golden State Warriors draft Tyrese Haliburton at pick 2. Counterfactual drafting team selects Haliburton → he never becomes Sacramento's draft asset → the February 2022 Haliburton-for-Sabonis package cannot be assembled → Indiana never receives that creation engine via that trade and Sacramento never receives Sabonis via that return.
- **Lead score:** 86.84 (components: historical_divergence=10.0, causal_reach=8.600000000000001, fan_relevance=10.0, specificity=9.0, surprise=9.0, franchise_identity=8.5, confidence=10.0, novelty=9.0)
- **Bonuses:** named_certain_historical_event (8.0)
- **Penalties:** None (penalty)
- **Ranking invariant affected result:** yes — Lead-result invariant: generic local improvement cannot outrank a clearly stronger, well-supported consequence.
- **Next four candidate stories:**
  1. **83.425** — Memphis never receives the Bane draft-night path (`traded_pick_cascade` / `certain` / `league`)
     components: historical_divergence=10.0, causal_reach=7.5, fan_relevance=9.0, specificity=8.0, surprise=9.0, franchise_identity=8.5, confidence=10.0, novelty=9.0; bonuses: named_certain_historical_event (8.0); penalties: None (penalty)
  2. **78.595** — Philadelphia loses Maxey's homegrown star path (`player_career` / `certain` / `league`)
     components: historical_divergence=10.0, causal_reach=3.3000000000000003, fan_relevance=10.0, specificity=8.0, surprise=9.0, franchise_identity=7.5, confidence=10.0, novelty=9.0; bonuses: named_certain_historical_event (8.0); penalties: None (penalty)
  3. **77.555** — Indiana no longer gets Haliburton as its franchise creation engine; Sacramento loses the asset that returned an All-Star big. (`downstream_trade` / `certain` / `league`)
     components: historical_divergence=10.0, causal_reach=9.700000000000001, fan_relevance=10.0, specificity=8.0, surprise=7.5, franchise_identity=8.5, confidence=10.0, novelty=9.0; bonuses: None (bonus); penalties: None (penalty)
  4. **77.555** — Memphis loses Bane's low-maintenance shooting and playoff-fit wing value. (`downstream_trade` / `certain` / `league`)
     components: historical_divergence=10.0, causal_reach=9.700000000000001, fan_relevance=10.0, specificity=8.0, surprise=7.5, franchise_identity=8.5, confidence=10.0, novelty=9.0; bonuses: None (bonus); penalties: None (penalty)
- **Stories current data could not represent:**
  - `displaced_player_lands_elsewhere` (cannot_represent): Stay-with-drafter reports erased history for players pulled into the Top 3; it does not invent alternate destinations for real Top 3 players who were not selected (anthony-edwards, james-wiseman, lamelo-ball).

**Human review**

| Verdict (Gold / Good / Correct but boring / Wrong lead / Unsupported) |  |
| Send-to-a-friend score (1–5) |  |
| Most important actual consequence |  |
| Better lead angle |  |
| Missing historical fact or dependency |  |
| Certainty correction |  |
| Notes |  |

### C16 — MIN drafts Hayes #1

- **Bucket:** avoided_underperformer
- **Why included:** Team avoiding an underperforming developmental pick
- **Counterfactual selection:** #1 killian-hayes, #2 james-wiseman, #3 lamelo-ball
- **Selected lead headline:** Detroit avoids the Hayes developmental dead end
- **Reader-facing explanation:** Pulling Hayes into the Top 3 erases Detroit's real developmental runway that produced no lasting value.
- **Consequence category:** `negative_outcome_avoided`
- **Candidate class:** `negative_outcome_avoided`
- **Certainty:** `certain`
- **Scope:** `league`
- **Full causal path:** Minnesota Timberwolves draft Killian Hayes at pick 1. Counterfactual Top 3 consumes Hayes → Detroit never drafts him → the low-value developmental path disappears. This removes almost nothing durable and may help Detroit more than it hurts.
- **Lead score:** 61.77 (components: historical_divergence=6.5, causal_reach=3.3000000000000003, fan_relevance=4.0, specificity=8.0, surprise=9.0, franchise_identity=2.5, confidence=10.0, novelty=9.0)
- **Bonuses:** named_certain_historical_event (8.0)
- **Penalties:** None (penalty)
- **Ranking invariant affected result:** no
- **Next four candidate stories:**
  1. **53.06** — Timberwolves pay an identity tax in the win column (`franchise_turning_point` / `strong_inference` / `drafting_team`)
     components: historical_divergence=9.0, causal_reach=4.0, fan_relevance=9.0, specificity=5.0, surprise=1.2000000000000002, franchise_identity=7.5, confidence=6.4, novelty=7.0; bonuses: None (bonus); penalties: None (penalty)
  2. **46.35** — Detroit loses almost nothing durable when Hayes never arrives. (`negative_outcome_avoided` / `strong_inference` / `league`)
     components: historical_divergence=3.5, causal_reach=5.5, fan_relevance=3.0, specificity=8.0, surprise=6.0, franchise_identity=2.5, confidence=8.0, novelty=9.0; bonuses: None (bonus); penalties: None (penalty)
- **Stories current data could not represent:**
  - `displaced_player_lands_elsewhere` (cannot_represent): Stay-with-drafter reports erased history for players pulled into the Top 3; it does not invent alternate destinations for real Top 3 players who were not selected (anthony-edwards).

**Human review**

| Verdict (Gold / Good / Correct but boring / Wrong lead / Unsupported) |  |
| Send-to-a-friend score (1–5) |  |
| Most important actual consequence |  |
| Better lead angle |  |
| Missing historical fact or dependency |  |
| Certainty correction |  |
| Notes |  |

### C17 — GSW drafts Okoro #2

- **Bucket:** low_ripple
- **Why included:** Weak historical ripple / replaceable role
- **Counterfactual selection:** #1 anthony-edwards, #2 isaac-okoro, #3 lamelo-ball
- **Selected lead headline:** Cleveland no longer gets Okoro as its early point-of-attack wing stopper.
- **Reader-facing explanation:** Cleveland loses its point-of-attack defender, but the roles around him were rebuilt several times anyway.
- **Consequence category:** `roster_construction`
- **Candidate class:** `no_meaningful_downstream_ripple`
- **Certainty:** `strong_inference`
- **Scope:** `league`
- **Full causal path:** Isaac Okoro is drafted by Golden State Warriors at pick 2 → never reaches Cleveland Cavaliers. The defensive assignment was useful, but Cleveland's rise was built on later additions more than this path.
- **Lead score:** 44.91 (components: historical_divergence=3.5, causal_reach=5.5, fan_relevance=3.0, specificity=8.0, surprise=6.0, franchise_identity=2.5, confidence=6.4, novelty=9.0)
- **Bonuses:** None (bonus)
- **Penalties:** None (penalty)
- **Ranking invariant affected result:** no
- **Next four candidate stories:**
  1. **35.71** — Warriors flip roster identity more than the standings (`roster_construction` / `strong_inference` / `drafting_team`)
     components: historical_divergence=1.0, causal_reach=4.0, fan_relevance=4.0, specificity=5.0, surprise=4.0, franchise_identity=4.0, confidence=6.4, novelty=7.0; bonuses: None (bonus); penalties: None (penalty)
- **Stories current data could not represent:**
  - `displaced_player_lands_elsewhere` (cannot_represent): Stay-with-drafter reports erased history for players pulled into the Top 3; it does not invent alternate destinations for real Top 3 players who were not selected (james-wiseman).

**Human review**

| Verdict (Gold / Good / Correct but boring / Wrong lead / Unsupported) |  |
| Send-to-a-friend score (1–5) |  |
| Most important actual consequence |  |
| Better lead angle |  |
| Missing historical fact or dependency |  |
| Certainty correction |  |
| Notes |  |

### C18 — CHA drafts Okongwu #3

- **Bucket:** low_ripple
- **Why included:** Limited downstream; Charlotte identity loss may dominate
- **Counterfactual selection:** #1 anthony-edwards, #2 james-wiseman, #3 onyeka-okongwu
- **Selected lead headline:** Hornets lose their franchise identity engine
- **Reader-facing explanation:** Onyeka Okongwu instead of LaMelo Ball costs Charlotte its offensive hub — playoff path gets harder in this directional model.
- **Consequence category:** `franchise_turning_point`
- **Candidate class:** `franchise_loses_drafted_star`
- **Certainty:** `strong_inference`
- **Scope:** `drafting_team`
- **Full causal path:** Pick 3: Onyeka Okongwu instead of LaMelo Ball on Charlotte Hornets → modeled -5 peak win delta and identity shift 4 (primary factor: creation).
- **Lead score:** 55.16 (components: historical_divergence=9.0, causal_reach=4.0, fan_relevance=9.0, specificity=6.0, surprise=2.25, franchise_identity=7.5, confidence=6.4, novelty=7.0)
- **Bonuses:** None (bonus)
- **Penalties:** None (penalty)
- **Ranking invariant affected result:** no
- **Next four candidate stories:**
  1. **43.86** — Atlanta no longer gets Okongwu as its young frontcourt succession plan. (`roster_construction` / `strong_inference` / `league`)
     components: historical_divergence=3.5, causal_reach=5.5, fan_relevance=3.0, specificity=7.0, surprise=6.0, franchise_identity=2.5, confidence=6.4, novelty=9.0; bonuses: None (bonus); penalties: None (penalty)
- **Stories current data could not represent:**
  - `displaced_player_lands_elsewhere` (cannot_represent): Stay-with-drafter reports erased history for players pulled into the Top 3; it does not invent alternate destinations for real Top 3 players who were not selected (lamelo-ball).

**Human review**

| Verdict (Gold / Good / Correct but boring / Wrong lead / Unsupported) |  |
| Send-to-a-friend score (1–5) |  |
| Most important actual consequence |  |
| Better lead angle |  |
| Missing historical fact or dependency |  |
| Certainty correction |  |
| Notes |  |

### C19 — Reality board (baseline)

- **Bucket:** certain_local_vs_speculative
- **Why included:** No meaningful rewrite — baseline control
- **Counterfactual selection:** #1 anthony-edwards, #2 james-wiseman, #3 lamelo-ball
- **Selected lead headline:** Reality holds
- **Reader-facing explanation:** The Top 3 matches the real 2020 board, so there is no fallout to score.
- **Consequence category:** `immediate_fit`
- **Certainty:** `certain`
- **Scope:** `league`
- **Full causal path:** No pick changed, so no historical dependency is broken.
- **Lead score:** 0.0 (components: (none))
- **Bonuses:** None (bonus)
- **Penalties:** None (penalty)
- **Ranking invariant affected result:** no
- **Next four candidate stories:**
  (none)
- **Stories current data could not represent:** none flagged for this scenario

**Human review**

| Verdict (Gold / Good / Correct but boring / Wrong lead / Unsupported) |  |
| Send-to-a-friend score (1–5) |  |
| Most important actual consequence |  |
| Better lead angle |  |
| Missing historical fact or dependency |  |
| Certainty correction |  |
| Notes |  |

### C20 — CHA drafts Haliburton #3

- **Bucket:** star_into_top3
- **Why included:** Star into Top 3; Hornets identity vs Pacers/Kings hinge
- **Counterfactual selection:** #1 anthony-edwards, #2 james-wiseman, #3 tyrese-haliburton
- **Selected lead headline:** The Haliburton-for-Sabonis trade disappears
- **Reader-facing explanation:** If Haliburton never reaches Sacramento, the exact trade that sent him to Indiana for Domantas Sabonis cannot occur.
- **Consequence category:** `downstream_trade`
- **Candidate class:** `downstream_trade_erased`
- **Certainty:** `certain`
- **Scope:** `league`
- **Full causal path:** Charlotte Hornets draft Tyrese Haliburton at pick 3. Counterfactual drafting team selects Haliburton → he never becomes Sacramento's draft asset → the February 2022 Haliburton-for-Sabonis package cannot be assembled → Indiana never receives that creation engine via that trade and Sacramento never receives Sabonis via that return.
- **Lead score:** 86.84 (components: historical_divergence=10.0, causal_reach=8.600000000000001, fan_relevance=10.0, specificity=9.0, surprise=9.0, franchise_identity=8.5, confidence=10.0, novelty=9.0)
- **Bonuses:** named_certain_historical_event (8.0)
- **Penalties:** None (penalty)
- **Ranking invariant affected result:** yes — Lead-result invariant: generic local improvement cannot outrank a clearly stronger, well-supported consequence.
- **Next four candidate stories:**
  1. **77.555** — Indiana no longer gets Haliburton as its franchise creation engine; Sacramento loses the asset that returned an All-Star big. (`downstream_trade` / `certain` / `league`)
     components: historical_divergence=10.0, causal_reach=9.700000000000001, fan_relevance=10.0, specificity=8.0, surprise=7.5, franchise_identity=8.5, confidence=10.0, novelty=9.0; bonuses: None (bonus); penalties: None (penalty)
  2. **63.845** — Indiana's Haliburton-centered roster direction changes (`franchise_turning_point` / `strong_inference` / `league`)
     components: historical_divergence=10.0, causal_reach=3.3000000000000003, fan_relevance=10.0, specificity=9.0, surprise=9.0, franchise_identity=7.5, confidence=8.0, novelty=9.0; bonuses: None (bonus); penalties: duplicate_cluster_rewrite (6.0)
  3. **60.17** — Sacramento's Sabonis-centered construction takes another route (`franchise_turning_point` / `strong_inference` / `league`)
     components: historical_divergence=9.5, causal_reach=3.3000000000000003, fan_relevance=10.0, specificity=9.0, surprise=9.0, franchise_identity=7.5, confidence=8.0, novelty=9.0; bonuses: None (bonus); penalties: duplicate_cluster_rewrite (9.0)
  4. **35.888** — Hornets upgrade their offensive hub (`immediate_fit` / `strong_inference` / `drafting_team`)
     components: historical_divergence=1.6500000000000001, causal_reach=4.0, fan_relevance=4.0, specificity=5.0, surprise=3.3, franchise_identity=4.0, confidence=6.4, novelty=7.0; bonuses: None (bonus); penalties: None (penalty)
- **Stories current data could not represent:**
  - `displaced_player_lands_elsewhere` (cannot_represent): Stay-with-drafter reports erased history for players pulled into the Top 3; it does not invent alternate destinations for real Top 3 players who were not selected (lamelo-ball).

**Human review**

| Verdict (Gold / Good / Correct but boring / Wrong lead / Unsupported) |  |
| Send-to-a-friend score (1–5) |  |
| Most important actual consequence |  |
| Better lead angle |  |
| Missing historical fact or dependency |  |
| Certainty correction |  |
| Notes |  |

### C21 — MIN drafts Haliburton #1

- **Bucket:** star_into_top3
- **Why included:** Star into #1; Edwards path vs Haliburton trade hinge
- **Counterfactual selection:** #1 tyrese-haliburton, #2 james-wiseman, #3 lamelo-ball
- **Selected lead headline:** The Haliburton-for-Sabonis trade disappears
- **Reader-facing explanation:** If Haliburton never reaches Sacramento, the exact trade that sent him to Indiana for Domantas Sabonis cannot occur.
- **Consequence category:** `downstream_trade`
- **Candidate class:** `downstream_trade_erased`
- **Certainty:** `certain`
- **Scope:** `league`
- **Full causal path:** Minnesota Timberwolves draft Tyrese Haliburton at pick 1. Counterfactual drafting team selects Haliburton → he never becomes Sacramento's draft asset → the February 2022 Haliburton-for-Sabonis package cannot be assembled → Indiana never receives that creation engine via that trade and Sacramento never receives Sabonis via that return.
- **Lead score:** 86.84 (components: historical_divergence=10.0, causal_reach=8.600000000000001, fan_relevance=10.0, specificity=9.0, surprise=9.0, franchise_identity=8.5, confidence=10.0, novelty=9.0)
- **Bonuses:** named_certain_historical_event (8.0)
- **Penalties:** None (penalty)
- **Ranking invariant affected result:** no
- **Next four candidate stories:**
  1. **77.555** — Indiana no longer gets Haliburton as its franchise creation engine; Sacramento loses the asset that returned an All-Star big. (`downstream_trade` / `certain` / `league`)
     components: historical_divergence=10.0, causal_reach=9.700000000000001, fan_relevance=10.0, specificity=8.0, surprise=7.5, franchise_identity=8.5, confidence=10.0, novelty=9.0; bonuses: None (bonus); penalties: None (penalty)
  2. **63.845** — Indiana's Haliburton-centered roster direction changes (`franchise_turning_point` / `strong_inference` / `league`)
     components: historical_divergence=10.0, causal_reach=3.3000000000000003, fan_relevance=10.0, specificity=9.0, surprise=9.0, franchise_identity=7.5, confidence=8.0, novelty=9.0; bonuses: None (bonus); penalties: duplicate_cluster_rewrite (6.0)
  3. **60.17** — Sacramento's Sabonis-centered construction takes another route (`franchise_turning_point` / `strong_inference` / `league`)
     components: historical_divergence=9.5, causal_reach=3.3000000000000003, fan_relevance=10.0, specificity=9.0, surprise=9.0, franchise_identity=7.5, confidence=8.0, novelty=9.0; bonuses: None (bonus); penalties: duplicate_cluster_rewrite (9.0)
  4. **29.41** — Timberwolves change style more than wins (`roster_construction` / `strong_inference` / `drafting_team`)
     components: historical_divergence=0.0, causal_reach=4.0, fan_relevance=1.0, specificity=5.0, surprise=4.0, franchise_identity=2.5, confidence=6.4, novelty=7.0; bonuses: None (bonus); penalties: None (penalty)
- **Stories current data could not represent:**
  - `displaced_player_lands_elsewhere` (cannot_represent): Stay-with-drafter reports erased history for players pulled into the Top 3; it does not invent alternate destinations for real Top 3 players who were not selected (anthony-edwards).

**Human review**

| Verdict (Gold / Good / Correct but boring / Wrong lead / Unsupported) |  |
| Send-to-a-friend score (1–5) |  |
| Most important actual consequence |  |
| Better lead angle |  |
| Missing historical fact or dependency |  |
| Certainty correction |  |
| Notes |  |

### C22 — Wiseman to Charlotte, LaMelo to GSW, Edwards holds

- **Bucket:** franchise_identity
- **Why included:** Identity swaps without outside high-tier pull
- **Counterfactual selection:** #1 anthony-edwards, #2 lamelo-ball, #3 james-wiseman
- **Selected lead headline:** Hornets lose their franchise identity engine
- **Reader-facing explanation:** James Wiseman instead of LaMelo Ball costs Charlotte its offensive hub — playoff path gets harder in this directional model.
- **Consequence category:** `franchise_turning_point`
- **Candidate class:** `franchise_loses_drafted_star`
- **Certainty:** `strong_inference`
- **Scope:** `drafting_team`
- **Full causal path:** Pick 3: James Wiseman instead of LaMelo Ball on Charlotte Hornets → modeled -7 peak win delta and identity shift 6 (primary factor: creation).
- **Lead score:** 54.46 (components: historical_divergence=9.0, causal_reach=4.0, fan_relevance=9.0, specificity=6.0, surprise=1.5500000000000003, franchise_identity=7.5, confidence=6.4, novelty=7.0)
- **Bonuses:** None (bonus)
- **Penalties:** None (penalty)
- **Ranking invariant affected result:** yes — Lead-result invariant: generic local improvement cannot outrank a clearly stronger, well-supported consequence.
- **Next four candidate stories:**
  1. **19.367** — Warriors gain the cleanest late-Steph runway (`contender_window` / `strong_inference` / `drafting_team`)
     components: historical_divergence=4.95, causal_reach=4.0, fan_relevance=9.0, specificity=2.5, surprise=1.5500000000000003, franchise_identity=7.5, confidence=6.4, novelty=0.0; bonuses: None (bonus); penalties: generic_local_window (12.0); repeated_dynasty_window_framing (8.0)
- **Stories current data could not represent:**
  - `displaced_player_lands_elsewhere` (cannot_represent): Stay-with-drafter reports erased history for players pulled into the Top 3; it does not invent alternate destinations for real Top 3 players who were not selected (james-wiseman, lamelo-ball).

**Human review**

| Verdict (Gold / Good / Correct but boring / Wrong lead / Unsupported) |  |
| Send-to-a-friend score (1–5) |  |
| Most important actual consequence |  |
| Better lead angle |  |
| Missing historical fact or dependency |  |
| Certainty correction |  |
| Notes |  |

### C23 — GSW drafts Williams #2

- **Bucket:** cap_flexibility_case
- **Why included:** Extension/cap flexibility without Charlotte losing LaMelo
- **Counterfactual selection:** #1 anthony-edwards, #2 patrick-williams, #3 lamelo-ball
- **Selected lead headline:** Chicago never gives Patrick Williams his historical extension
- **Reader-facing explanation:** If Williams is consumed by the Top 3 rewrite, he is never on Chicago, so the exact extension Chicago later gave him cannot occur.
- **Consequence category:** `avoided_contract`
- **Candidate class:** `bad_draft_or_extension_avoided`
- **Certainty:** `certain`
- **Scope:** `league`
- **Full causal path:** Golden State Warriors draft Patrick Williams at pick 2. Counterfactual Top 3 drafts Williams → he never reaches Chicago at pick 4 → Chicago cannot extend the player it never drafted → that exact contract obligation disappears.
- **Lead score:** 66.97 (components: historical_divergence=9.5, causal_reach=3.3000000000000003, fan_relevance=6.0, specificity=7.0, surprise=9.0, franchise_identity=2.5, confidence=10.0, novelty=9.0)
- **Bonuses:** named_certain_historical_event (8.0)
- **Penalties:** None (penalty)
- **Ranking invariant affected result:** no
- **Next four candidate stories:**
  1. **48.47** — Chicago has more mid-2020s financial flexibility without the Williams extension (`cap_flexibility` / `strong_inference` / `league`)
     components: historical_divergence=7.5, causal_reach=3.3000000000000003, fan_relevance=6.0, specificity=7.0, surprise=9.0, franchise_identity=2.5, confidence=8.0, novelty=9.0; bonuses: None (bonus); penalties: duplicate_cluster_rewrite (6.0)
  2. **44.91** — Chicago no longer gets Williams as its long, switchable wing stabilizer. (`avoided_contract` / `strong_inference` / `league`)
     components: historical_divergence=3.5, causal_reach=5.5, fan_relevance=3.0, specificity=8.0, surprise=6.0, franchise_identity=2.5, confidence=6.4, novelty=9.0; bonuses: None (bonus); penalties: None (penalty)
  3. **35.71** — Warriors flip roster identity more than the standings (`roster_construction` / `strong_inference` / `drafting_team`)
     components: historical_divergence=1.0, causal_reach=4.0, fan_relevance=4.0, specificity=5.0, surprise=4.0, franchise_identity=4.0, confidence=6.4, novelty=7.0; bonuses: None (bonus); penalties: None (penalty)
  4. **21.02** — Chicago uses the freed money to sign free agents and become more competitive (`roster_construction` / `speculative` / `league`)
     components: historical_divergence=8.5, causal_reach=3.3000000000000003, fan_relevance=4.0, specificity=7.0, surprise=9.0, franchise_identity=2.5, confidence=4.0, novelty=9.0; bonuses: None (bonus); penalties: speculative_overreach (20.0); duplicate_cluster_rewrite (9.0)
- **Stories current data could not represent:**
  - `displaced_player_lands_elsewhere` (cannot_represent): Stay-with-drafter reports erased history for players pulled into the Top 3; it does not invent alternate destinations for real Top 3 players who were not selected (james-wiseman).

**Human review**

| Verdict (Gold / Good / Correct but boring / Wrong lead / Unsupported) |  |
| Send-to-a-friend score (1–5) |  |
| Most important actual consequence |  |
| Better lead angle |  |
| Missing historical fact or dependency |  |
| Certainty correction |  |
| Notes |  |

### C24 — CHA drafts Cole Anthony #3

- **Bucket:** secondary_scoring
- **Why included:** Low-tier path removal vs Charlotte identity
- **Counterfactual selection:** #1 anthony-edwards, #2 james-wiseman, #3 cole-anthony
- **Selected lead headline:** Hornets lose their franchise identity engine
- **Reader-facing explanation:** Cole Anthony instead of LaMelo Ball costs Charlotte its offensive hub — playoff path gets harder in this directional model.
- **Consequence category:** `franchise_turning_point`
- **Candidate class:** `franchise_loses_drafted_star`
- **Certainty:** `strong_inference`
- **Scope:** `drafting_team`
- **Full causal path:** Pick 3: Cole Anthony instead of LaMelo Ball on Charlotte Hornets → modeled -5 peak win delta and identity shift 5 (primary factor: creation).
- **Lead score:** 55.16 (components: historical_divergence=9.0, causal_reach=4.0, fan_relevance=9.0, specificity=6.0, surprise=2.25, franchise_identity=7.5, confidence=6.4, novelty=7.0)
- **Bonuses:** None (bonus)
- **Penalties:** None (penalty)
- **Ranking invariant affected result:** no
- **Next four candidate stories:**
  1. **43.86** — Orlando no longer gets Anthony as its bench shot-creation bridge. (`roster_construction` / `strong_inference` / `league`)
     components: historical_divergence=3.5, causal_reach=5.5, fan_relevance=3.0, specificity=7.0, surprise=6.0, franchise_identity=2.5, confidence=6.4, novelty=9.0; bonuses: None (bonus); penalties: None (penalty)
- **Stories current data could not represent:**
  - `displaced_player_lands_elsewhere` (cannot_represent): Stay-with-drafter reports erased history for players pulled into the Top 3; it does not invent alternate destinations for real Top 3 players who were not selected (lamelo-ball).

**Human review**

| Verdict (Gold / Good / Correct but boring / Wrong lead / Unsupported) |  |
| Send-to-a-friend score (1–5) |  |
| Most important actual consequence |  |
| Better lead angle |  |
| Missing historical fact or dependency |  |
| Certainty correction |  |
| Notes |  |

### C25 — MIN drafts Toppin #1

- **Bucket:** rotation_downstream
- **Why included:** Downstream rotation path (Indiana) — obscure multi-team
- **Counterfactual selection:** #1 obi-toppin, #2 james-wiseman, #3 lamelo-ball
- **Selected lead headline:** Indiana loses Toppin's bench finishing path; New York loses a modest trade chip.
- **Reader-facing explanation:** Indiana loses bench scoring from a deep playoff rotation; New York loses a modest trade chip.
- **Consequence category:** `downstream_trade`
- **Candidate class:** `downstream_trade_erased`
- **Certainty:** `certain`
- **Scope:** `league`
- **Full causal path:** Obi Toppin is drafted by Minnesota Timberwolves at pick 1 → never reaches New York Knicks → the later path to Indiana Pacers cannot occur in its real form. Rotation-level scoring, not identity-level creation — Indiana's ceiling was still set by its guards.
- **Lead score:** 59.15 (components: historical_divergence=4.5, causal_reach=9.700000000000001, fan_relevance=3.0, specificity=8.0, surprise=7.5, franchise_identity=6.5, confidence=8.799999999999999, novelty=9.0)
- **Bonuses:** None (bonus)
- **Penalties:** None (penalty)
- **Ranking invariant affected result:** no
- **Next four candidate stories:**
  1. **53.41** — Timberwolves pay an identity tax in the win column (`franchise_turning_point` / `strong_inference` / `drafting_team`)
     components: historical_divergence=9.0, causal_reach=4.0, fan_relevance=9.0, specificity=5.0, surprise=1.5500000000000003, franchise_identity=7.5, confidence=6.4, novelty=7.0; bonuses: None (bonus); penalties: None (penalty)
- **Stories current data could not represent:**
  - `displaced_player_lands_elsewhere` (cannot_represent): Stay-with-drafter reports erased history for players pulled into the Top 3; it does not invent alternate destinations for real Top 3 players who were not selected (anthony-edwards).

**Human review**

| Verdict (Gold / Good / Correct but boring / Wrong lead / Unsupported) |  |
| Send-to-a-friend score (1–5) |  |
| Most important actual consequence |  |
| Better lead angle |  |
| Missing historical fact or dependency |  |
| Certainty correction |  |
| Notes |  |

### C26 — Edwards to GSW, Wiseman to MIN, LaMelo holds

- **Bucket:** strong_local_outcome
- **Why included:** Strong local / window outcomes; no outside pull
- **Counterfactual selection:** #1 james-wiseman, #2 anthony-edwards, #3 lamelo-ball
- **Selected lead headline:** Timberwolves pay an identity tax in the win column
- **Reader-facing explanation:** James Wiseman over Anthony Edwards weakens creation — five-year shape softens without fake certainty.
- **Consequence category:** `franchise_turning_point`
- **Candidate class:** `franchise_loses_drafted_star`
- **Certainty:** `strong_inference`
- **Scope:** `drafting_team`
- **Full causal path:** Pick 1: James Wiseman instead of Anthony Edwards on Minnesota Timberwolves → modeled -8 peak win delta and identity shift 7 (primary factor: creation).
- **Lead score:** 53.06 (components: historical_divergence=9.0, causal_reach=4.0, fan_relevance=9.0, specificity=5.0, surprise=1.2000000000000002, franchise_identity=7.5, confidence=6.4, novelty=7.0)
- **Bonuses:** None (bonus)
- **Penalties:** None (penalty)
- **Ranking invariant affected result:** yes — Lead-result invariant: generic local improvement cannot outrank a clearly stronger, well-supported consequence.
- **Next four candidate stories:**
  1. **19.017** — Warriors gain the cleanest late-Steph runway (`contender_window` / `strong_inference` / `drafting_team`)
     components: historical_divergence=4.95, causal_reach=4.0, fan_relevance=9.0, specificity=2.5, surprise=1.2000000000000002, franchise_identity=7.5, confidence=6.4, novelty=0.0; bonuses: None (bonus); penalties: generic_local_window (12.0); repeated_dynasty_window_framing (8.0)
- **Stories current data could not represent:**
  - `displaced_player_lands_elsewhere` (cannot_represent): Stay-with-drafter reports erased history for players pulled into the Top 3; it does not invent alternate destinations for real Top 3 players who were not selected (anthony-edwards, james-wiseman).

**Human review**

| Verdict (Gold / Good / Correct but boring / Wrong lead / Unsupported) |  |
| Send-to-a-friend score (1–5) |  |
| Most important actual consequence |  |
| Better lead angle |  |
| Missing historical fact or dependency |  |
| Certainty correction |  |
| Notes |  |

### C27 — Maxey #1, Bane #2, Williams #3

- **Bucket:** multiple_competitive
- **Why included:** Homegrown star + routing + extension/cap compete
- **Counterfactual selection:** #1 tyrese-maxey, #2 desmond-bane, #3 patrick-williams
- **Selected lead headline:** Memphis never receives the Bane draft-night path
- **Reader-facing explanation:** Pulling Bane into the Top 3 erases the late-first-round / draft-night routing that put him next to Memphis's young core.
- **Consequence category:** `traded_pick_cascade`
- **Candidate class:** `draft_night_routing_changes`
- **Certainty:** `certain`
- **Scope:** `league`
- **Full causal path:** Golden State Warriors draft Desmond Bane at pick 2. Counterfactual Top 3 consumes Bane → he is unavailable at the real late-first slot → Memphis never receives that movement shooter via the historical draft-night path → Memphis spacing/secondary-creation construction changes.
- **Lead score:** 83.425 (components: historical_divergence=10.0, causal_reach=7.5, fan_relevance=9.0, specificity=8.0, surprise=9.0, franchise_identity=8.5, confidence=10.0, novelty=9.0)
- **Bonuses:** named_certain_historical_event (8.0)
- **Penalties:** None (penalty)
- **Ranking invariant affected result:** yes — Lead-result invariant: generic local improvement cannot outrank a clearly stronger, well-supported consequence.
- **Next four candidate stories:**
  1. **78.595** — Philadelphia loses Maxey's homegrown star path (`player_career` / `certain` / `league`)
     components: historical_divergence=10.0, causal_reach=3.3000000000000003, fan_relevance=10.0, specificity=8.0, surprise=9.0, franchise_identity=7.5, confidence=10.0, novelty=9.0; bonuses: named_certain_historical_event (8.0); penalties: None (penalty)
  2. **77.555** — Memphis loses Bane's low-maintenance shooting and playoff-fit wing value. (`downstream_trade` / `certain` / `league`)
     components: historical_divergence=10.0, causal_reach=9.700000000000001, fan_relevance=10.0, specificity=8.0, surprise=7.5, franchise_identity=8.5, confidence=10.0, novelty=9.0; bonuses: None (bonus); penalties: None (penalty)
  3. **67.275** — Philadelphia loses Maxey's speed pressure and second-side scoring bridge. (`franchise_turning_point` / `strong_inference` / `league`)
     components: historical_divergence=10.0, causal_reach=5.5, fan_relevance=10.0, specificity=7.0, surprise=6.0, franchise_identity=7.5, confidence=8.0, novelty=9.0; bonuses: None (bonus); penalties: None (penalty)
  4. **66.97** — Chicago never gives Patrick Williams his historical extension (`avoided_contract` / `certain` / `league`)
     components: historical_divergence=9.5, causal_reach=3.3000000000000003, fan_relevance=6.0, specificity=7.0, surprise=9.0, franchise_identity=2.5, confidence=10.0, novelty=9.0; bonuses: named_certain_historical_event (8.0); penalties: None (penalty)
- **Stories current data could not represent:**
  - `displaced_player_lands_elsewhere` (cannot_represent): Stay-with-drafter reports erased history for players pulled into the Top 3; it does not invent alternate destinations for real Top 3 players who were not selected (anthony-edwards, james-wiseman, lamelo-ball).

**Human review**

| Verdict (Gold / Good / Correct but boring / Wrong lead / Unsupported) |  |
| Send-to-a-friend score (1–5) |  |
| Most important actual consequence |  |
| Better lead angle |  |
| Missing historical fact or dependency |  |
| Certainty correction |  |
| Notes |  |

### C28 — Avdija #1, Nesmith #2, Okoro #3

- **Bucket:** famous_vs_obscure
- **Why included:** Mostly medium/low ripples; tests over-promotion of multi-team labels
- **Counterfactual selection:** #1 deni-avdija, #2 aaron-nesmith, #3 isaac-okoro
- **Selected lead headline:** The Avdija trade path to Portland disappears
- **Reader-facing explanation:** Pulling Avdija into the Top 3 erases Washington's later trade chip and Portland's breakout starting-forward runway via that deal.
- **Consequence category:** `downstream_trade`
- **Candidate class:** `downstream_trade_erased`
- **Certainty:** `certain`
- **Scope:** `league`
- **Full causal path:** Minnesota Timberwolves draft Deni Avdija at pick 1. Counterfactual Top 3 consumes Avdija → Washington never holds that asset → the historical Wizards-to-Blazers pathway cannot occur → Portland never receives that breakout connector via that trade.
- **Lead score:** 78.35 (components: historical_divergence=9.5, causal_reach=7.5, fan_relevance=7.0, specificity=8.0, surprise=9.0, franchise_identity=6.5, confidence=10.0, novelty=9.0)
- **Bonuses:** named_certain_historical_event (8.0)
- **Penalties:** None (penalty)
- **Ranking invariant affected result:** yes — Lead-result invariant: generic local improvement cannot outrank a clearly stronger, well-supported consequence.
- **Next four candidate stories:**
  1. **75.9** — Indiana loses Nesmith's traded playoff-wing path (`downstream_trade` / `certain` / `league`)
     components: historical_divergence=8.5, causal_reach=7.5, fan_relevance=6.0, specificity=8.0, surprise=9.0, franchise_identity=6.5, confidence=10.0, novelty=9.0; bonuses: named_certain_historical_event (8.0); penalties: None (penalty)
  2. **67.58** — Indiana loses Nesmith's starting playoff-wing path; Boston loses a small piece of a larger trade. (`downstream_trade` / `certain` / `league`)
     components: historical_divergence=7.5, causal_reach=9.700000000000001, fan_relevance=6.0, specificity=8.0, surprise=7.5, franchise_identity=6.5, confidence=10.0, novelty=9.0; bonuses: None (bonus); penalties: None (penalty)
  3. **63.18** — Portland loses Avdija's breakout starting-forward runway; Washington loses the asset that returned him. (`avoided_contract` / `certain` / `league`)
     components: historical_divergence=7.5, causal_reach=9.700000000000001, fan_relevance=6.0, specificity=8.0, surprise=7.5, franchise_identity=2.5, confidence=10.0, novelty=9.0; bonuses: None (bonus); penalties: None (penalty)
  4. **54.46** — Hornets lose their franchise identity engine (`franchise_turning_point` / `strong_inference` / `drafting_team`)
     components: historical_divergence=9.0, causal_reach=4.0, fan_relevance=9.0, specificity=6.0, surprise=1.5500000000000003, franchise_identity=7.5, confidence=6.4, novelty=7.0; bonuses: None (bonus); penalties: None (penalty)
- **Stories current data could not represent:**
  - `displaced_player_lands_elsewhere` (cannot_represent): Stay-with-drafter reports erased history for players pulled into the Top 3; it does not invent alternate destinations for real Top 3 players who were not selected (anthony-edwards, james-wiseman, lamelo-ball).

**Human review**

| Verdict (Gold / Good / Correct but boring / Wrong lead / Unsupported) |  |
| Send-to-a-friend score (1–5) |  |
| Most important actual consequence |  |
| Better lead angle |  |
| Missing historical fact or dependency |  |
| Certainty correction |  |
| Notes |  |

### C29 — GSW drafts Vassell #2

- **Bucket:** warriors_window
- **Why included:** Repeated Warriors/window framing risk vs Spurs builder piece
- **Counterfactual selection:** #1 anthony-edwards, #2 devin-vassell, #3 lamelo-ball
- **Selected lead headline:** San Antonio no longer gets Vassell as the wing built next to its young centerpiece.
- **Reader-facing explanation:** San Antonio loses the wing it was building next to its young centerpiece.
- **Consequence category:** `roster_construction`
- **Candidate class:** `franchise_era_or_identity_disappears`
- **Certainty:** `strong_inference`
- **Scope:** `league`
- **Full causal path:** Devin Vassell is drafted by Golden State Warriors at pick 2 → never reaches San Antonio Spurs. This is next-window wing value more than a 2024-25 standings lever within this model.
- **Lead score:** 53.7 (components: historical_divergence=6.5, causal_reach=5.5, fan_relevance=6.0, specificity=8.0, surprise=6.0, franchise_identity=2.5, confidence=8.0, novelty=9.0)
- **Bonuses:** None (bonus)
- **Penalties:** None (penalty)
- **Ranking invariant affected result:** no
- **Next four candidate stories:**
  1. **15.432** — Warriors gain the cleanest late-Steph runway (`contender_window` / `strong_inference` / `drafting_team`)
     components: historical_divergence=3.8500000000000005, causal_reach=4.0, fan_relevance=8.0, specificity=2.5, surprise=2.95, franchise_identity=5.0, confidence=6.4, novelty=0.0; bonuses: None (bonus); penalties: generic_local_window (12.0); repeated_dynasty_window_framing (8.0)
- **Stories current data could not represent:**
  - `displaced_player_lands_elsewhere` (cannot_represent): Stay-with-drafter reports erased history for players pulled into the Top 3; it does not invent alternate destinations for real Top 3 players who were not selected (james-wiseman).

**Human review**

| Verdict (Gold / Good / Correct but boring / Wrong lead / Unsupported) |  |
| Send-to-a-friend score (1–5) |  |
| Most important actual consequence |  |
| Better lead angle |  |
| Missing historical fact or dependency |  |
| Certainty correction |  |
| Notes |  |

### C30 — LaMelo #1, Haliburton #2, Williams #3

- **Bucket:** patrick_williams_variant
- **Why included:** Charlotte still loses LaMelo? No — LaMelo at MIN; CHA gets Williams; Hali hinge present
- **Counterfactual selection:** #1 lamelo-ball, #2 tyrese-haliburton, #3 patrick-williams
- **Selected lead headline:** The Haliburton-for-Sabonis trade disappears
- **Reader-facing explanation:** If Haliburton never reaches Sacramento, the exact trade that sent him to Indiana for Domantas Sabonis cannot occur.
- **Consequence category:** `downstream_trade`
- **Candidate class:** `downstream_trade_erased`
- **Certainty:** `certain`
- **Scope:** `league`
- **Full causal path:** Golden State Warriors draft Tyrese Haliburton at pick 2. Counterfactual drafting team selects Haliburton → he never becomes Sacramento's draft asset → the February 2022 Haliburton-for-Sabonis package cannot be assembled → Indiana never receives that creation engine via that trade and Sacramento never receives Sabonis via that return.
- **Lead score:** 86.84 (components: historical_divergence=10.0, causal_reach=8.600000000000001, fan_relevance=10.0, specificity=9.0, surprise=9.0, franchise_identity=8.5, confidence=10.0, novelty=9.0)
- **Bonuses:** named_certain_historical_event (8.0)
- **Penalties:** None (penalty)
- **Ranking invariant affected result:** yes — Lead-result invariant: generic local improvement cannot outrank a clearly stronger, well-supported consequence.
- **Next four candidate stories:**
  1. **77.555** — Indiana no longer gets Haliburton as its franchise creation engine; Sacramento loses the asset that returned an All-Star big. (`downstream_trade` / `certain` / `league`)
     components: historical_divergence=10.0, causal_reach=9.700000000000001, fan_relevance=10.0, specificity=8.0, surprise=7.5, franchise_identity=8.5, confidence=10.0, novelty=9.0; bonuses: None (bonus); penalties: None (penalty)
  2. **66.97** — Chicago never gives Patrick Williams his historical extension (`avoided_contract` / `certain` / `league`)
     components: historical_divergence=9.5, causal_reach=3.3000000000000003, fan_relevance=6.0, specificity=7.0, surprise=9.0, franchise_identity=2.5, confidence=10.0, novelty=9.0; bonuses: named_certain_historical_event (8.0); penalties: None (penalty)
  3. **63.845** — Indiana's Haliburton-centered roster direction changes (`franchise_turning_point` / `strong_inference` / `league`)
     components: historical_divergence=10.0, causal_reach=3.3000000000000003, fan_relevance=10.0, specificity=9.0, surprise=9.0, franchise_identity=7.5, confidence=8.0, novelty=9.0; bonuses: None (bonus); penalties: duplicate_cluster_rewrite (6.0)
  4. **60.17** — Sacramento's Sabonis-centered construction takes another route (`franchise_turning_point` / `strong_inference` / `league`)
     components: historical_divergence=9.5, causal_reach=3.3000000000000003, fan_relevance=10.0, specificity=9.0, surprise=9.0, franchise_identity=7.5, confidence=8.0, novelty=9.0; bonuses: None (bonus); penalties: duplicate_cluster_rewrite (9.0)
- **Stories current data could not represent:**
  - `displaced_player_lands_elsewhere` (cannot_represent): Stay-with-drafter reports erased history for players pulled into the Top 3; it does not invent alternate destinations for real Top 3 players who were not selected (anthony-edwards, james-wiseman, lamelo-ball).

**Human review**

| Verdict (Gold / Good / Correct but boring / Wrong lead / Unsupported) |  |
| Send-to-a-friend score (1–5) |  |
| Most important actual consequence |  |
| Better lead angle |  |
| Missing historical fact or dependency |  |
| Certainty correction |  |
| Notes |  |

### C31 — CHA drafts Okoro #3

- **Bucket:** no_meaningful_ripple
- **Why included:** Likely weak outside story; identity loss may be the whole story
- **Counterfactual selection:** #1 anthony-edwards, #2 james-wiseman, #3 isaac-okoro
- **Selected lead headline:** Hornets lose their franchise identity engine
- **Reader-facing explanation:** Isaac Okoro instead of LaMelo Ball costs Charlotte its offensive hub — playoff path gets harder in this directional model.
- **Consequence category:** `franchise_turning_point`
- **Candidate class:** `franchise_loses_drafted_star`
- **Certainty:** `strong_inference`
- **Scope:** `drafting_team`
- **Full causal path:** Pick 3: Isaac Okoro instead of LaMelo Ball on Charlotte Hornets → modeled -7 peak win delta and identity shift 5 (primary factor: creation).
- **Lead score:** 54.46 (components: historical_divergence=9.0, causal_reach=4.0, fan_relevance=9.0, specificity=6.0, surprise=1.5500000000000003, franchise_identity=7.5, confidence=6.4, novelty=7.0)
- **Bonuses:** None (bonus)
- **Penalties:** None (penalty)
- **Ranking invariant affected result:** no
- **Next four candidate stories:**
  1. **44.91** — Cleveland no longer gets Okoro as its early point-of-attack wing stopper. (`roster_construction` / `strong_inference` / `league`)
     components: historical_divergence=3.5, causal_reach=5.5, fan_relevance=3.0, specificity=8.0, surprise=6.0, franchise_identity=2.5, confidence=6.4, novelty=9.0; bonuses: None (bonus); penalties: None (penalty)
- **Stories current data could not represent:**
  - `displaced_player_lands_elsewhere` (cannot_represent): Stay-with-drafter reports erased history for players pulled into the Top 3; it does not invent alternate destinations for real Top 3 players who were not selected (lamelo-ball).

**Human review**

| Verdict (Gold / Good / Correct but boring / Wrong lead / Unsupported) |  |
| Send-to-a-friend score (1–5) |  |
| Most important actual consequence |  |
| Better lead angle |  |
| Missing historical fact or dependency |  |
| Certainty correction |  |
| Notes |  |

## Recurring editorial weaknesses to watch while labeling

1. **Historical-hinge gravity** — named trade/routing erasures are highly specific and often deserve to win, but the +8 named-event bonus can make them sticky even when a local franchise-identity loss is the real story.
2. **Reach via entity count** — `causal_reach` rewards more teams/players; obscure multi-team paths can look “bigger” than a singular famous local loss.
3. **Generic runway suppression** — necessary for Warriors/window spam, but can over-penalize legitimate contention-window leads when that truly is the story.
4. **Cap optimism** — avoided contracts can create flexibility candidates; successful spending/contention upgrades must stay speculative and non-lead.
5. **Stay-with-drafter silence** — alternate destinations for unselected real Top 3 stars (e.g. where LaMelo goes if Charlotte takes Williams) cannot be invented.
6. **Contracts ignored by MVP assumptions** — only authored ripple rows make extensions/cap stories compete; absence is a data gap, not a judgment that they do not matter.

## Next step

Fill the human-review columns. Do **not** retune weights, invariants, or category multipliers until Gold/Good/Wrong labels exist for this set.
