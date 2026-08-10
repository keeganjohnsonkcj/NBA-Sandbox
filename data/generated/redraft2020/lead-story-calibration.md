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
| `franchise_loses_drafted_star` | represented | C02, C03, C04, C05, C06, C09 | — |
| `franchise_gains_different_star` | represented | C01, C03, C04, C05, C06, C07 | — |
| `downstream_trade_erased` | represented | C01, C06, C07, C10, C11, C14 | — |
| `bad_draft_or_extension_avoided` | represented | C02, C14, C23, C27, C30 | — |
| `cap_flexibility_from_avoided_contract` | represented | C02, C14, C23, C27, C30 | — |
| `franchise_era_or_identity_disappears` | represented | C01, C02, C03, C04, C05, C06 | — |
| `contender_window_changes` | represented | C08, C11, C29 | — |
| `displaced_player_lands_elsewhere` | cannot_represent | — | Blocked by stay-with-drafter; do not invent alternate destinations. |
| `draft_night_routing_changes` | represented | C06, C07, C15, C27, C32 | — |
| `local_roster_fit_is_biggest_story` | represented | C17, C19, C21, C23, C28 | — |
| `negative_outcome_avoided` | represented | C08, C16 | — |
| `no_meaningful_downstream_ripple` | represented | C08, C10, C12, C16, C17, C18 | — |
| `explicit_top3_reassignment` | represented | C01, C03, C04, C05, C06, C07 | — |
| `whole_board_cascade` | represented | C15, C27, C32 | — |

## Ranking audit (pre-label)

- Lead category mix among 31 material scenarios: multi_team_ripple=11, franchise_turning_point=9, downstream_trade=5, roster_construction=3, traded_pick_cascade=1, player_career=1, avoided_contract=1
- Lead scope mix: league=21, drafting_team=10
- Multi-team candidates won the lead in 19/31 material scenarios (61%).
- Named historical-ripple events won in 5/31 (16%).
- Leads carrying the +8 `named_certain_historical_event` bonus: 4/31.
- Drafting-team leads: 10/31; of those, franchise-identity locals: 8.
- Invariant applied in 1/31 material scenarios.
- Scenarios with a speculative candidate in the top 3 by score: 0.
- AUDIT FLAG: Multi-team results win frequently. Check whether `causal_reach` (team-count and multi_team bump) is doing too much work versus fan relevance / franchise identity.
- Cap-flexibility candidates did not win any lead in this set (good if they remain supporting/strong_inference only).
- Patrick Williams case (C02) lead: “Charlotte passes on LaMelo Ball for Patrick Williams” (category=franchise_turning_point, certainty=certain, score=65.05, invariant=False).
- C02 top candidates: 65.05:Charlotte passes on LaMelo Ball for Patrick Williams, 53.41:Charlotte takes Patrick Williams over LaMelo Ball, 53.18:Chicago escapes the Patrick Williams extension, 42.68:Chicago has more mid-2020s financial flexibility without the Williams extension, 40.62:Chicago no longer gets Williams as its long, switchable wing stabilizer.
- Invariant semantics in this build: generic local runway/window copy is removed from contention only when a clearly stronger, well-supported alternative exists. League-wide/multi-team is NOT an automatic winner.
- Category multipliers are neutralized (all 1.0) for this calibration pass. Do not retune until human Gold/Good/Wrong labels are collected.

## Scenario dossier

n = 32 scenarios. Human-review columns are blank for labeling.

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
- **Lead score:** 83.84 (components: historical_divergence=10.00, causal_reach=8.60, fan_relevance=10.00, specificity=9.00, surprise=9.00, franchise_identity=8.50, confidence=10.00, novelty=9.00)
- **Bonuses:** named_certain_historical_event (5.0)
- **Penalties:** None (penalty)
- **Ranking invariant affected result:** no
- **Next four candidate stories:**
  1. **81.45** — Golden State drafts Tyrese Haliburton; the Haliburton-for-Sabonis trade disappears (`downstream_trade` / `certain` / `league`)
     components: historical_divergence=10.00, causal_reach=10.00, fan_relevance=10.00, specificity=9.00, surprise=8.50, franchise_identity=8.50, confidence=10.00, novelty=9.00; bonuses: cross_franchise_synthesis (1.5); penalties: None (penalty)
  2. **77.56** — Indiana no longer gets Haliburton as its franchise creation engine; Sacramento loses the asset that returned an All-Star big. (`downstream_trade` / `certain` / `league`)
     components: historical_divergence=10.00, causal_reach=9.70, fan_relevance=10.00, specificity=8.00, surprise=7.50, franchise_identity=8.50, confidence=10.00, novelty=9.00; bonuses: None (bonus); penalties: None (penalty)
  3. **64.00** — Golden State drafts Tyrese Haliburton instead of James Wiseman (`franchise_turning_point` / `certain` / `drafting_team`)
     components: historical_divergence=10.00, causal_reach=4.00, fan_relevance=10.00, specificity=4.00, surprise=7.50, franchise_identity=7.50, confidence=10.00, novelty=7.00; bonuses: None (bonus); penalties: None (penalty)
  4. **63.34** — Indiana's Haliburton-centered roster direction changes (`franchise_turning_point` / `strong_inference` / `league`)
     components: historical_divergence=10.00, causal_reach=3.30, fan_relevance=10.00, specificity=9.00, surprise=8.50, franchise_identity=7.50, confidence=8.00, novelty=9.00; bonuses: None (bonus); penalties: duplicate_cluster_rewrite (6.0)
- **Stories current data could not represent:**
  - `displaced_player_lands_elsewhere` (cannot_represent): Stay-with-drafter does not invent destinations outside picks 1–3 for real Top 3 players absent from the alternate Top 3 (james-wiseman). Moves that remain inside the explicit Top 3 are represented as board-assignment candidates.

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
- **Selected lead headline:** Charlotte passes on LaMelo Ball for Patrick Williams
- **Reader-facing explanation:** Charlotte never drafts LaMelo Ball, erasing the franchise path built around that selection, and takes Patrick Williams instead.
- **Consequence category:** `franchise_turning_point`
- **Candidate class:** `franchise_loses_drafted_star`
- **Certainty:** `certain`
- **Scope:** `drafting_team`
- **Full causal path:** Pick 3: Charlotte selects Patrick Williams instead of LaMelo Ball. LaMelo Ball never becomes that franchise's drafted centerpiece in this rewrite (explicit Top 3 assignment).
- **Lead score:** 65.05 (components: historical_divergence=10.00, causal_reach=4.00, fan_relevance=10.00, specificity=5.00, surprise=7.50, franchise_identity=7.50, confidence=10.00, novelty=7.00)
- **Bonuses:** None (bonus)
- **Penalties:** None (penalty)
- **Ranking invariant affected result:** no
- **Next four candidate stories:**
  1. **53.41** — Charlotte takes Patrick Williams over LaMelo Ball (`franchise_turning_point` / `strong_inference` / `drafting_team`)
     components: historical_divergence=9.00, causal_reach=4.00, fan_relevance=10.00, specificity=4.00, surprise=7.50, franchise_identity=7.50, confidence=6.40, novelty=7.00; bonuses: None (bonus); penalties: duplicate_cluster_rewrite (6.0)
  2. **53.18** — Chicago escapes the Patrick Williams extension (`avoided_contract` / `certain` / `league`)
     components: historical_divergence=8.25, causal_reach=3.30, fan_relevance=5.00, specificity=7.00, surprise=6.00, franchise_identity=2.50, confidence=10.00, novelty=9.00; bonuses: None (bonus); penalties: None (penalty)
  3. **42.68** — Chicago has more mid-2020s financial flexibility without the Williams extension (`cap_flexibility` / `strong_inference` / `league`)
     components: historical_divergence=6.25, causal_reach=3.30, fan_relevance=5.00, specificity=7.00, surprise=6.00, franchise_identity=2.50, confidence=8.00, novelty=9.00; bonuses: None (bonus); penalties: duplicate_cluster_rewrite (6.0)
  4. **40.62** — Chicago no longer gets Williams as its long, switchable wing stabilizer. (`avoided_contract` / `strong_inference` / `league`)
     components: historical_divergence=2.25, causal_reach=5.50, fan_relevance=2.00, specificity=8.00, surprise=4.50, franchise_identity=2.50, confidence=6.40, novelty=9.00; bonuses: None (bonus); penalties: None (penalty)
- **Stories current data could not represent:**
  - `displaced_player_lands_elsewhere` (cannot_represent): Stay-with-drafter does not invent destinations outside picks 1–3 for real Top 3 players absent from the alternate Top 3 (lamelo-ball). Moves that remain inside the explicit Top 3 are represented as board-assignment candidates.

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
- **Selected lead headline:** Anthony Edwards lands with Charlotte; Minnesota builds around LaMelo Ball
- **Reader-facing explanation:** The alternate Top 3 explicitly reassigns Anthony Edwards to Charlotte Hornets while Minnesota Timberwolves takes LaMelo Ball.
- **Consequence category:** `multi_team_ripple`
- **Candidate class:** `explicit_top3_reassignment`
- **Certainty:** `certain`
- **Scope:** `league`
- **Full causal path:** Charlotte Hornets drafts Anthony Edwards at pick 3. Minnesota Timberwolves simultaneously selects LaMelo Ball instead of Anthony Edwards. Both destinations are inside the user-specified Top 3.
- **Lead score:** 71.39 (components: historical_divergence=10.00, causal_reach=8.60, fan_relevance=10.00, specificity=4.00, surprise=8.50, franchise_identity=8.50, confidence=10.00, novelty=7.00)
- **Bonuses:** None (bonus)
- **Penalties:** None (penalty)
- **Ranking invariant affected result:** no
- **Next four candidate stories:**
  1. **71.39** — The new Top 3 erases both the Anthony Edwards and LaMelo Ball eras (`franchise_turning_point` / `certain` / `league`)
     components: historical_divergence=10.00, causal_reach=8.60, fan_relevance=10.00, specificity=4.00, surprise=8.50, franchise_identity=8.50, confidence=10.00, novelty=7.00; bonuses: None (bonus); penalties: None (penalty)
  2. **65.05** — Minnesota takes LaMelo Ball over Anthony Edwards (`franchise_turning_point` / `certain` / `drafting_team`)
     components: historical_divergence=10.00, causal_reach=4.00, fan_relevance=10.00, specificity=5.00, surprise=7.50, franchise_identity=7.50, confidence=10.00, novelty=7.00; bonuses: None (bonus); penalties: None (penalty)
  3. **65.05** — Charlotte takes Anthony Edwards over LaMelo Ball (`franchise_turning_point` / `certain` / `drafting_team`)
     components: historical_divergence=10.00, causal_reach=4.00, fan_relevance=10.00, specificity=5.00, surprise=7.50, franchise_identity=7.50, confidence=10.00, novelty=7.00; bonuses: None (bonus); penalties: None (penalty)
  4. **58.00** — LaMelo Ball lands with Minnesota (`franchise_turning_point` / `certain` / `drafting_team`)
     components: historical_divergence=10.00, causal_reach=4.00, fan_relevance=10.00, specificity=4.00, surprise=7.50, franchise_identity=7.50, confidence=10.00, novelty=7.00; bonuses: None (bonus); penalties: duplicate_cluster_rewrite (6.0)
