# Lead Story Selector — evaluation report

## Haliburton @ #2 (GSW) — two-franchise trade hinge
Expected concept: erased Haliburton-for-Sabonis trade / IND+SAC paths
Before (max impact_card): Warriors gain the cleanest late-Steph runway
After  (lead story):      The Haliburton-for-Sabonis trade disappears
Lead meta: scope=league category=downstream_trade certainty=certain score=86.84 invariant=True
Why: category=downstream_trade; certainty=certain; score=86.84; divergence=10.0; reach=8.600000000000001; fan=10.0; invariant=generic_local_cannot_beat_stronger
Top candidates:
  1. [86.84] The Haliburton-for-Sabonis trade disappears (league/downstream_trade/certain; penalties=-)
  2. [77.555] Indiana no longer gets Haliburton as its franchise creation engine; Sacramento loses the asset that returned an All-Star big. (league/downstream_trade/certain; penalties=-)
  3. [63.845] Indiana's Haliburton-centered roster direction changes (league/franchise_turning_point/strong_inference; penalties=duplicate_cluster_rewrite)
  4. [60.17] Sacramento's Sabonis-centered construction takes another route (league/franchise_turning_point/strong_inference; penalties=duplicate_cluster_rewrite)
  5. [19.017] Warriors gain the cleanest late-Steph runway (drafting_team/contender_window/strong_inference; penalties=generic_local_window,repeated_dynasty_window_framing)

## Maxey @ #1 (MIN) — contender-adjacent star path removed
Expected concept: Philadelphia loses Maxey path outranks local MIN bump
Before (max impact_card): Timberwolves pay an identity tax in the win column
After  (lead story):      Philadelphia loses Maxey's homegrown star path
Lead meta: scope=league category=player_career certainty=certain score=78.595 invariant=True
Why: category=player_career; certainty=certain; score=78.595; divergence=10.0; reach=3.3000000000000003; fan=10.0; invariant=generic_local_cannot_beat_stronger
Top candidates:
  1. [78.595] Philadelphia loses Maxey's homegrown star path (league/player_career/certain; penalties=-)
  2. [67.275] Philadelphia loses Maxey's speed pressure and second-side scoring bridge. (league/franchise_turning_point/strong_inference; penalties=-)
  3. [62.12] Philadelphia's offense has a softer floor without that homegrown creation (league/franchise_turning_point/strong_inference; penalties=duplicate_cluster_rewrite)
  4. [41.808] Timberwolves pay an identity tax in the win column (drafting_team/immediate_fit/strong_inference; penalties=-)

## Bane @ #3 (CHA) — draft-night routing cascade
Expected concept: Memphis Bane path / traded-pick routing
Before (max impact_card): Hornets lose their franchise identity engine
After  (lead story):      Memphis never receives the Bane draft-night path
Lead meta: scope=league category=traded_pick_cascade certainty=certain score=83.425 invariant=False
Why: category=traded_pick_cascade; certainty=certain; score=83.425; divergence=10.0; reach=7.5; fan=9.0
Top candidates:
  1. [83.425] Memphis never receives the Bane draft-night path (league/traded_pick_cascade/certain; penalties=-)
  2. [77.555] Memphis loses Bane's low-maintenance shooting and playoff-fit wing value. (league/downstream_trade/certain; penalties=-)
  3. [61.695] Memphis's shooting-and-spacing core is built differently (league/franchise_turning_point/strong_inference; penalties=duplicate_cluster_rewrite)
  4. [52.62] Boston loses a modest draft-night trade chip (league/franchise_turning_point/strong_inference; penalties=duplicate_cluster_rewrite)
  5. [46.16] Hornets lose their franchise identity engine (drafting_team/franchise_turning_point/strong_inference; penalties=-)

## Top 3 reshuffle only — local lead is legitimate
Expected concept: drafting-team story may lead (no outside ripples)
Before (max impact_card): Warriors gain the cleanest late-Steph runway
After  (lead story):      Hornets lose their franchise identity engine
Lead meta: scope=drafting_team category=franchise_turning_point certainty=strong_inference score=54.46 invariant=True
Why: category=franchise_turning_point; certainty=strong_inference; score=54.46; divergence=9.0; reach=4.0; fan=9.0; invariant=generic_local_cannot_beat_stronger
Top candidates:
  1. [54.46] Hornets lose their franchise identity engine (drafting_team/franchise_turning_point/strong_inference; penalties=-)
  2. [37.373] Timberwolves pay an identity tax in the win column (drafting_team/immediate_fit/strong_inference; penalties=-)
  3. [19.017] Warriors gain the cleanest late-Steph runway (drafting_team/contender_window/strong_inference; penalties=generic_local_window,repeated_dynasty_window_framing)

## Hayes @ #2 — limited downstream history
Expected concept: handles weak displacement without inventing drama
Before (max impact_card): Warriors flip roster identity more than the standings
After  (lead story):      Detroit avoids the Hayes developmental dead end
Lead meta: scope=league category=negative_outcome_avoided certainty=certain score=61.77 invariant=False
Why: category=negative_outcome_avoided; certainty=certain; score=61.77; divergence=6.5; reach=3.3000000000000003; fan=4.0
Top candidates:
  1. [61.77] Detroit avoids the Hayes developmental dead end (league/negative_outcome_avoided/certain; penalties=-)
  2. [46.35] Detroit loses almost nothing durable when Hayes never arrives. (league/negative_outcome_avoided/strong_inference; penalties=-)
  3. [21.31] Warriors flip roster identity more than the standings (drafting_team/contender_window/strong_inference; penalties=repeated_dynasty_window_framing)
