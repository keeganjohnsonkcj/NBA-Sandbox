# Analysis rules

**Status:** Locked with `docs/mvp-decisions.md`  
**Umbrella:** NBA Sandbox (internal long-term vision)  
**Branch in scope:** Redraft Lab: 2020 only  
**Naming note:** Not a simulation-engine spec. MVP analysis = diffs + static facts + assumptions + deterministic mock prose + directional heuristic fallout.

## Analysis philosophy

Prefer credible alternate history over arcade chaos or fake precision. Show a deterministic Top 3 diff, apply the locked assumption manifesto, then render the **2025 League Fallout Dashboard** (standings through **2024–25**) with labeled speculation. Core dossier prose remains anchored through **2022–23**. Results Brain v2 may also state dated editorial/historical consequences through the **2026 offseason** when source-backed chains support them — without extending the numerical standings model.

## Fact vs assumption vs speculation

| Layer | Definition | Example |
|-------|------------|---------|
| **Historical fact** | Source-backed record from the static local data pack (`verified: true` where listed) | Real 2020 picks 1–14; **2024–25** standings baseline |
| **Unverified provisional baseline** | Local standings used for directional arcs only (`verified: false`) | **2020–21…2023–24** standings tables |
| **Structured assumption** | Locked MVP rule | Stay-with-drafter through the fallout horizon; no exceptions |
| **Internal model assumption** | Hand-authored knowledge input (`verified: false`) | Impact scores, fit tags, displacement value tiers |
| **Speculative analysis** | Schema-bound fallout estimate / mock-report claims | Win deltas, seed movement, identity spotlights |

**Rule:** Deterministic diffs are never written by a model. Reports validate against `docs/report-schema.md`. Runtime uses **`deterministic_mock_v1`** — **no LLM calls**.

## Redraft reconstruction rules (MVP)

1. Year: 2020 only. UI title: **Redraft Lab: 2020**.
2. Mode: Top 3 Rewrite only.
3. Order fixed: pick numbers / team slots do not change.
4. Editable: picks 1–3 only, from the **15-name curated board**.
5. Read-only context: picks 4–14 show real outcomes.
6. Uniqueness: each curated player at most once in picks 1–3.
7. No trades in the rewrite UI.

## Transparent assumption layer (locked)

| Assumption | MVP value |
|------------|-----------|
| Draft order | Fixed to real 2020 slots |
| Dossier horizon | Through **end of 2022–23 NBA season** |
| Fallout horizon | Five seasons **2020–21 … 2024–25** (default **2024–25**) |
| Editorial consequence horizon | **2020 draft through 2026 offseason** (historical dependencies / organizational chains only; no 2025–26 win deltas) |
| Player movement | Stay with drafting team for full fallout horizon; **no exceptions** |
| Post-draft real trades | Not imported into alternate timelines |
| Later real outcomes | Optional labeled comparison footnotes only |
| Contracts / cap | Ignored |
| Injuries / coaching chaos | Not modeled as rules |
| Knowledge inputs | Hand-authored local JSON; baseline facts reviewed; scores/fit/displacement judgments stay `verified=false` |

## Franchise Impact (MVP)

Short **prose** inside the main report for at most **3 teams** affected by picks 1–3. No numeric scores, no all-30 model.

## Confidence levels

`Medium` | `Low` only for alternate-timeline humility. No fake percentages. Fallout notes default speculative.

## How MVP analysis is generated

```txt
User Top 3 rewrite (curated board)
  → Scenario builder
  → Deterministic draft diff (code)
  → Attach static facts + locked assumptions + knowledge layer
  → Deterministic mock report + win-delta fallout
  → Lead Story Selector ranks grounded consequences for the dossier headline
  → Validate TimelineReport schema → render 2025 League Fallout Dashboard
```

Lead Story Selector (`lead_story_v2`) compares drafting-team impact cards, displacement paths, authored historical ripples, dated editorial event chains, and **explicit Top 3 board-assignment** consequences (including two-sided reassignment synthesis when both destinations are inside the user-specified Top 3). When one rewrite erases **at least three distinct causal clusters** spanning **more than one consequence type** (and at least two erased real-world path clusters), it may also emit a deterministic **whole-board cascade** candidate: the rock (splash of direct pick changes) and its expanding rings (lost player paths, erased trades, changed franchise identities). Cascade headlines name at most three certain anchors; supporting copy may list the broader set of affected franchises. Cascades must not invent destinations, must not win merely by listing more teams, and must not beat a deeper dated organizational spine solely by listing breadth. Deduplicate by causal cluster before measuring breadth (multiple Haliburton–Sabonis phrasings count as one).

**Results Brain v2 editorial doctrine:** separate ledger (facts / model outputs), newsroom (causal interpretation and prioritization), and front page (one declarative hero package + rabbit holes + receipts). The hero must be outcome-first: if the user could infer the headline merely by rereading the three selections, it cannot be the hero. Human/organizational impact (leadership, locker room, identity, recruitment) counts when reviewed and time-scoped. Bold editorial projections may lead only when the triggering historical removal is certain, the intermediate chain has multiple reviewed supports, the claim is causally specific, receipts expose the evidence tiers immediately, and alternate certainty remains Medium/Low. Never belittle a changed board as insignificant; search for the strongest supported structural consequence. Speculative exact championship/series/award winners still cannot lead as fact. It does not call an LLM, does not invent picks 4–14 destinations or replacement trades, and must not systematically favor trades, multi-team reach, or local runway copy. Categories compete; multi-team reach is a scoring signal, not an automatic winner.

**Team Intelligence Pack v1:** companion research corpus at `data/teams/intelligence/` covering all 30 teams from the 2020 draft through the 2026 offseason with honest depth labels. It stores identity, dated timelines, human context, hinges, reactions, and inactive story seeds. New TI story seeds remain `inactive` / `may_lead=false`. Human calibration synthesis lives under `data/teams/intelligence/calibration/` (raw responses, normalized results, editorial doctrine, evidence matrix). Narrow activation uses dated `editorial-event-chains.json` spines only — declaration-last, causal braid over pileup, singular-hero dominance when earned, contextual era significance (no franchise-fandom hard-coding), player afterlife, and negative-space research gates. See `docs/team-intelligence-schema.md` and `data/teams/intelligence/calibration/editorial-doctrine-v1.md`.

## Explicit non-goals (analysis)

Full season simulation · player-development physics · salary-cap accuracy · precise prediction · Monte Carlo title odds · all-30 modeling · prompt-only formatting · live APIs · LLM calls