- **Stories current data could not represent:** none flagged for this scenario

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
- **Selected lead headline:** Anthony Edwards lands with Charlotte; Minnesota builds around James Wiseman
- **Reader-facing explanation:** The alternate Top 3 explicitly reassigns Anthony Edwards to Charlotte Hornets while Minnesota Timberwolves takes James Wiseman.
- **Consequence category:** `multi_team_ripple`
- **Candidate class:** `explicit_top3_reassignment`
- **Certainty:** `certain`
- **Scope:** `league`
- **Full causal path:** Charlotte Hornets drafts Anthony Edwards at pick 3. Minnesota Timberwolves simultaneously selects James Wiseman instead of Anthony Edwards. Both destinations are inside the user-specified Top 3.
- **Lead score:** 71.39 (components: historical_divergence=10.00, causal_reach=8.60, fan_relevance=10.00, specificity=4.00, surprise=8.50, franchise_identity=8.50, confidence=10.00, novelty=7.00)
- **Bonuses:** None (bonus)
- **Penalties:** None (penalty)
- **Ranking invariant affected result:** no
- **Next four candidate stories:**
  1. **71.39** — LaMelo Ball lands with Golden State; Charlotte builds around Anthony Edwards (`multi_team_ripple` / `certain` / `league`)
     components: historical_divergence=10.00, causal_reach=8.60, fan_relevance=10.00, specificity=4.00, surprise=8.50, franchise_identity=8.50, confidence=10.00, novelty=7.00; bonuses: None (bonus); penalties: None (penalty)
  2. **71.39** — The new Top 3 erases both the Anthony Edwards and LaMelo Ball eras (`franchise_turning_point` / `certain` / `league`)
     components: historical_divergence=10.00, causal_reach=8.60, fan_relevance=10.00, specificity=4.00, surprise=8.50, franchise_identity=8.50, confidence=10.00, novelty=7.00; bonuses: None (bonus); penalties: None (penalty)
  3. **65.05** — Minnesota passes on Anthony Edwards for James Wiseman (`franchise_turning_point` / `certain` / `drafting_team`)
     components: historical_divergence=10.00, causal_reach=4.00, fan_relevance=10.00, specificity=5.00, surprise=7.50, franchise_identity=7.50, confidence=10.00, novelty=7.00; bonuses: None (bonus); penalties: None (penalty)
  4. **65.05** — Charlotte takes Anthony Edwards over LaMelo Ball (`franchise_turning_point` / `certain` / `drafting_team`)
     components: historical_divergence=10.00, causal_reach=4.00, fan_relevance=10.00, specificity=5.00, surprise=7.50, franchise_identity=7.50, confidence=10.00, novelty=7.00; bonuses: None (bonus); penalties: None (penalty)
- **Stories current data could not represent:** none flagged for this scenario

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
- **Selected lead headline:** Minnesota replaces Anthony Edwards with Tyrese Maxey — Philadelphia never develops Tyrese Maxey
- **Reader-facing explanation:** Minnesota loses Anthony Edwards while pulling Tyrese Maxey into the Top 3, which also means Philadelphia never develops Tyrese Maxey.
- **Consequence category:** `multi_team_ripple`
- **Candidate class:** `explicit_top3_reassignment`
- **Certainty:** `certain`
- **Scope:** `league`
- **Full causal path:** Pick 1: Minnesota selects Tyrese Maxey instead of Anthony Edwards. Anthony Edwards never becomes that franchise's drafted centerpiece in this rewrite (explicit Top 3 assignment). Simultaneously: Minnesota Timberwolves draft Tyrese Maxey at pick 1. Counterfactual drafting team selects Maxey → he never reaches Philadelphia at pick 21 → the Sixers' real second-side / eventual primary scoring bridge disappears from that franchise's horizon.
- **Lead score:** 81.24 (components: historical_divergence=10.00, causal_reach=8.60, fan_relevance=10.00, specificity=7.00, surprise=8.50, franchise_identity=8.50, confidence=10.00, novelty=9.00)
- **Bonuses:** cross_franchise_synthesis (5.0)
- **Penalties:** None (penalty)
- **Ranking invariant affected result:** no
- **Next four candidate stories:**
  1. **77.74** — Minnesota drafts Tyrese Maxey; Philadelphia never develops Tyrese Maxey (`player_career` / `certain` / `league`)
     components: historical_divergence=10.00, causal_reach=8.60, fan_relevance=10.00, specificity=7.00, surprise=8.50, franchise_identity=8.50, confidence=10.00, novelty=9.00; bonuses: cross_franchise_synthesis (1.5); penalties: None (penalty)
  2. **71.55** — Philadelphia never develops Tyrese Maxey (`player_career` / `certain` / `league`)
     components: historical_divergence=10.00, causal_reach=3.30, fan_relevance=10.00, specificity=7.00, surprise=8.50, franchise_identity=7.50, confidence=10.00, novelty=9.00; bonuses: named_certain_historical_event (2.5); penalties: None (penalty)
  3. **69.78** — Philadelphia loses Maxey's speed pressure and second-side scoring bridge. (`franchise_turning_point` / `strong_inference` / `league`)
     components: historical_divergence=10.00, causal_reach=5.50, fan_relevance=10.00, specificity=7.00, surprise=8.50, franchise_identity=7.50, confidence=8.00, novelty=9.00; bonuses: None (bonus); penalties: None (penalty)
  4. **65.05** — Minnesota takes Tyrese Maxey over Anthony Edwards (`franchise_turning_point` / `certain` / `drafting_team`)
     components: historical_divergence=10.00, causal_reach=4.00, fan_relevance=10.00, specificity=5.00, surprise=7.50, franchise_identity=7.50, confidence=10.00, novelty=7.00; bonuses: None (bonus); penalties: None (penalty)
- **Stories current data could not represent:**
  - `displaced_player_lands_elsewhere` (cannot_represent): Stay-with-drafter does not invent destinations outside picks 1–3 for real Top 3 players absent from the alternate Top 3 (anthony-edwards). Moves that remain inside the explicit Top 3 are represented as board-assignment candidates.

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
- **Selected lead headline:** Charlotte replaces LaMelo Ball with Desmond Bane — Memphis never gets Desmond Bane beside its young core
- **Reader-facing explanation:** Charlotte loses LaMelo Ball while pulling Desmond Bane into the Top 3, which also means Memphis never gets Desmond Bane beside its young core.
- **Consequence category:** `multi_team_ripple`
- **Candidate class:** `explicit_top3_reassignment`
- **Certainty:** `certain`
- **Scope:** `league`
- **Full causal path:** Pick 3: Charlotte selects Desmond Bane instead of LaMelo Ball. LaMelo Ball never becomes that franchise's drafted centerpiece in this rewrite (explicit Top 3 assignment). Simultaneously: Charlotte Hornets draft Desmond Bane at pick 3. Counterfactual Top 3 consumes Bane → he is unavailable at the real late-first slot → Memphis never receives that movement shooter via the historical draft-night path → Memphis spacing/secondary-creation construction changes.
- **Lead score:** 81.90 (components: historical_divergence=10.00, causal_reach=10.00, fan_relevance=10.00, specificity=8.00, surprise=8.50, franchise_identity=8.50, confidence=10.00, novelty=9.00)
- **Bonuses:** cross_franchise_synthesis (3.0)
- **Penalties:** None (penalty)
- **Ranking invariant affected result:** no
- **Next four candidate stories:**
  1. **79.30** — Charlotte drafts Desmond Bane; Memphis never gets Desmond Bane beside its young core (`traded_pick_cascade` / `certain` / `league`)
     components: historical_divergence=10.00, causal_reach=10.00, fan_relevance=9.00, specificity=8.00, surprise=8.50, franchise_identity=8.50, confidence=10.00, novelty=9.00; bonuses: cross_franchise_synthesis (1.5); penalties: None (penalty)
  2. **77.92** — Memphis never gets Desmond Bane beside its young core (`traded_pick_cascade` / `certain` / `league`)
     components: historical_divergence=10.00, causal_reach=7.50, fan_relevance=9.00, specificity=8.00, surprise=9.00, franchise_identity=8.50, confidence=10.00, novelty=9.00; bonuses: named_certain_historical_event (2.5); penalties: None (penalty)
  3. **77.56** — Memphis loses Bane's low-maintenance shooting and playoff-fit wing value. (`downstream_trade` / `certain` / `league`)
     components: historical_divergence=10.00, causal_reach=9.70, fan_relevance=10.00, specificity=8.00, surprise=7.50, franchise_identity=8.50, confidence=10.00, novelty=9.00; bonuses: None (bonus); penalties: None (penalty)
  4. **65.05** — Charlotte takes Desmond Bane over LaMelo Ball (`franchise_turning_point` / `certain` / `drafting_team`)
     components: historical_divergence=10.00, causal_reach=4.00, fan_relevance=10.00, specificity=5.00, surprise=7.50, franchise_identity=7.50, confidence=10.00, novelty=7.00; bonuses: None (bonus); penalties: None (penalty)
- **Stories current data could not represent:**
  - `displaced_player_lands_elsewhere` (cannot_represent): Stay-with-drafter does not invent destinations outside picks 1–3 for real Top 3 players absent from the alternate Top 3 (lamelo-ball). Moves that remain inside the explicit Top 3 are represented as board-assignment candidates.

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
- **Selected lead headline:** Golden State drafts Desmond Bane; Memphis never gets Desmond Bane beside its young core
- **Reader-facing explanation:** Golden State explicitly drafts Desmond Bane instead of James Wiseman, which also means Memphis never gets Desmond Bane beside its young core.
- **Consequence category:** `traded_pick_cascade`
- **Candidate class:** `explicit_top3_reassignment`
- **Certainty:** `certain`
- **Scope:** `league`
- **Full causal path:** Pick 2: Golden State takes Desmond Bane. Golden State Warriors draft Desmond Bane at pick 2. Counterfactual Top 3 consumes Bane → he is unavailable at the real late-first slot → Memphis never receives that movement shooter via the historical draft-night path → Memphis spacing/secondary-creation construction changes.
- **Lead score:** 80.40 (components: historical_divergence=10.00, causal_reach=10.00, fan_relevance=10.00, specificity=8.00, surprise=8.50, franchise_identity=8.50, confidence=10.00, novelty=9.00)
- **Bonuses:** cross_franchise_synthesis (1.5)
- **Penalties:** None (penalty)
- **Ranking invariant affected result:** no
- **Next four candidate stories:**
  1. **77.92** — Memphis never gets Desmond Bane beside its young core (`traded_pick_cascade` / `certain` / `league`)
     components: historical_divergence=10.00, causal_reach=7.50, fan_relevance=9.00, specificity=8.00, surprise=9.00, franchise_identity=8.50, confidence=10.00, novelty=9.00; bonuses: named_certain_historical_event (2.5); penalties: None (penalty)
  2. **77.56** — Memphis loses Bane's low-maintenance shooting and playoff-fit wing value. (`downstream_trade` / `certain` / `league`)
     components: historical_divergence=10.00, causal_reach=9.70, fan_relevance=10.00, specificity=8.00, surprise=7.50, franchise_identity=8.50, confidence=10.00, novelty=9.00; bonuses: None (bonus); penalties: None (penalty)
  3. **61.20** — Memphis's shooting-and-spacing core is built differently (`franchise_turning_point` / `strong_inference` / `league`)
     components: historical_divergence=10.00, causal_reach=3.30, fan_relevance=9.00, specificity=8.00, surprise=8.50, franchise_identity=7.50, confidence=8.00, novelty=9.00; bonuses: None (bonus); penalties: duplicate_cluster_rewrite (6.0)
  4. **60.45** — Golden State drafts Desmond Bane instead of James Wiseman (`franchise_turning_point` / `certain` / `drafting_team`)
     components: historical_divergence=9.00, causal_reach=4.00, fan_relevance=8.00, specificity=4.00, surprise=7.50, franchise_identity=7.50, confidence=10.00, novelty=7.00; bonuses: None (bonus); penalties: None (penalty)
