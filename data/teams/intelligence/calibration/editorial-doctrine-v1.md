# Team Intelligence editorial doctrine — Human Calibration Synthesis v1

**Status:** Approved from Keegan calibration v1.1.1 + implementer synthesis  
**Scope:** Redraft Lab Results Brain editorial selection (companion to locked Gold A)  
**Non-goals:** No franchise-fandom hard-coding; no bulk seed activation; no blind weight conversion of rankings

## Declaration-last architecture

Required pipeline:

1. Resolve exact draft changes (fixed Minnesota → Golden State → Charlotte order).
2. Construct the historical dependency graph.
3. Identify removed and added player paths.
4. Scan downstream transactions, roster construction, identity, human influence, contracts, ownership behavior, and league pathways.
5. Assign claim tiers and confidence.
6. Generate eligible lead candidates.
7. Determine cover architecture: singular, causally braided, or hero-plus-rabbit-holes.
8. Select the winning architecture.
9. Render declaration, impact paragraph, bow, receipts, and rabbit holes **last**.

Do **not** generate an exciting sentence and then hunt for facts.

## Causal synthesis versus pileup

Prefer a combined cover only when components share a legible causal spine.

| Good | Bad |
|------|-----|
| Haliburton removed → Sabonis trade erased → Indiana identity never forms → roster/fiscal/conference effects | Maxey/LeBron + unrelated GSW bridge + unrelated LaMelo identity |

Package-selection signals (inspectable; not automatic winners):

- `causal_coherence`
- `shared_hinge_strength`
- `downstream_connectivity`
- `bundle_complexity`
- `independent_hero_collision`
- `reader_cognitive_load`

High consequence volume with low causal coherence loses to a sharp singular hero.

## Singular-hero dominance

One consequence may own the cover when it dominates via some combination of franchise identity, personality/human centrality, organizational direction, contender relevance, era historical importance, downstream transaction reach, conference/league pathways, cultural significance, and evidentiary strength.

Do not force equal representation of all three selections.

## Contextual era significance

Do **not** encode a permanent Warriors bonus or Sacramento penalty.

Assess per board:

- Was the team central to championships or conference structure in the modeled period?
- Did the consequence affect a defining player or team-building era?
- Did it alter transactions involving other important teams?
- Did it create or close meaningful competitive pathways?
- Was the effect local, or did it propagate?

Keegan’s team salience comments are calibration evidence about reader attention — not permission to hard-code fandom.

## Player afterlife and hidden value

Follow displaced players through development, contracts, major trades, later destinations, playoff roles, franchise identity, and subsequent transaction value. Importance is not frozen at draft night.

Examples: Avdija Washington→Portland; Bane Memphis→Orlando.

Do not invent the alternate destination. Change a later historical destination only when its prerequisite player path is erased.

## Negative-space league scan

After direct teams, inspect uninvolved teams whose pathways change via rivals, transaction partners, remaining free agents/trade targets, cap competition, ownership spending, coaching/FO survival, and contender windows.

Knicks pathway and Milwaukee/Turner dependency are **research candidates**, not automatic live conclusions.

## Supporting material retains value

Supporting ≠ insignificant. Preserve localized roster consequences, rivalry/history, development losses, transaction afterlives, and quiet structural patterns — without promoting them merely to equalize every affected team.

## Calibration validity rules

- Board order resolves through fixed Minnesota–Golden State–Charlotte draft order.
- Every alternate selection is compared to the historical pick.
- An unchanged pick cannot be an alternate-timeline Hero.
- Unchanged history may appear only as explicitly labeled baseline context.
- A consequence cannot claim a team loses a player it still selects.
- Invalid scenarios cannot produce engine-weight labels.
- Qualitative doctrine may be preserved separately from invalid rankings.
- Do not fabricate rankings Keegan did not provide.

## Public vs internal language

Internal doctrine terms (Hero, Supporting, cover, rabbit hole, pileup, calibration, research-only, evidence gate) belong in metadata, audits, and calibration docs. Public declaration / impact / bow / rabbit-hole cards must be reader-facing NBA analysis only.

Research-only rabbit-hole hints use `status: research_only` and `public_eligible: false`. They remain on candidates as `research_only_hints` but never render in `hero_package.rabbit_holes`.

## Package-selection signals

All six `package_signals` fields lightly influence ranking (coherence/hinge/downstream positive; complexity/collision/load penalties). The engine selects among **authored** candidate architectures; it does not autonomously invent a new causal braid from arbitrary consequences.

## Legacy stakes (inherited doctrine)

Late-career contender-window changes can matter because they alter plausible all-time legacy races: championship totals, era comparisons, final-career narratives, rivalry with another all-time player, and organizational attempts to extend a superstar window.

These are legitimate editorial stakes when attached to an evidenced roster/window change. They are **not** guaranteed championships. A plausible fifth-ring push is not a fifth ring. Exact title outcomes remain `editorial_projection`. The doctrine is draft-agnostic — not Steph/LeBron-only.

## Locked exceptions

- **Gold A** (Maxey→Philadelphia→2026 LeBron on Haliburton/Maxey/Bane) remains locked and unchanged.
- Team Intelligence story seeds remain inactive research ledger entries unless a separate explicit activation decision flips them; live activation uses editorial-event-chains only.
- **Pairwise calibration:** when Maxey→Philly→LeBron and Edwards Top 3 reassignment both fire, Maxey owns the cover; Edwards is primary Supporting (`pairwise-preferences-v1.json`).