- **Stories current data could not represent:**
  - `displaced_player_lands_elsewhere` (cannot_represent): Stay-with-drafter does not invent destinations outside picks 1–3 for real Top 3 players absent from the alternate Top 3 (james-wiseman). Moves that remain inside the explicit Top 3 are represented as board-assignment candidates.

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
- **Selected lead headline:** Golden State swaps one disappointing outcome for another
- **Reader-facing explanation:** Golden State replaces James Wiseman with Killian Hayes, but neither path is a major historical hinge in this model.
- **Consequence category:** `roster_construction`
- **Candidate class:** `no_meaningful_downstream_ripple`
- **Certainty:** `strong_inference`
- **Scope:** `drafting_team`
- **Full causal path:** Pick 2: Killian Hayes instead of James Wiseman on Golden State. Impact tiers D→D with low peak-win values — roles change more than league history.
- **Lead score:** 49.46 (components: historical_divergence=5.00, causal_reach=4.00, fan_relevance=4.00, specificity=5.00, surprise=4.00, franchise_identity=2.50, confidence=6.40, novelty=7.00)
- **Bonuses:** honest_low_impact_framing (10.0)
- **Penalties:** None (penalty)
- **Ranking invariant affected result:** no
- **Next four candidate stories:**
  1. **31.98** — Detroit avoids the Hayes developmental dead end (`negative_outcome_avoided` / `certain` / `league`)
     components: historical_divergence=5.25, causal_reach=3.30, fan_relevance=3.00, specificity=8.00, surprise=4.00, franchise_identity=2.50, confidence=10.00, novelty=9.00; bonuses: None (bonus); penalties: minor_negative_outcome (14.0)
  2. **28.06** — Detroit loses almost nothing durable when Hayes never arrives. (`negative_outcome_avoided` / `strong_inference` / `league`)
     components: historical_divergence=2.25, causal_reach=5.50, fan_relevance=2.00, specificity=8.00, surprise=4.50, franchise_identity=2.50, confidence=8.00, novelty=9.00; bonuses: None (bonus); penalties: minor_negative_outcome (14.0)
  3. **12.06** — Golden State swaps James Wiseman for Killian Hayes (`contender_window` / `strong_inference` / `drafting_team`)
     components: historical_divergence=0.00, causal_reach=4.00, fan_relevance=1.00, specificity=4.00, surprise=4.00, franchise_identity=3.50, confidence=6.40, novelty=3.00; bonuses: None (bonus); penalties: repeated_dynasty_window_framing (8.0); duplicate_cluster_rewrite (6.0)
- **Stories current data could not represent:**
  - `displaced_player_lands_elsewhere` (cannot_represent): Stay-with-drafter does not invent destinations outside picks 1–3 for real Top 3 players absent from the alternate Top 3 (james-wiseman). Moves that remain inside the explicit Top 3 are represented as board-assignment candidates.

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
- **Selected lead headline:** Anthony Edwards lands with Golden State; Minnesota builds around LaMelo Ball
- **Reader-facing explanation:** The alternate Top 3 explicitly reassigns Anthony Edwards to Golden State Warriors while Minnesota Timberwolves takes LaMelo Ball.
- **Consequence category:** `multi_team_ripple`
- **Candidate class:** `explicit_top3_reassignment`
- **Certainty:** `certain`
- **Scope:** `league`
- **Full causal path:** Golden State Warriors drafts Anthony Edwards at pick 2. Minnesota Timberwolves simultaneously selects LaMelo Ball instead of Anthony Edwards. Both destinations are inside the user-specified Top 3.
- **Lead score:** 71.39 (components: historical_divergence=10.00, causal_reach=8.60, fan_relevance=10.00, specificity=4.00, surprise=8.50, franchise_identity=8.50, confidence=10.00, novelty=7.00)
- **Bonuses:** None (bonus)
- **Penalties:** None (penalty)
- **Ranking invariant affected result:** no
- **Next four candidate stories:**
  1. **71.39** — LaMelo Ball lands with Minnesota; Charlotte builds around James Wiseman (`multi_team_ripple` / `certain` / `league`)
     components: historical_divergence=10.00, causal_reach=8.60, fan_relevance=10.00, specificity=4.00, surprise=8.50, franchise_identity=8.50, confidence=10.00, novelty=7.00; bonuses: None (bonus); penalties: None (penalty)
  2. **71.39** — The new Top 3 erases both the Anthony Edwards and LaMelo Ball eras (`franchise_turning_point` / `certain` / `league`)
     components: historical_divergence=10.00, causal_reach=8.60, fan_relevance=10.00, specificity=4.00, surprise=8.50, franchise_identity=8.50, confidence=10.00, novelty=7.00; bonuses: None (bonus); penalties: None (penalty)
  3. **65.05** — Minnesota takes LaMelo Ball over Anthony Edwards (`franchise_turning_point` / `certain` / `drafting_team`)
     components: historical_divergence=10.00, causal_reach=4.00, fan_relevance=10.00, specificity=5.00, surprise=7.50, franchise_identity=7.50, confidence=10.00, novelty=7.00; bonuses: None (bonus); penalties: None (penalty)
  4. **65.05** — Charlotte passes on LaMelo Ball for James Wiseman (`franchise_turning_point` / `certain` / `drafting_team`)
     components: historical_divergence=10.00, causal_reach=4.00, fan_relevance=10.00, specificity=5.00, surprise=7.50, franchise_identity=7.50, confidence=10.00, novelty=7.00; bonuses: None (bonus); penalties: None (penalty)
- **Stories current data could not represent:** none flagged for this scenario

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
- **Selected lead headline:** Minnesota passes on Anthony Edwards for Aaron Nesmith
- **Reader-facing explanation:** Minnesota never drafts Anthony Edwards, erasing the franchise path built around that selection, and takes Aaron Nesmith instead.
- **Consequence category:** `franchise_turning_point`
- **Candidate class:** `franchise_loses_drafted_star`
- **Certainty:** `certain`
- **Scope:** `drafting_team`
- **Full causal path:** Pick 1: Minnesota selects Aaron Nesmith instead of Anthony Edwards. Anthony Edwards never becomes that franchise's drafted centerpiece in this rewrite (explicit Top 3 assignment).
- **Lead score:** 65.05 (components: historical_divergence=10.00, causal_reach=4.00, fan_relevance=10.00, specificity=5.00, surprise=7.50, franchise_identity=7.50, confidence=10.00, novelty=7.00)
- **Bonuses:** None (bonus)
- **Penalties:** None (penalty)
- **Ranking invariant affected result:** no
- **Next four candidate stories:**
  1. **62.79** — Indiana loses Nesmith's starting playoff-wing path; Boston loses a small piece of a larger trade. (`downstream_trade` / `certain` / `league`)
     components: historical_divergence=6.25, causal_reach=9.70, fan_relevance=5.00, specificity=8.00, surprise=5.50, franchise_identity=6.50, confidence=10.00, novelty=9.00; bonuses: None (bonus); penalties: None (penalty)
  2. **62.11** — Indiana loses Nesmith's traded playoff-wing path (`downstream_trade` / `certain` / `league`)
     components: historical_divergence=7.25, causal_reach=7.50, fan_relevance=5.00, specificity=8.00, surprise=6.00, franchise_identity=6.50, confidence=10.00, novelty=9.00; bonuses: None (bonus); penalties: None (penalty)
  3. **54.76** — Minnesota takes Aaron Nesmith over Anthony Edwards (`franchise_turning_point` / `strong_inference` / `drafting_team`)
     components: historical_divergence=10.00, causal_reach=4.00, fan_relevance=10.00, specificity=4.00, surprise=7.50, franchise_identity=7.50, confidence=6.40, novelty=7.00; bonuses: None (bonus); penalties: duplicate_cluster_rewrite (6.0)
  4. **42.29** — Indiana's wing rotation is built without that Nesmith path (`roster_construction` / `strong_inference` / `league`)
     components: historical_divergence=6.25, causal_reach=3.30, fan_relevance=5.00, specificity=8.00, surprise=6.00, franchise_identity=2.50, confidence=6.40, novelty=9.00; bonuses: None (bonus); penalties: duplicate_cluster_rewrite (6.0)
- **Stories current data could not represent:**
  - `displaced_player_lands_elsewhere` (cannot_represent): Stay-with-drafter does not invent destinations outside picks 1–3 for real Top 3 players absent from the alternate Top 3 (anthony-edwards). Moves that remain inside the explicit Top 3 are represented as board-assignment candidates.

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
- **Selected lead headline:** Portland loses Avdija's breakout starting-forward runway; Washington loses the asset that returned him.
- **Reader-facing explanation:** Portland loses a breakout starting forward on a favorable contract; Washington loses the asset that returned him.
- **Consequence category:** `downstream_trade`
- **Candidate class:** `downstream_trade_erased`
- **Certainty:** `certain`
- **Scope:** `league`
- **Full causal path:** Deni Avdija is drafted by Golden State Warriors at pick 2 → never reaches Washington Wizards → the later path to Portland Trail Blazers cannot occur in its real form. Real value disappears from Portland's young core construction, even if neither team sat in the thick of the West race in this horizon.
- **Lead score:** 62.79 (components: historical_divergence=6.25, causal_reach=9.70, fan_relevance=5.00, specificity=8.00, surprise=5.50, franchise_identity=6.50, confidence=10.00, novelty=9.00)
- **Bonuses:** None (bonus)
- **Penalties:** None (penalty)
- **Ranking invariant affected result:** no
- **Next four candidate stories:**
  1. **53.16** — The Avdija trade path to Portland disappears (`downstream_trade` / `certain` / `league`)
     components: historical_divergence=8.25, causal_reach=7.50, fan_relevance=6.00, specificity=8.00, surprise=6.00, franchise_identity=6.50, confidence=10.00, novelty=5.00; bonuses: None (bonus); penalties: repeated_dynasty_window_framing (8.0)
  2. **46.18** — Portland's young-core forward construction changes (`roster_construction` / `strong_inference` / `league`)
     components: historical_divergence=7.25, causal_reach=3.30, fan_relevance=6.00, specificity=8.00, surprise=6.00, franchise_identity=2.50, confidence=8.00, novelty=9.00; bonuses: None (bonus); penalties: duplicate_cluster_rewrite (6.0)
  3. **37.81** — Golden State drafts Deni Avdija instead of James Wiseman (`contender_window` / `strong_inference` / `drafting_team`)
     components: historical_divergence=7.00, causal_reach=4.00, fan_relevance=7.00, specificity=4.00, surprise=3.30, franchise_identity=7.50, confidence=6.40, novelty=3.00; bonuses: None (bonus); penalties: repeated_dynasty_window_framing (8.0)
- **Stories current data could not represent:**
  - `displaced_player_lands_elsewhere` (cannot_represent): Stay-with-drafter does not invent destinations outside picks 1–3 for real Top 3 players absent from the alternate Top 3 (james-wiseman). Moves that remain inside the explicit Top 3 are represented as board-assignment candidates.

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
- **Selected lead headline:** Charlotte passes on LaMelo Ball for Devin Vassell
- **Reader-facing explanation:** Charlotte never drafts LaMelo Ball, erasing the franchise path built around that selection, and takes Devin Vassell instead.
- **Consequence category:** `franchise_turning_point`
- **Candidate class:** `franchise_loses_drafted_star`
- **Certainty:** `certain`
- **Scope:** `drafting_team`
- **Full causal path:** Pick 3: Charlotte selects Devin Vassell instead of LaMelo Ball. LaMelo Ball never becomes that franchise's drafted centerpiece in this rewrite (explicit Top 3 assignment).
- **Lead score:** 65.05 (components: historical_divergence=10.00, causal_reach=4.00, fan_relevance=10.00, specificity=5.00, surprise=7.50, franchise_identity=7.50, confidence=10.00, novelty=7.00)
- **Bonuses:** None (bonus)
- **Penalties:** None (penalty)
- **Ranking invariant affected result:** no
- **Next four candidate stories:**
  1. **53.41** — Charlotte takes Devin Vassell over LaMelo Ball (`franchise_turning_point` / `strong_inference` / `drafting_team`)
     components: historical_divergence=9.00, causal_reach=4.00, fan_relevance=10.00, specificity=4.00, surprise=7.50, franchise_identity=7.50, confidence=6.40, novelty=7.00; bonuses: None (bonus); penalties: duplicate_cluster_rewrite (6.0)
  2. **49.41** — San Antonio no longer gets Vassell as the wing built next to its young centerpiece. (`roster_construction` / `strong_inference` / `league`)
     components: historical_divergence=5.25, causal_reach=5.50, fan_relevance=5.00, specificity=8.00, surprise=4.50, franchise_identity=2.50, confidence=8.00, novelty=9.00; bonuses: None (bonus); penalties: None (penalty)
- **Stories current data could not represent:**
  - `displaced_player_lands_elsewhere` (cannot_represent): Stay-with-drafter does not invent destinations outside picks 1–3 for real Top 3 players absent from the alternate Top 3 (lamelo-ball). Moves that remain inside the explicit Top 3 are represented as board-assignment candidates.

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
- **Selected lead headline:** Golden State drafts Tyrese Maxey; Philadelphia never develops Tyrese Maxey
- **Reader-facing explanation:** Golden State explicitly drafts Tyrese Maxey instead of James Wiseman, which also means Philadelphia never develops Tyrese Maxey.
- **Consequence category:** `player_career`
- **Candidate class:** `explicit_top3_reassignment`
- **Certainty:** `certain`
- **Scope:** `league`
- **Full causal path:** Pick 2: Golden State takes Tyrese Maxey. Golden State Warriors draft Tyrese Maxey at pick 2. Counterfactual drafting team selects Maxey → he never reaches Philadelphia at pick 21 → the Sixers' real second-side / eventual primary scoring bridge disappears from that franchise's horizon.
- **Lead score:** 77.74 (components: historical_divergence=10.00, causal_reach=8.60, fan_relevance=10.00, specificity=7.00, surprise=8.50, franchise_identity=8.50, confidence=10.00, novelty=9.00)
- **Bonuses:** cross_franchise_synthesis (1.5)
- **Penalties:** None (penalty)
- **Ranking invariant affected result:** no
- **Next four candidate stories:**
  1. **71.55** — Philadelphia never develops Tyrese Maxey (`player_career` / `certain` / `league`)
     components: historical_divergence=10.00, causal_reach=3.30, fan_relevance=10.00, specificity=7.00, surprise=8.50, franchise_identity=7.50, confidence=10.00, novelty=9.00; bonuses: named_certain_historical_event (2.5); penalties: None (penalty)
  2. **69.78** — Philadelphia loses Maxey's speed pressure and second-side scoring bridge. (`franchise_turning_point` / `strong_inference` / `league`)
     components: historical_divergence=10.00, causal_reach=5.50, fan_relevance=10.00, specificity=7.00, surprise=8.50, franchise_identity=7.50, confidence=8.00, novelty=9.00; bonuses: None (bonus); penalties: None (penalty)
  3. **62.90** — Golden State drafts Tyrese Maxey instead of James Wiseman (`franchise_turning_point` / `certain` / `drafting_team`)
     components: historical_divergence=10.00, causal_reach=4.00, fan_relevance=9.00, specificity=4.00, surprise=7.50, franchise_identity=7.50, confidence=10.00, novelty=7.00; bonuses: None (bonus); penalties: None (penalty)
  4. **61.62** — Philadelphia's offense has a softer floor without that homegrown creation (`franchise_turning_point` / `strong_inference` / `league`)
     components: historical_divergence=9.50, causal_reach=3.30, fan_relevance=10.00, specificity=8.00, surprise=8.50, franchise_identity=7.50, confidence=8.00, novelty=9.00; bonuses: None (bonus); penalties: duplicate_cluster_rewrite (6.0)
- **Stories current data could not represent:**
  - `displaced_player_lands_elsewhere` (cannot_represent): Stay-with-drafter does not invent destinations outside picks 1–3 for real Top 3 players absent from the alternate Top 3 (james-wiseman). Moves that remain inside the explicit Top 3 are represented as board-assignment candidates.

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
- **Lead score:** 83.84 (components: historical_divergence=10.00, causal_reach=8.60, fan_relevance=10.00, specificity=9.00, surprise=9.00, franchise_identity=8.50, confidence=10.00, novelty=9.00)
- **Bonuses:** named_certain_historical_event (5.0)
- **Penalties:** None (penalty)
- **Ranking invariant affected result:** no
- **Next four candidate stories:**
  1. **81.45** — Golden State drafts Tyrese Haliburton; the Haliburton-for-Sabonis trade disappears (`downstream_trade` / `certain` / `league`)
     components: historical_divergence=10.00, causal_reach=10.00, fan_relevance=10.00, specificity=9.00, surprise=8.50, franchise_identity=8.50, confidence=10.00, novelty=9.00; bonuses: cross_franchise_synthesis (1.5); penalties: None (penalty)
  2. **77.56** — Indiana no longer gets Haliburton as its franchise creation engine; Sacramento loses the asset that returned an All-Star big. (`downstream_trade` / `certain` / `league`)
     components: historical_divergence=10.00, causal_reach=9.70, fan_relevance=10.00, specificity=8.00, surprise=7.50, franchise_identity=8.50, confidence=10.00, novelty=9.00; bonuses: None (bonus); penalties: None (penalty)
  3. **65.05** — Charlotte passes on LaMelo Ball for Patrick Williams (`franchise_turning_point` / `certain` / `drafting_team`)
     components: historical_divergence=10.00, causal_reach=4.00, fan_relevance=10.00, specificity=5.00, surprise=7.50, franchise_identity=7.50, confidence=10.00, novelty=7.00; bonuses: None (bonus); penalties: None (penalty)
  4. **64.00** — Golden State drafts Tyrese Haliburton instead of James Wiseman (`franchise_turning_point` / `certain` / `drafting_team`)
     components: historical_divergence=10.00, causal_reach=4.00, fan_relevance=10.00, specificity=4.00, surprise=7.50, franchise_identity=7.50, confidence=10.00, novelty=7.00; bonuses: None (bonus); penalties: None (penalty)
- **Stories current data could not represent:**
  - `displaced_player_lands_elsewhere` (cannot_represent): Stay-with-drafter does not invent destinations outside picks 1–3 for real Top 3 players absent from the alternate Top 3 (james-wiseman, lamelo-ball). Moves that remain inside the explicit Top 3 are represented as board-assignment candidates.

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
- **Selected lead headline:** Three picks erase Edwards in Minnesota, the Haliburton-for-Sabonis trade, and Maxey in Philadelphia
- **Reader-facing explanation:** Maxey goes first, Haliburton second, and Bane third—removing franchise paths Sacramento, Indiana, Memphis, Philadelphia, Minnesota, and Charlotte actually built.
- **Consequence category:** `multi_team_ripple`
- **Candidate class:** `whole_board_cascade`
- **Certainty:** `certain`
- **Scope:** `league`
- **Full causal path:** Golden State Warriors draft Tyrese Haliburton at pick 2. Counterfactual drafting team selects Haliburton → he never becomes Sacramento's draft asset → the February 2022 Haliburton-for-Sabonis package cannot be assembled → Indiana never receives that creation engine via that trade and Sacramento never receives Sabonis via that return. Minnesota Timberwolves draft Tyrese Maxey at pick 1. Counterfactual drafting team selects Maxey → he never reaches Philadelphia at pick 21 → the Sixers' real second-side / eventual primary scoring bridge disappears from that franchise's horizon. Charlotte Hornets draft Desmond Bane at pick 3. Counterfactual Top 3 consumes Bane → he is unavailable at the real late-first slot → Memphis never receives that movement shooter via the historical draft-night path → Memphis spacing/secondary-creation construction changes. Pick 1: Minnesota selects Tyrese Maxey instead of Anthony Edwards. Anthony Edwards never becomes that franchise's drafted centerpiece in this rewrite (explicit Top 3 assignment). Pick 3: Charlotte selects Desmond Bane instead of LaMelo Ball. LaMelo Ball never becomes that franchise's drafted centerpiece in this rewrite (explicit Top 3 assignment).
- **Lead score:** 86.95 (components: historical_divergence=10.00, causal_reach=10.00, fan_relevance=10.00, specificity=9.00, surprise=7.50, franchise_identity=8.50, confidence=10.00, novelty=9.00)
- **Bonuses:** whole_board_cascade (8.0)
- **Penalties:** None (penalty)
- **Ranking invariant affected result:** no
- **Next four candidate stories:**
  1. **83.84** — The Haliburton-for-Sabonis trade disappears (`downstream_trade` / `certain` / `league`)
     components: historical_divergence=10.00, causal_reach=8.60, fan_relevance=10.00, specificity=9.00, surprise=9.00, franchise_identity=8.50, confidence=10.00, novelty=9.00; bonuses: named_certain_historical_event (5.0); penalties: None (penalty)
  2. **81.90** — Charlotte replaces LaMelo Ball with Desmond Bane — Memphis never gets Desmond Bane beside its young core (`multi_team_ripple` / `certain` / `league`)
     components: historical_divergence=10.00, causal_reach=10.00, fan_relevance=10.00, specificity=8.00, surprise=8.50, franchise_identity=8.50, confidence=10.00, novelty=9.00; bonuses: cross_franchise_synthesis (3.0); penalties: None (penalty)
  3. **81.45** — Golden State drafts Tyrese Haliburton; the Haliburton-for-Sabonis trade disappears (`downstream_trade` / `certain` / `league`)
     components: historical_divergence=10.00, causal_reach=10.00, fan_relevance=10.00, specificity=9.00, surprise=8.50, franchise_identity=8.50, confidence=10.00, novelty=9.00; bonuses: cross_franchise_synthesis (1.5); penalties: None (penalty)
  4. **81.24** — Minnesota replaces Anthony Edwards with Tyrese Maxey — Philadelphia never develops Tyrese Maxey (`multi_team_ripple` / `certain` / `league`)
     components: historical_divergence=10.00, causal_reach=8.60, fan_relevance=10.00, specificity=7.00, surprise=8.50, franchise_identity=8.50, confidence=10.00, novelty=9.00; bonuses: cross_franchise_synthesis (5.0); penalties: None (penalty)
- **Stories current data could not represent:**
  - `displaced_player_lands_elsewhere` (cannot_represent): Stay-with-drafter does not invent destinations outside picks 1–3 for real Top 3 players absent from the alternate Top 3 (anthony-edwards, james-wiseman, lamelo-ball). Moves that remain inside the explicit Top 3 are represented as board-assignment candidates.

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
- **Selected lead headline:** Minnesota passes on Anthony Edwards for Killian Hayes
- **Reader-facing explanation:** Minnesota never drafts Anthony Edwards, erasing the franchise path built around that selection, and takes Killian Hayes instead.
- **Consequence category:** `franchise_turning_point`
- **Candidate class:** `franchise_loses_drafted_star`
- **Certainty:** `certain`
- **Scope:** `drafting_team`
- **Full causal path:** Pick 1: Minnesota selects Killian Hayes instead of Anthony Edwards. Anthony Edwards never becomes that franchise's drafted centerpiece in this rewrite (explicit Top 3 assignment).
- **Lead score:** 65.05 (components: historical_divergence=10.00, causal_reach=4.00, fan_relevance=10.00, specificity=5.00, surprise=7.50, franchise_identity=7.50, confidence=10.00, novelty=7.00)
- **Bonuses:** None (bonus)
- **Penalties:** None (penalty)
- **Ranking invariant affected result:** no
- **Next four candidate stories:**
  1. **54.76** — Minnesota takes Killian Hayes over Anthony Edwards (`franchise_turning_point` / `strong_inference` / `drafting_team`)
     components: historical_divergence=10.00, causal_reach=4.00, fan_relevance=10.00, specificity=4.00, surprise=7.50, franchise_identity=7.50, confidence=6.40, novelty=7.00; bonuses: None (bonus); penalties: duplicate_cluster_rewrite (6.0)
  2. **31.98** — Detroit avoids the Hayes developmental dead end (`negative_outcome_avoided` / `certain` / `league`)
     components: historical_divergence=5.25, causal_reach=3.30, fan_relevance=3.00, specificity=8.00, surprise=4.00, franchise_identity=2.50, confidence=10.00, novelty=9.00; bonuses: None (bonus); penalties: minor_negative_outcome (14.0)
  3. **28.06** — Detroit loses almost nothing durable when Hayes never arrives. (`negative_outcome_avoided` / `strong_inference` / `league`)
     components: historical_divergence=2.25, causal_reach=5.50, fan_relevance=2.00, specificity=8.00, surprise=4.50, franchise_identity=2.50, confidence=8.00, novelty=9.00; bonuses: None (bonus); penalties: minor_negative_outcome (14.0)
- **Stories current data could not represent:**
  - `displaced_player_lands_elsewhere` (cannot_represent): Stay-with-drafter does not invent destinations outside picks 1–3 for real Top 3 players absent from the alternate Top 3 (anthony-edwards). Moves that remain inside the explicit Top 3 are represented as board-assignment candidates.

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
- **Selected lead headline:** Golden State swaps one disappointing outcome for another
- **Reader-facing explanation:** Golden State replaces James Wiseman with Isaac Okoro, but neither path is a major historical hinge in this model.
- **Consequence category:** `roster_construction`
- **Candidate class:** `no_meaningful_downstream_ripple`
- **Certainty:** `strong_inference`
- **Scope:** `drafting_team`
- **Full causal path:** Pick 2: Isaac Okoro instead of James Wiseman on Golden State. Impact tiers D→C with low peak-win values — roles change more than league history.
- **Lead score:** 49.46 (components: historical_divergence=5.00, causal_reach=4.00, fan_relevance=4.00, specificity=5.00, surprise=4.00, franchise_identity=2.50, confidence=6.40, novelty=7.00)
- **Bonuses:** honest_low_impact_framing (10.0)
- **Penalties:** None (penalty)
- **Ranking invariant affected result:** no
- **Next four candidate stories:**
  1. **40.62** — Cleveland no longer gets Okoro as its early point-of-attack wing stopper. (`roster_construction` / `strong_inference` / `league`)
     components: historical_divergence=2.25, causal_reach=5.50, fan_relevance=2.00, specificity=8.00, surprise=4.50, franchise_identity=2.50, confidence=6.40, novelty=9.00; bonuses: None (bonus); penalties: None (penalty)
  2. **26.46** — Golden State swaps James Wiseman for Isaac Okoro (`roster_construction` / `strong_inference` / `drafting_team`)
     components: historical_divergence=1.00, causal_reach=4.00, fan_relevance=2.00, specificity=4.00, surprise=4.00, franchise_identity=4.00, confidence=6.40, novelty=7.00; bonuses: None (bonus); penalties: duplicate_cluster_rewrite (6.0)
- **Stories current data could not represent:**
  - `displaced_player_lands_elsewhere` (cannot_represent): Stay-with-drafter does not invent destinations outside picks 1–3 for real Top 3 players absent from the alternate Top 3 (james-wiseman). Moves that remain inside the explicit Top 3 are represented as board-assignment candidates.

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
- **Selected lead headline:** Charlotte passes on LaMelo Ball for Onyeka Okongwu
- **Reader-facing explanation:** Charlotte never drafts LaMelo Ball, erasing the franchise path built around that selection, and takes Onyeka Okongwu instead.
- **Consequence category:** `franchise_turning_point`
- **Candidate class:** `franchise_loses_drafted_star`
- **Certainty:** `certain`
- **Scope:** `drafting_team`
- **Full causal path:** Pick 3: Charlotte selects Onyeka Okongwu instead of LaMelo Ball. LaMelo Ball never becomes that franchise's drafted centerpiece in this rewrite (explicit Top 3 assignment).
- **Lead score:** 65.05 (components: historical_divergence=10.00, causal_reach=4.00, fan_relevance=10.00, specificity=5.00, surprise=7.50, franchise_identity=7.50, confidence=10.00, novelty=7.00)
- **Bonuses:** None (bonus)
- **Penalties:** None (penalty)
- **Ranking invariant affected result:** no
- **Next four candidate stories:**
  1. **53.41** — Charlotte takes Onyeka Okongwu over LaMelo Ball (`franchise_turning_point` / `strong_inference` / `drafting_team`)
     components: historical_divergence=9.00, causal_reach=4.00, fan_relevance=10.00, specificity=4.00, surprise=7.50, franchise_identity=7.50, confidence=6.40, novelty=7.00; bonuses: None (bonus); penalties: duplicate_cluster_rewrite (6.0)
  2. **39.57** — Atlanta no longer gets Okongwu as its young frontcourt succession plan. (`roster_construction` / `strong_inference` / `league`)
     components: historical_divergence=2.25, causal_reach=5.50, fan_relevance=2.00, specificity=7.00, surprise=4.50, franchise_identity=2.50, confidence=6.40, novelty=9.00; bonuses: None (bonus); penalties: None (penalty)
- **Stories current data could not represent:**
  - `displaced_player_lands_elsewhere` (cannot_represent): Stay-with-drafter does not invent destinations outside picks 1–3 for real Top 3 players absent from the alternate Top 3 (lamelo-ball). Moves that remain inside the explicit Top 3 are represented as board-assignment candidates.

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
- **Lead score:** 0.00 (components: (none))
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
- **Lead score:** 83.84 (components: historical_divergence=10.00, causal_reach=8.60, fan_relevance=10.00, specificity=9.00, surprise=9.00, franchise_identity=8.50, confidence=10.00, novelty=9.00)
- **Bonuses:** named_certain_historical_event (5.0)
- **Penalties:** None (penalty)
- **Ranking invariant affected result:** no
- **Next four candidate stories:**
  1. **82.95** — The Haliburton-for-Sabonis trade disappears — and Charlotte chooses Tyrese Haliburton over LaMelo Ball (`multi_team_ripple` / `certain` / `league`)
     components: historical_divergence=10.00, causal_reach=10.00, fan_relevance=10.00, specificity=9.00, surprise=8.50, franchise_identity=8.50, confidence=10.00, novelty=9.00; bonuses: cross_franchise_synthesis (3.0); penalties: None (penalty)
  2. **81.45** — Charlotte drafts Tyrese Haliburton; the Haliburton-for-Sabonis trade disappears (`downstream_trade` / `certain` / `league`)
     components: historical_divergence=10.00, causal_reach=10.00, fan_relevance=10.00, specificity=9.00, surprise=8.50, franchise_identity=8.50, confidence=10.00, novelty=9.00; bonuses: cross_franchise_synthesis (1.5); penalties: None (penalty)
  3. **77.56** — Indiana no longer gets Haliburton as its franchise creation engine; Sacramento loses the asset that returned an All-Star big. (`downstream_trade` / `certain` / `league`)
     components: historical_divergence=10.00, causal_reach=9.70, fan_relevance=10.00, specificity=8.00, surprise=7.50, franchise_identity=8.50, confidence=10.00, novelty=9.00; bonuses: None (bonus); penalties: None (penalty)
  4. **65.05** — Charlotte takes Tyrese Haliburton over LaMelo Ball (`franchise_turning_point` / `certain` / `drafting_team`)
     components: historical_divergence=10.00, causal_reach=4.00, fan_relevance=10.00, specificity=5.00, surprise=7.50, franchise_identity=7.50, confidence=10.00, novelty=7.00; bonuses: None (bonus); penalties: None (penalty)
- **Stories current data could not represent:**
  - `displaced_player_lands_elsewhere` (cannot_represent): Stay-with-drafter does not invent destinations outside picks 1–3 for real Top 3 players absent from the alternate Top 3 (lamelo-ball). Moves that remain inside the explicit Top 3 are represented as board-assignment candidates.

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
- **Selected lead headline:** Minnesota replaces Anthony Edwards with Tyrese Haliburton — The Haliburton-for-Sabonis trade disappears
- **Reader-facing explanation:** Minnesota loses Anthony Edwards while pulling Tyrese Haliburton into the Top 3, which also means the Haliburton-for-Sabonis trade disappears.
- **Consequence category:** `multi_team_ripple`
- **Candidate class:** `explicit_top3_reassignment`
- **Certainty:** `certain`
- **Scope:** `league`
- **Full causal path:** Pick 1: Minnesota selects Tyrese Haliburton instead of Anthony Edwards. Anthony Edwards never becomes that franchise's drafted centerpiece in this rewrite (explicit Top 3 assignment). Simultaneously: Minnesota Timberwolves draft Tyrese Haliburton at pick 1. Counterfactual drafting team selects Haliburton → he never becomes Sacramento's draft asset → the February 2022 Haliburton-for-Sabonis package cannot be assembled → Indiana never receives that creation engine via that trade and Sacramento never receives Sabonis via that return.
- **Lead score:** 84.95 (components: historical_divergence=10.00, causal_reach=10.00, fan_relevance=10.00, specificity=9.00, surprise=8.50, franchise_identity=8.50, confidence=10.00, novelty=9.00)
- **Bonuses:** cross_franchise_synthesis (5.0)
- **Penalties:** None (penalty)
- **Ranking invariant affected result:** no
- **Next four candidate stories:**
  1. **83.84** — The Haliburton-for-Sabonis trade disappears (`downstream_trade` / `certain` / `league`)
     components: historical_divergence=10.00, causal_reach=8.60, fan_relevance=10.00, specificity=9.00, surprise=9.00, franchise_identity=8.50, confidence=10.00, novelty=9.00; bonuses: named_certain_historical_event (5.0); penalties: None (penalty)
  2. **81.45** — Minnesota drafts Tyrese Haliburton; the Haliburton-for-Sabonis trade disappears (`downstream_trade` / `certain` / `league`)
     components: historical_divergence=10.00, causal_reach=10.00, fan_relevance=10.00, specificity=9.00, surprise=8.50, franchise_identity=8.50, confidence=10.00, novelty=9.00; bonuses: cross_franchise_synthesis (1.5); penalties: None (penalty)
  3. **77.56** — Indiana no longer gets Haliburton as its franchise creation engine; Sacramento loses the asset that returned an All-Star big. (`downstream_trade` / `certain` / `league`)
     components: historical_divergence=10.00, causal_reach=9.70, fan_relevance=10.00, specificity=8.00, surprise=7.50, franchise_identity=8.50, confidence=10.00, novelty=9.00; bonuses: None (bonus); penalties: None (penalty)
  4. **65.05** — Minnesota takes Tyrese Haliburton over Anthony Edwards (`franchise_turning_point` / `certain` / `drafting_team`)
     components: historical_divergence=10.00, causal_reach=4.00, fan_relevance=10.00, specificity=5.00, surprise=7.50, franchise_identity=7.50, confidence=10.00, novelty=7.00; bonuses: None (bonus); penalties: None (penalty)
- **Stories current data could not represent:**
  - `displaced_player_lands_elsewhere` (cannot_represent): Stay-with-drafter does not invent destinations outside picks 1–3 for real Top 3 players absent from the alternate Top 3 (anthony-edwards). Moves that remain inside the explicit Top 3 are represented as board-assignment candidates.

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
- **Selected lead headline:** LaMelo Ball lands with Golden State; Charlotte builds around James Wiseman
- **Reader-facing explanation:** The alternate Top 3 explicitly reassigns LaMelo Ball to Golden State Warriors while Charlotte Hornets takes James Wiseman.
- **Consequence category:** `multi_team_ripple`
- **Candidate class:** `explicit_top3_reassignment`
- **Certainty:** `certain`
- **Scope:** `league`
- **Full causal path:** Golden State Warriors drafts LaMelo Ball at pick 2. Charlotte Hornets simultaneously selects James Wiseman instead of LaMelo Ball. Both destinations are inside the user-specified Top 3.
- **Lead score:** 71.39 (components: historical_divergence=10.00, causal_reach=8.60, fan_relevance=10.00, specificity=4.00, surprise=8.50, franchise_identity=8.50, confidence=10.00, novelty=7.00)
- **Bonuses:** None (bonus)
- **Penalties:** None (penalty)
- **Ranking invariant affected result:** no
- **Next four candidate stories:**
  1. **65.05** — Charlotte passes on LaMelo Ball for James Wiseman (`franchise_turning_point` / `certain` / `drafting_team`)
     components: historical_divergence=10.00, causal_reach=4.00, fan_relevance=10.00, specificity=5.00, surprise=7.50, franchise_identity=7.50, confidence=10.00, novelty=7.00; bonuses: None (bonus); penalties: None (penalty)
  2. **64.00** — LaMelo Ball lands with Golden State (`franchise_turning_point` / `certain` / `drafting_team`)
     components: historical_divergence=10.00, causal_reach=4.00, fan_relevance=10.00, specificity=4.00, surprise=7.50, franchise_identity=7.50, confidence=10.00, novelty=7.00; bonuses: None (bonus); penalties: None (penalty)
  3. **53.41** — Charlotte takes James Wiseman over LaMelo Ball (`franchise_turning_point` / `strong_inference` / `drafting_team`)
     components: historical_divergence=9.00, causal_reach=4.00, fan_relevance=10.00, specificity=4.00, surprise=7.50, franchise_identity=7.50, confidence=6.40, novelty=7.00; bonuses: None (bonus); penalties: duplicate_cluster_rewrite (6.0)
  4. **42.01** — LaMelo Ball lands with Golden State (`franchise_turning_point` / `strong_inference` / `drafting_team`)
     components: historical_divergence=9.00, causal_reach=4.00, fan_relevance=10.00, specificity=4.00, surprise=7.50, franchise_identity=7.50, confidence=6.40, novelty=3.00; bonuses: None (bonus); penalties: repeated_dynasty_window_framing (8.0); duplicate_cluster_rewrite (6.0)
- **Stories current data could not represent:** none flagged for this scenario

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
- **Selected lead headline:** Chicago escapes the Patrick Williams extension
- **Reader-facing explanation:** If Williams is consumed by the Top 3 rewrite, he is never on Chicago, so the exact extension Chicago later gave him cannot occur.
- **Consequence category:** `avoided_contract`
- **Candidate class:** `bad_draft_or_extension_avoided`
- **Certainty:** `certain`
- **Scope:** `league`
- **Full causal path:** Golden State Warriors draft Patrick Williams at pick 2. Counterfactual Top 3 drafts Williams → he never reaches Chicago at pick 4 → Chicago cannot extend the player it never drafted → that exact contract obligation disappears.
- **Lead score:** 53.18 (components: historical_divergence=8.25, causal_reach=3.30, fan_relevance=5.00, specificity=7.00, surprise=6.00, franchise_identity=2.50, confidence=10.00, novelty=9.00)
- **Bonuses:** None (bonus)
- **Penalties:** None (penalty)
- **Ranking invariant affected result:** no
- **Next four candidate stories:**
  1. **49.46** — Golden State swaps one disappointing outcome for another (`roster_construction` / `strong_inference` / `drafting_team`)
     components: historical_divergence=5.00, causal_reach=4.00, fan_relevance=4.00, specificity=5.00, surprise=4.00, franchise_identity=2.50, confidence=6.40, novelty=7.00; bonuses: honest_low_impact_framing (10.0); penalties: None (penalty)
  2. **42.68** — Chicago has more mid-2020s financial flexibility without the Williams extension (`cap_flexibility` / `strong_inference` / `league`)
     components: historical_divergence=6.25, causal_reach=3.30, fan_relevance=5.00, specificity=7.00, surprise=6.00, franchise_identity=2.50, confidence=8.00, novelty=9.00; bonuses: None (bonus); penalties: duplicate_cluster_rewrite (6.0)
  3. **40.62** — Chicago no longer gets Williams as its long, switchable wing stabilizer. (`avoided_contract` / `strong_inference` / `league`)
     components: historical_divergence=2.25, causal_reach=5.50, fan_relevance=2.00, specificity=8.00, surprise=4.50, franchise_identity=2.50, confidence=6.40, novelty=9.00; bonuses: None (bonus); penalties: None (penalty)
  4. **26.46** — Golden State swaps James Wiseman for Patrick Williams (`roster_construction` / `strong_inference` / `drafting_team`)
     components: historical_divergence=1.00, causal_reach=4.00, fan_relevance=2.00, specificity=4.00, surprise=4.00, franchise_identity=4.00, confidence=6.40, novelty=7.00; bonuses: None (bonus); penalties: duplicate_cluster_rewrite (6.0)
- **Stories current data could not represent:**
  - `displaced_player_lands_elsewhere` (cannot_represent): Stay-with-drafter does not invent destinations outside picks 1–3 for real Top 3 players absent from the alternate Top 3 (james-wiseman). Moves that remain inside the explicit Top 3 are represented as board-assignment candidates.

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
- **Selected lead headline:** Charlotte passes on LaMelo Ball for Cole Anthony
- **Reader-facing explanation:** Charlotte never drafts LaMelo Ball, erasing the franchise path built around that selection, and takes Cole Anthony instead.
- **Consequence category:** `franchise_turning_point`
- **Candidate class:** `franchise_loses_drafted_star`
- **Certainty:** `certain`
- **Scope:** `drafting_team`
- **Full causal path:** Pick 3: Charlotte selects Cole Anthony instead of LaMelo Ball. LaMelo Ball never becomes that franchise's drafted centerpiece in this rewrite (explicit Top 3 assignment).
- **Lead score:** 65.05 (components: historical_divergence=10.00, causal_reach=4.00, fan_relevance=10.00, specificity=5.00, surprise=7.50, franchise_identity=7.50, confidence=10.00, novelty=7.00)
- **Bonuses:** None (bonus)
- **Penalties:** None (penalty)
- **Ranking invariant affected result:** no
- **Next four candidate stories:**
  1. **53.41** — Charlotte takes Cole Anthony over LaMelo Ball (`franchise_turning_point` / `strong_inference` / `drafting_team`)
     components: historical_divergence=9.00, causal_reach=4.00, fan_relevance=10.00, specificity=4.00, surprise=7.50, franchise_identity=7.50, confidence=6.40, novelty=7.00; bonuses: None (bonus); penalties: duplicate_cluster_rewrite (6.0)
  2. **39.57** — Orlando no longer gets Anthony as its bench shot-creation bridge. (`roster_construction` / `strong_inference` / `league`)
     components: historical_divergence=2.25, causal_reach=5.50, fan_relevance=2.00, specificity=7.00, surprise=4.50, franchise_identity=2.50, confidence=6.40, novelty=9.00; bonuses: None (bonus); penalties: None (penalty)
- **Stories current data could not represent:**
  - `displaced_player_lands_elsewhere` (cannot_represent): Stay-with-drafter does not invent destinations outside picks 1–3 for real Top 3 players absent from the alternate Top 3 (lamelo-ball). Moves that remain inside the explicit Top 3 are represented as board-assignment candidates.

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
- **Selected lead headline:** Minnesota passes on Anthony Edwards for Obi Toppin
- **Reader-facing explanation:** Minnesota never drafts Anthony Edwards, erasing the franchise path built around that selection, and takes Obi Toppin instead.
- **Consequence category:** `franchise_turning_point`
- **Candidate class:** `franchise_loses_drafted_star`
- **Certainty:** `certain`
- **Scope:** `drafting_team`
- **Full causal path:** Pick 1: Minnesota selects Obi Toppin instead of Anthony Edwards. Anthony Edwards never becomes that franchise's drafted centerpiece in this rewrite (explicit Top 3 assignment).
- **Lead score:** 65.05 (components: historical_divergence=10.00, causal_reach=4.00, fan_relevance=10.00, specificity=5.00, surprise=7.50, franchise_identity=7.50, confidence=10.00, novelty=7.00)
- **Bonuses:** None (bonus)
- **Penalties:** None (penalty)
- **Ranking invariant affected result:** no
- **Next four candidate stories:**
  1. **54.76** — Minnesota takes Obi Toppin over Anthony Edwards (`franchise_turning_point` / `strong_inference` / `drafting_team`)
     components: historical_divergence=10.00, causal_reach=4.00, fan_relevance=10.00, specificity=4.00, surprise=7.50, franchise_identity=7.50, confidence=6.40, novelty=7.00; bonuses: None (bonus); penalties: duplicate_cluster_rewrite (6.0)
  2. **52.36** — Indiana loses Toppin's bench finishing path; New York loses a modest trade chip. (`downstream_trade` / `certain` / `league`)
     components: historical_divergence=3.25, causal_reach=9.70, fan_relevance=2.00, specificity=8.00, surprise=3.50, franchise_identity=6.50, confidence=8.80, novelty=9.00; bonuses: None (bonus); penalties: None (penalty)
- **Stories current data could not represent:**
  - `displaced_player_lands_elsewhere` (cannot_represent): Stay-with-drafter does not invent destinations outside picks 1–3 for real Top 3 players absent from the alternate Top 3 (anthony-edwards). Moves that remain inside the explicit Top 3 are represented as board-assignment candidates.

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
- **Selected lead headline:** Anthony Edwards lands with Golden State; Minnesota builds around James Wiseman
- **Reader-facing explanation:** The alternate Top 3 explicitly reassigns Anthony Edwards to Golden State Warriors while Minnesota Timberwolves takes James Wiseman.
- **Consequence category:** `multi_team_ripple`
- **Candidate class:** `explicit_top3_reassignment`
- **Certainty:** `certain`
- **Scope:** `league`
- **Full causal path:** Golden State Warriors drafts Anthony Edwards at pick 2. Minnesota Timberwolves simultaneously selects James Wiseman instead of Anthony Edwards. Both destinations are inside the user-specified Top 3.
- **Lead score:** 71.39 (components: historical_divergence=10.00, causal_reach=8.60, fan_relevance=10.00, specificity=4.00, surprise=8.50, franchise_identity=8.50, confidence=10.00, novelty=7.00)
- **Bonuses:** None (bonus)
- **Penalties:** None (penalty)
- **Ranking invariant affected result:** no
- **Next four candidate stories:**
  1. **65.05** — Minnesota passes on Anthony Edwards for James Wiseman (`franchise_turning_point` / `certain` / `drafting_team`)
     components: historical_divergence=10.00, causal_reach=4.00, fan_relevance=10.00, specificity=5.00, surprise=7.50, franchise_identity=7.50, confidence=10.00, novelty=7.00; bonuses: None (bonus); penalties: None (penalty)
  2. **64.00** — Anthony Edwards lands with Golden State (`franchise_turning_point` / `certain` / `drafting_team`)
     components: historical_divergence=10.00, causal_reach=4.00, fan_relevance=10.00, specificity=4.00, surprise=7.50, franchise_identity=7.50, confidence=10.00, novelty=7.00; bonuses: None (bonus); penalties: None (penalty)
  3. **54.76** — Minnesota takes James Wiseman over Anthony Edwards (`franchise_turning_point` / `strong_inference` / `drafting_team`)
     components: historical_divergence=10.00, causal_reach=4.00, fan_relevance=10.00, specificity=4.00, surprise=7.50, franchise_identity=7.50, confidence=6.40, novelty=7.00; bonuses: None (bonus); penalties: duplicate_cluster_rewrite (6.0)
  4. **43.36** — Anthony Edwards lands with Golden State (`franchise_turning_point` / `strong_inference` / `drafting_team`)
     components: historical_divergence=10.00, causal_reach=4.00, fan_relevance=10.00, specificity=4.00, surprise=7.50, franchise_identity=7.50, confidence=6.40, novelty=3.00; bonuses: None (bonus); penalties: repeated_dynasty_window_framing (8.0); duplicate_cluster_rewrite (6.0)
- **Stories current data could not represent:** none flagged for this scenario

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
- **Selected lead headline:** Three picks erase Edwards in Minnesota, Maxey in Philadelphia, and Bane in Memphis
- **Reader-facing explanation:** Maxey goes first, Bane second, and Williams third—removing franchise paths Memphis, Philadelphia, Minnesota, and Charlotte actually built.
- **Consequence category:** `multi_team_ripple`
- **Candidate class:** `whole_board_cascade`
- **Certainty:** `certain`
- **Scope:** `league`
- **Full causal path:** Minnesota Timberwolves draft Tyrese Maxey at pick 1. Counterfactual drafting team selects Maxey → he never reaches Philadelphia at pick 21 → the Sixers' real second-side / eventual primary scoring bridge disappears from that franchise's horizon. Golden State Warriors draft Desmond Bane at pick 2. Counterfactual Top 3 consumes Bane → he is unavailable at the real late-first slot → Memphis never receives that movement shooter via the historical draft-night path → Memphis spacing/secondary-creation construction changes. Pick 1: Minnesota selects Tyrese Maxey instead of Anthony Edwards. Anthony Edwards never becomes that franchise's drafted centerpiece in this rewrite (explicit Top 3 assignment). Pick 3: Charlotte selects Patrick Williams instead of LaMelo Ball. LaMelo Ball never becomes that franchise's drafted centerpiece in this rewrite (explicit Top 3 assignment).
- **Lead score:** 85.40 (components: historical_divergence=10.00, causal_reach=10.00, fan_relevance=10.00, specificity=8.00, surprise=7.50, franchise_identity=8.50, confidence=10.00, novelty=9.00)
- **Bonuses:** whole_board_cascade (7.5)
- **Penalties:** None (penalty)
- **Ranking invariant affected result:** no
- **Next four candidate stories:**
  1. **81.24** — Minnesota replaces Anthony Edwards with Tyrese Maxey — Philadelphia never develops Tyrese Maxey (`multi_team_ripple` / `certain` / `league`)
     components: historical_divergence=10.00, causal_reach=8.60, fan_relevance=10.00, specificity=7.00, surprise=8.50, franchise_identity=8.50, confidence=10.00, novelty=9.00; bonuses: cross_franchise_synthesis (5.0); penalties: None (penalty)
  2. **80.40** — Golden State drafts Desmond Bane; Memphis never gets Desmond Bane beside its young core (`traded_pick_cascade` / `certain` / `league`)
     components: historical_divergence=10.00, causal_reach=10.00, fan_relevance=10.00, specificity=8.00, surprise=8.50, franchise_identity=8.50, confidence=10.00, novelty=9.00; bonuses: cross_franchise_synthesis (1.5); penalties: None (penalty)
  3. **77.92** — Memphis never gets Desmond Bane beside its young core (`traded_pick_cascade` / `certain` / `league`)
     components: historical_divergence=10.00, causal_reach=7.50, fan_relevance=9.00, specificity=8.00, surprise=9.00, franchise_identity=8.50, confidence=10.00, novelty=9.00; bonuses: named_certain_historical_event (2.5); penalties: None (penalty)
  4. **77.74** — Minnesota drafts Tyrese Maxey; Philadelphia never develops Tyrese Maxey (`player_career` / `certain` / `league`)
     components: historical_divergence=10.00, causal_reach=8.60, fan_relevance=10.00, specificity=7.00, surprise=8.50, franchise_identity=8.50, confidence=10.00, novelty=9.00; bonuses: cross_franchise_synthesis (1.5); penalties: None (penalty)
- **Stories current data could not represent:**
  - `displaced_player_lands_elsewhere` (cannot_represent): Stay-with-drafter does not invent destinations outside picks 1–3 for real Top 3 players absent from the alternate Top 3 (anthony-edwards, james-wiseman, lamelo-ball). Moves that remain inside the explicit Top 3 are represented as board-assignment candidates.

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
- **Selected lead headline:** The new Top 3 erases both the Anthony Edwards and LaMelo Ball eras
- **Reader-facing explanation:** Multiple real Top 3 franchise-star paths are displaced by the explicit alternate board.
- **Consequence category:** `franchise_turning_point`
- **Candidate class:** `franchise_era_or_identity_disappears`
- **Certainty:** `certain`
- **Scope:** `league`
- **Full causal path:** The alternate Top 3 removes Anthony Edwards and LaMelo Ball from the franchises that actually drafted them, replacing those centerpiece paths in one board.
- **Lead score:** 71.39 (components: historical_divergence=10.00, causal_reach=8.60, fan_relevance=10.00, specificity=4.00, surprise=8.50, franchise_identity=8.50, confidence=10.00, novelty=7.00)
- **Bonuses:** None (bonus)
- **Penalties:** None (penalty)
- **Ranking invariant affected result:** yes — Lead-result invariant: generic local improvement cannot outrank a clearly stronger, well-supported consequence.
- **Next four candidate stories:**
  1. **65.05** — Minnesota passes on Anthony Edwards for Deni Avdija (`franchise_turning_point` / `certain` / `drafting_team`)
     components: historical_divergence=10.00, causal_reach=4.00, fan_relevance=10.00, specificity=5.00, surprise=7.50, franchise_identity=7.50, confidence=10.00, novelty=7.00; bonuses: None (bonus); penalties: None (penalty)
  2. **65.05** — Charlotte passes on LaMelo Ball for Isaac Okoro (`franchise_turning_point` / `certain` / `drafting_team`)
     components: historical_divergence=10.00, causal_reach=4.00, fan_relevance=10.00, specificity=5.00, surprise=7.50, franchise_identity=7.50, confidence=10.00, novelty=7.00; bonuses: None (bonus); penalties: None (penalty)
  3. **64.56** — The Avdija trade path to Portland disappears (`downstream_trade` / `certain` / `league`)
     components: historical_divergence=8.25, causal_reach=7.50, fan_relevance=6.00, specificity=8.00, surprise=6.00, franchise_identity=6.50, confidence=10.00, novelty=9.00; bonuses: None (bonus); penalties: None (penalty)
  4. **62.79** — Portland loses Avdija's breakout starting-forward runway; Washington loses the asset that returned him. (`downstream_trade` / `certain` / `league`)
     components: historical_divergence=6.25, causal_reach=9.70, fan_relevance=5.00, specificity=8.00, surprise=5.50, franchise_identity=6.50, confidence=10.00, novelty=9.00; bonuses: None (bonus); penalties: None (penalty)
- **Stories current data could not represent:**
  - `displaced_player_lands_elsewhere` (cannot_represent): Stay-with-drafter does not invent destinations outside picks 1–3 for real Top 3 players absent from the alternate Top 3 (anthony-edwards, james-wiseman, lamelo-ball). Moves that remain inside the explicit Top 3 are represented as board-assignment candidates.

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
- **Lead score:** 49.41 (components: historical_divergence=5.25, causal_reach=5.50, fan_relevance=5.00, specificity=8.00, surprise=4.50, franchise_identity=2.50, confidence=8.00, novelty=9.00)
- **Bonuses:** None (bonus)
- **Penalties:** None (penalty)
- **Ranking invariant affected result:** no
- **Next four candidate stories:**
  1. **29.36** — Golden State drafts Devin Vassell instead of James Wiseman (`contender_window` / `strong_inference` / `drafting_team`)
     components: historical_divergence=3.85, causal_reach=4.00, fan_relevance=6.00, specificity=4.00, surprise=2.95, franchise_identity=5.00, confidence=6.40, novelty=3.00; bonuses: None (bonus); penalties: repeated_dynasty_window_framing (8.0)
- **Stories current data could not represent:**
  - `displaced_player_lands_elsewhere` (cannot_represent): Stay-with-drafter does not invent destinations outside picks 1–3 for real Top 3 players absent from the alternate Top 3 (james-wiseman). Moves that remain inside the explicit Top 3 are represented as board-assignment candidates.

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
- **Lead score:** 83.84 (components: historical_divergence=10.00, causal_reach=8.60, fan_relevance=10.00, specificity=9.00, surprise=9.00, franchise_identity=8.50, confidence=10.00, novelty=9.00)
- **Bonuses:** named_certain_historical_event (5.0)
- **Penalties:** None (penalty)
- **Ranking invariant affected result:** no
- **Next four candidate stories:**
  1. **81.45** — Golden State drafts Tyrese Haliburton; the Haliburton-for-Sabonis trade disappears (`downstream_trade` / `certain` / `league`)
     components: historical_divergence=10.00, causal_reach=10.00, fan_relevance=10.00, specificity=9.00, surprise=8.50, franchise_identity=8.50, confidence=10.00, novelty=9.00; bonuses: cross_franchise_synthesis (1.5); penalties: None (penalty)
  2. **77.56** — Indiana no longer gets Haliburton as its franchise creation engine; Sacramento loses the asset that returned an All-Star big. (`downstream_trade` / `certain` / `league`)
     components: historical_divergence=10.00, causal_reach=9.70, fan_relevance=10.00, specificity=8.00, surprise=7.50, franchise_identity=8.50, confidence=10.00, novelty=9.00; bonuses: None (bonus); penalties: None (penalty)
  3. **71.39** — LaMelo Ball lands with Minnesota; Charlotte builds around Patrick Williams (`multi_team_ripple` / `certain` / `league`)
     components: historical_divergence=10.00, causal_reach=8.60, fan_relevance=10.00, specificity=4.00, surprise=8.50, franchise_identity=8.50, confidence=10.00, novelty=7.00; bonuses: None (bonus); penalties: None (penalty)
  4. **71.39** — The new Top 3 erases both the Anthony Edwards and LaMelo Ball eras (`franchise_turning_point` / `certain` / `league`)
     components: historical_divergence=10.00, causal_reach=8.60, fan_relevance=10.00, specificity=4.00, surprise=8.50, franchise_identity=8.50, confidence=10.00, novelty=7.00; bonuses: None (bonus); penalties: None (penalty)
- **Stories current data could not represent:**
  - `displaced_player_lands_elsewhere` (cannot_represent): Stay-with-drafter does not invent destinations outside picks 1–3 for real Top 3 players absent from the alternate Top 3 (anthony-edwards, james-wiseman). Moves that remain inside the explicit Top 3 are represented as board-assignment candidates.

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
- **Selected lead headline:** Charlotte passes on LaMelo Ball for Isaac Okoro
- **Reader-facing explanation:** Charlotte never drafts LaMelo Ball, erasing the franchise path built around that selection, and takes Isaac Okoro instead.
- **Consequence category:** `franchise_turning_point`
- **Candidate class:** `franchise_loses_drafted_star`
- **Certainty:** `certain`
- **Scope:** `drafting_team`
- **Full causal path:** Pick 3: Charlotte selects Isaac Okoro instead of LaMelo Ball. LaMelo Ball never becomes that franchise's drafted centerpiece in this rewrite (explicit Top 3 assignment).
- **Lead score:** 65.05 (components: historical_divergence=10.00, causal_reach=4.00, fan_relevance=10.00, specificity=5.00, surprise=7.50, franchise_identity=7.50, confidence=10.00, novelty=7.00)
- **Bonuses:** None (bonus)
- **Penalties:** None (penalty)
- **Ranking invariant affected result:** no
- **Next four candidate stories:**
  1. **53.41** — Charlotte takes Isaac Okoro over LaMelo Ball (`franchise_turning_point` / `strong_inference` / `drafting_team`)
     components: historical_divergence=9.00, causal_reach=4.00, fan_relevance=10.00, specificity=4.00, surprise=7.50, franchise_identity=7.50, confidence=6.40, novelty=7.00; bonuses: None (bonus); penalties: duplicate_cluster_rewrite (6.0)
  2. **40.62** — Cleveland no longer gets Okoro as its early point-of-attack wing stopper. (`roster_construction` / `strong_inference` / `league`)
     components: historical_divergence=2.25, causal_reach=5.50, fan_relevance=2.00, specificity=8.00, surprise=4.50, franchise_identity=2.50, confidence=6.40, novelty=9.00; bonuses: None (bonus); penalties: None (penalty)
- **Stories current data could not represent:**
  - `displaced_player_lands_elsewhere` (cannot_represent): Stay-with-drafter does not invent destinations outside picks 1–3 for real Top 3 players absent from the alternate Top 3 (lamelo-ball). Moves that remain inside the explicit Top 3 are represented as board-assignment candidates.

**Human review**

| Verdict (Gold / Good / Correct but boring / Wrong lead / Unsupported) |  |
| Send-to-a-friend score (1–5) |  |
| Most important actual consequence |  |
| Better lead angle |  |
| Missing historical fact or dependency |  |
| Certainty correction |  |
| Notes |  |

### C32 — Bane #1, Haliburton #2, Maxey #3

- **Bucket:** whole_board_cascade
- **Why included:** Human-reviewed whole-board cascade case — connected surface impact beats any single consequence; do not solve via the Bane/Haliburton 0.06 gap
- **Counterfactual selection:** #1 desmond-bane, #2 tyrese-haliburton, #3 tyrese-maxey
- **Selected lead headline:** Three picks erase Edwards in Minnesota, the Haliburton-for-Sabonis trade, and Maxey in Philadelphia
- **Reader-facing explanation:** Bane goes first, Haliburton second, and Maxey third—removing franchise paths Sacramento, Indiana, Memphis, Philadelphia, Minnesota, and Charlotte actually built.
- **Consequence category:** `multi_team_ripple`
- **Candidate class:** `whole_board_cascade`
- **Certainty:** `certain`
- **Scope:** `league`
- **Full causal path:** Golden State Warriors draft Tyrese Haliburton at pick 2. Counterfactual drafting team selects Haliburton → he never becomes Sacramento's draft asset → the February 2022 Haliburton-for-Sabonis package cannot be assembled → Indiana never receives that creation engine via that trade and Sacramento never receives Sabonis via that return. Charlotte Hornets draft Tyrese Maxey at pick 3. Counterfactual drafting team selects Maxey → he never reaches Philadelphia at pick 21 → the Sixers' real second-side / eventual primary scoring bridge disappears from that franchise's horizon. Minnesota Timberwolves draft Desmond Bane at pick 1. Counterfactual Top 3 consumes Bane → he is unavailable at the real late-first slot → Memphis never receives that movement shooter via the historical draft-night path → Memphis spacing/secondary-creation construction changes. Pick 1: Minnesota selects Desmond Bane instead of Anthony Edwards. Anthony Edwards never becomes that franchise's drafted centerpiece in this rewrite (explicit Top 3 assignment). Pick 3: Charlotte selects Tyrese Maxey instead of LaMelo Ball. LaMelo Ball never becomes that franchise's drafted centerpiece in this rewrite (explicit Top 3 assignment).
- **Lead score:** 86.95 (components: historical_divergence=10.00, causal_reach=10.00, fan_relevance=10.00, specificity=9.00, surprise=7.50, franchise_identity=8.50, confidence=10.00, novelty=9.00)
- **Bonuses:** whole_board_cascade (8.0)
- **Penalties:** None (penalty)
- **Ranking invariant affected result:** no
- **Next four candidate stories:**
  1. **83.90** — Minnesota replaces Anthony Edwards with Desmond Bane — Memphis never gets Desmond Bane beside its young core (`multi_team_ripple` / `certain` / `league`)
     components: historical_divergence=10.00, causal_reach=10.00, fan_relevance=10.00, specificity=8.00, surprise=8.50, franchise_identity=8.50, confidence=10.00, novelty=9.00; bonuses: cross_franchise_synthesis (5.0); penalties: None (penalty)
  2. **83.84** — The Haliburton-for-Sabonis trade disappears (`downstream_trade` / `certain` / `league`)
     components: historical_divergence=10.00, causal_reach=8.60, fan_relevance=10.00, specificity=9.00, surprise=9.00, franchise_identity=8.50, confidence=10.00, novelty=9.00; bonuses: named_certain_historical_event (5.0); penalties: None (penalty)
  3. **81.45** — Golden State drafts Tyrese Haliburton; the Haliburton-for-Sabonis trade disappears (`downstream_trade` / `certain` / `league`)
     components: historical_divergence=10.00, causal_reach=10.00, fan_relevance=10.00, specificity=9.00, surprise=8.50, franchise_identity=8.50, confidence=10.00, novelty=9.00; bonuses: cross_franchise_synthesis (1.5); penalties: None (penalty)
  4. **79.30** — Minnesota drafts Desmond Bane; Memphis never gets Desmond Bane beside its young core (`traded_pick_cascade` / `certain` / `league`)
     components: historical_divergence=10.00, causal_reach=10.00, fan_relevance=9.00, specificity=8.00, surprise=8.50, franchise_identity=8.50, confidence=10.00, novelty=9.00; bonuses: cross_franchise_synthesis (1.5); penalties: None (penalty)
- **Stories current data could not represent:**
  - `displaced_player_lands_elsewhere` (cannot_represent): Stay-with-drafter does not invent destinations outside picks 1–3 for real Top 3 players absent from the alternate Top 3 (anthony-edwards, james-wiseman, lamelo-ball). Moves that remain inside the explicit Top 3 are represented as board-assignment candidates.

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
