# Cursor implementation prompt — Results Brain v2

You are working in the existing **NBA Sandbox / Redraft Lab: 2020** repository at:

`/Users/keegan/Downloads/NBA Sandbox`

The intended active branch is:

`cursor/whole-board-cascade-followup`

The repository was clean and aligned with `origin/cursor/whole-board-cascade-followup` when this handoff was prepared. Confirm that with `git status --short --branch` before editing. Preserve any changes that appeared after this handoff. Do not commit, push, merge, rebase, reset, or discard work unless the user separately asks.

## Read this first

Before changing code, read these files completely and treat them as the current implementation contract:

- `.cursor/rules/nba-project.mdc`
- `NBA_PROJECT_CHARTER.md`
- `docs/handoff-product-state.md`
- `docs/mvp-decisions.md`
- `docs/analysis-rules.md`
- `docs/report-schema.md`
- `design/product-voice.md`
- `logic/redraft2020/lead_story.py`
- `logic/redraft2020/league_fallout.py`
- `logic/redraft2020/mock_report.py`
- `logic/redraft2020/data_pack.py`
- `data/players/2020/historical-ripples.json`
- `data/sources/verification-notes.json`
- `logic/tests/test_lead_story.py`
- `logic/tests/test_whole_board_cascade.py`
- `tools/calibrate_lead_story.py`
- `app/static/app.js`
- `app/static/app.css`
- `app/export/README.md`

Do not replace the existing architecture. The repository already has a valuable deterministic Lead Story Selector, a Basketball Brain layer, historical-ripple records, whole-board cascade candidates, 2,730 precomputed scenarios, app/export parity, and a quality gate. Extend that system with a small, tested vertical slice.

## Objective

Revamp the first results bucket so it behaves like an excellent NBA editor who has audited the full stored timeline—not like a template that converts the user’s selections into a sentence.

The current failure mode is exemplified by copy such as:

> This Top 3 erases Ball in Charlotte, the Haliburton-for-Sabonis trade, and Maxey in Philadelphia.

That statement is accurate but low-value. It mostly repeats the selected players and their immediate displacement. The user can infer much of it from the dropdowns.

The new first result must identify and state the most meaningful downstream consequence, establish why it matters, and then open the supporting rabbit holes. It should feel like the front page of a smart NBA publication, backed by inspectable deterministic data.

The governing test is:

> If the user could infer the headline simply by rereading the three selections, it cannot be the hero headline.

## Explicitly approved product changes

The following decisions came directly from the user’s editorial calibration and are approved for this Redraft Lab change. Update the relevant docs so these narrow changes are no longer in conflict with older locked wording.

### 1. Outcome-first declaration

The hero must **give the answer immediately**. Do not open with a broad question, withheld reveal, scene-setting tease, “imagine if,” or “how did we get here?” construction.

Bad shape:

> What if one draft pick changed everything? Six years later, the answer might surprise you.

Correct shape:

> Golden State drafts Tyrese Maxey in 2020—and LeBron James never joins Philadelphia in 2026.

The excitement comes from the declared consequence, not from withholding it.

### 2. Narrow editorial-horizon extension through the 2026 offseason

The existing numerical standings model remains locked through **2024–25**. Do not add 2025–26 win deltas, standings, games, injuries, rotations, title odds, or a sixth simulated season.

However, the **source-backed historical comparison and editorial-consequence layer may now reference dated real events through the 2026 offseason**. This is a narrow extension for historical dependencies, organizational chains, and editorial conclusions. It does not extend the standings simulator.

Keep the two horizons explicit:

- Numerical / standings fallout: 2020–21 through 2024–25.
- Editorial / historical consequence context: 2020 draft through the 2026 offseason.

Add a distinct field or equivalent explicit metadata rather than silently overloading the old `horizon` string.

### 3. Human and organizational impact counts as basketball impact

Production, fit scores, and win deltas are not sufficient. The newsroom layer may use reviewed, time-scoped qualitative evidence about:

- leadership;
- locker-room effect;
- work habits;
- emotional tone;
- relationship-building;
- fan trust;
- organizational identity;
- front-office confidence and willingness to invest;
- whether a player helped an unstable era remain credible;
- recruitment attractiveness;
- rivalries, reputations, and legacy.

Keep sourced characterizations separate from historical facts and from house/editorial inference. Do not turn a sourced quote or characterization into an objective universal trait.

### 4. Bold editorial projections may lead when they pass an evidence gate

The old blanket rule that every speculative consequence is ineligible to lead is too conservative. Replace it with a narrow, inspectable gate.

A bold editorial conclusion such as:

> LeBron never joins Philadelphia in 2026.

may own the hero when:

- the triggering historical removal is certain;
- the intermediate organizational chain has multiple reviewed supports;
- the claim is causally specific rather than generic;
- the result exposes the evidence chain immediately below the declaration;
- alternate certainty remains `Medium` or `Low` under existing product humility;
- the UI distinguishes historical facts, strong inference, and editorial projection.

This does **not** authorize declaring a hypothetical championship, playoff series winner, award result, injury, or exact replacement trade as fact. “Championship chase” or “one final title run” may describe stakes. “They definitely win the 2027 championship” remains prohibited.

### 5. Every changed scenario receives equal investigative effort

Never tell the user that their hypothetical barely matters, is insignificant, or changes roles more than NBA history. The engine may conclude that a rewrite affects incentives, roster philosophy, rebuilding duration, scarcity, or team identity more than championships—but it must still find the strongest supported meaning.

The baseline board is the exception: when picks 1–3 exactly match reality, calmly say reality holds and explain that no alternate consequence is being invented.

### 6. Rank editorial angles, not alternate universes

Every scenario is worth running. Ranking decides which consequence gets the cover.

- **Hero:** the opening thesis.
- **Supporting:** a valuable but secondary rabbit hole.
- **Reject:** obvious, redundant, unsupported, generic, or duplicative copy—not an “unimportant scenario.”

## Editorial doctrine to encode

The new Results Brain should separate three responsibilities:

1. **Ledger:** source-backed historical events, draft facts, transactions, dates, and existing deterministic model outputs.
2. **Newsroom:** causal interpretation, human context, organizational identity, rivalry, irony, league landscape, and editorial prioritization.
3. **Front page:** one declarative hero package, followed by compact supporting rabbit holes and receipts.

The newsroom may argue. It may not silently rewrite the ledger.

### Required impact scan

Candidate discovery should inspect all stored, relevant consequences across these domains:

- immediate drafting-team basketball impact;
- displaced real-world player path;
- erased transaction or asset path;
- player-development environment;
- team culture and organizational identity;
- contender window and conference opening;
- rivalry or recognizable historical moment;
- front-office direction and later roster construction;
- draft, tanking, or archetype-valuation incentives;
- legacy and star-recruitment consequences;
- five- or six-year endpoint.

This is not permission to fabricate an all-30-team simulation. Scan all stored consequence nodes and source-backed relationships. If a team or event is absent from the knowledge pack, do not pretend it was modeled.

### Required story spine

The hero package should normally braid at least three scales through one causal spine:

`2020 trigger → team transformation → erased historical event/organization path → league beneficiary or opening → dated end state`

Do not list five unrelated effects merely to sound comprehensive. One coherent spine beats a laundry list. Other distinct, worthwhile clusters become rabbit holes.

### Temporal significance

Years are editorial evidence. When an important consequence lands two or more seasons after the draft, display dates or a time span prominently.

Examples:

- `2020 DRAFT → 2026 OFFSEASON`
- `SIX YEARS LATER`
- `Golden State drafts Maxey in 2020—and LeBron never joins Philadelphia in 2026.`

Time distance should improve a candidate only when the intermediate chain is supported. Do not reward a remote guess merely for being remote.

### The “no-shit” filter

Strongly penalize or reject hero candidates that only:

- restate the three selections;
- state that the selected player no longer reaches his real team;
- say a team improves because it drafted a better player;
- say the original team is hurt because it loses that player;
- list three direct displacements without synthesis;
- rely on “hindsight” to do all the analytical work;
- use generic “window,” “runway,” “everything changes,” or “the league barely notices” language.

Those facts can appear as receipts or supporting context. They should not be mistaken for discovery.

## First gold vertical slice: Golden State drafts Maxey

Use this exact scenario as the primary implementation and acceptance case:

```json
{
  "selections": [
    {"pick_number": 1, "player_id": "tyrese-haliburton"},
    {"pick_number": 2, "player_id": "tyrese-maxey"},
    {"pick_number": 3, "player_id": "desmond-bane"}
  ]
}
```

The intended hero concept is the Philadelphia organizational chain, not a summary that three later guards moved into the Top 3.

The deterministic output does not have to match this prose byte-for-byte, but it must communicate this conclusion and structure:

### Kicker / time marker

`2020 DRAFT → 2026 OFFSEASON`

### Declarative hero

`Golden State drafts Tyrese Maxey in 2020—and LeBron James never joins Philadelphia in 2026.`

### Impact explanation

Maxey’s removal costs Philadelphia more than an All-NBA-level guard. It removes the energetic, relentless, relationship-building leader who helped stabilize an injury-filled and culturally exhausted Embiid era. Without Maxey becoming Philadelphia’s competitive and emotional foundation, the organization does not develop the same credibility or roster-building direction. The later Jaylen Brown move is less likely to become the same all-in step, and the Maxey–Brown–Embiid roster that made Philadelphia a compelling final destination for LeBron never exists in its historical form.

### Bow

`The Process doesn’t merely lose its best draft steal. It loses the player who kept it alive long enough for LeBron to finish it.`

### Supporting rabbit holes

The hero package should retain compact, nonduplicative supporting paths such as:

- Golden State converts the Wiseman failure into a real Curry-era bridge and eventual successor.
- Golden State’s later response chain changes: its 2021 roster calculus, Klay Thompson’s role/departure context, the need for Jimmy Butler, and the later Kristaps Porziņģis move all become different questions.
- Minnesota drafting Haliburton removes Sacramento’s Haliburton asset and therefore the exact 2022 Haliburton-for-Sabonis trade.
- Charlotte drafting Bane removes the historical path that placed him beside Memphis’s young core.

Do not assert exact replacement trades. Do not say Klay definitely stays, Jimmy definitely goes elsewhere, or Porziņģis definitely lands on a named replacement team. State that those historical decisions no longer arise under the same roster conditions.

### Confidence treatment for this case

The data should expose something equivalent to:

- **Certain historical removal:** Philadelphia never drafts Maxey at No. 21 in this rewrite.
- **Reviewed characterization:** Maxey became a major competitive and cultural foundation for Philadelphia.
- **Strong inference:** Philadelphia’s roster direction and star-attraction context change materially.
- **Editorial projection:** LeBron chooses another destination or retires rather than joining this fundamentally different Philadelphia team.

The hero is allowed to declare the editorial projection. The receipts immediately show how it was earned.

## Source-backed data for the first slice

Add these as reviewed offline sources in the existing source registry, using the repository’s provenance conventions and an accessed date of `2026-08-10`. Runtime and export must remain network-free, and export sanitization must still strip URLs.

### Maxey’s human and organizational effect

- Philadelphia 76ers, “The Maxey Effect: How Tyrese Maxey Found His Voice, and Uses It To Do Good”  
  `https://www.nba.com/sixers/news/tyrese-maxey-earns-first-nba-cares-community-assist-award`
- NBA.com / The Athletic, “Tyrese Maxey has taken over in Philly: ‘He’s the heart and soul of this team’”  
  `https://www.nba.com/news/the-athletic-tyrese-maxey-has-taken-over-in-philly-hes-the-heart-and-soul-of-this-team`
- NBA.com MVP Ladder coverage showing Maxey’s 2025–26 elevation and centrality  
  `https://www.nba.com/news/kia-mvp-ladder-jan-23-2026`

Store paraphrased, scoped characterizations—not long quotations.

### Philadelphia’s 2026 roster sequence

- NBA.com, Jaylen Brown trade to Philadelphia  
  `https://www.nba.com/news/reports-sixers-to-acquire-jaylen-brown-from-celtics`
- NBA.com, why LeBron and the 76ers fit after the Brown move, explicitly discussing Maxey, Brown, and Embiid  
  `https://www.nba.com/news/lebron-james-fit-with-76ers`
- NBA.com, LeBron’s Philadelphia signing  
  `https://www.nba.com/news/lebron-james-free-agency-sixers-2026`
- NBA.com, LeBron’s decision process and alternative destinations  
  `https://www.nba.com/news/lebron-james-fourth-free-agency-decision-philadelphia-sixers`

Historical facts: Brown was traded to Philadelphia; LeBron subsequently joined Philadelphia; Maxey was a core player on that roster. The claim that the sequence fails without Maxey is an editorial counterfactual, not a sourced fact.

### Golden State’s actual rescue chain

- NBA.com, Klay Thompson’s 2024 Dallas sign-and-trade  
  `https://www.nba.com/news/klay-thompson-2024-free-agency`
- NBA.com Golden State roster/history showing Jimmy Butler’s 2025 arrival and Kristaps Porziņģis’s 2026 arrival  
  `https://www.nba.com/stats/team/1610612744`
- NBA.com, Golden State’s 2021 draft profile and Kuminga/Moody selections  
  `https://www.nba.com/draft/2021/team-profiles/golden-state-warriors`
- NBA.com, Bob Myers’s 2023 departure  
  `https://www.nba.com/news/bob-myers-step-down-warriors-gm`

Use disciplined certainty:

- Maxey changes Golden State’s later roster calculus: strong inference.
- Klay/Dallas, Jimmy, Porziņģis, and the 2021 selection strategy become altered questions: modeled/editorial branches.
- “Bob Myers definitely stays” is too weakly supported. His actual departure included workload, family, contract, and personal factors. Keep it as a low-confidence optional branch or omit it from the first implementation.

## Data-layer implementation

Preserve the charter’s separation of facts, sourced characterization, model output, and editorial judgment.

Implement the smallest data extension that cleanly supports the first slice. A recommended shape is a new reviewed static file such as:

`data/players/2020/editorial-context.json`

It should hold time-scoped records similar to:

```json
{
  "model_version": "editorial_context_v1",
  "records": [
    {
      "context_id": "maxey-sixers-organizational-identity-2025",
      "subject_type": "player",
      "subject_id": "tyrese-maxey",
      "teams": ["philadelphia-76ers"],
      "start_season": "2020-21",
      "end_season": "2025-26",
      "impact_domains": [
        "leadership",
        "locker_room",
        "organizational_identity",
        "relationship_building"
      ],
      "characterization": "Paraphrased, reviewed summary.",
      "input_kind": "sourced_characterization",
      "review_status": "reviewed",
      "confidence": "Medium",
      "source_ids": ["..."]
    }
  ]
}
```

If the existing pack conventions strongly favor another file or shape, use the smallest compatible alternative and document the reason. Do not bury qualitative evidence inside `impact-model.json`, convert it into unexplained numeric scores, or mix it into source-backed draft identity fields.

Extend `DataPack` and `load_data_pack()` to index the records by player/team/domain. Add focused tests for loading, provenance, and missing-data fallback.

Extend `historical-ripples.json` or add a narrowly named companion event-chain file for the dated 2020→2026 Philadelphia sequence. Each chain/node should expose:

- stable ID;
- year or season;
- teams and players;
- claim text;
- impact domain;
- certainty tier;
- source IDs when factual or characterized;
- required prior condition;
- whether it may lead;
- whether it is a fact, sourced characterization, strong inference, or editorial projection.

Do not encode one giant canned paragraph as data. Store reusable facts, characterizations, dated nodes, and causal relationships; let deterministic Python assemble the hero package.

## Results Brain model changes

Upgrade the lead-story layer deliberately—prefer `lead_story_v2` or another explicit version marker if payload behavior materially changes.

### Candidate generation

Keep all existing candidate classes and add only the minimum necessary concepts, likely including:

- `organizational_identity_chain`
- `dated_editorial_projection`
- `league_incentive_shift` for quiet/complementary-player boards

Generate the Maxey→Philadelphia→Brown/LeBron candidate whenever Maxey is consumed by the rewritten Top 3 and therefore cannot follow his real Philadelphia draft path.

The drafting team and pick number must be dynamic. If Minnesota takes Maxey, say Minnesota. If Golden State takes him, say Golden State. If Charlotte takes him, say Charlotte. Never hardcode Golden State into every Maxey case.

### Explainable scoring

Preserve current dimensions and add inspectable signals rather than hiding a magic priority override. Useful additions:

- `temporal_distance`: supported distance from 2020 to the endpoint;
- `causal_depth`: number and quality of linked steps;
- `organizational_identity`: human/cultural/front-office consequence;
- `league_reach`: distinct stored teams/conferences materially touched;
- `historical_specificity`: named events, people, teams, and dates;
- `editorial_boldness`: meaningful conclusion beyond the visible controls;
- `causal_support`: strength and count of receipts;
- `obviousness`: penalty for selection restatement and immediate-displacement-only copy.

Do not let temporal distance or team count automatically win. A six-year unsupported guess must lose to a shorter, well-supported consequence.

### Replace blanket text bans with claim-aware guardrails

The current `SPECULATIVE_LEAD_BANS` is too blunt because words such as “Finals,” “ring,” or “championship” may describe a real historical event or the stakes of a chase. Replace blanket regex exclusion with structured rules:

- A real, sourced Finals appearance can be named as erased history.
- A championship chase can be named as stakes.
- A hypothetical championship winner cannot be asserted as fact.
- A ring-count legacy question can be a supporting editorial implication.
- Exact alternate title/series/award outcomes remain non-lead-eligible.

### Whole-board cascades

Do not delete the existing whole-board cascade work. Improve its relationship to deeper single-spine stories.

For the gold Maxey/Haliburton/Bane scenario, the Maxey→Philadelphia→2026 LeBron chain should beat a generic “three picks erase…” cascade because it is more temporally distant, organizationally meaningful, specific, and surprising. The whole-board cascade should remain available as supporting context or a rabbit hole.

Do not solve this with an arbitrary one-off candidate ID override. Use transparent scoring dimensions and gold labels.

### Low-impact changed boards

Remove or demote user-belittling outputs such as:

- “The board changes, the standings barely do.”
- “The rewrite changes roles more than NBA history.”
- “No meaningful downstream ripple.”
- Any sentence implying the user’s work or question was insignificant.

When direct star/title impact is modest, search for the strongest supported structural consequence. For a board such as:

```json
{
  "selections": [
    {"pick_number": 1, "player_id": "onyeka-okongwu"},
    {"pick_number": 2, "player_id": "devin-vassell"},
    {"pick_number": 3, "player_id": "deni-avdija"}
  ]
}
```

the preferred direction is not “nothing much happens.” It is a careful editorial argument about three lottery teams choosing defense, shooting, and complementary value without securing a primary offensive engine—potentially extending rebuilds and changing how executives perceive tanking, ceiling, and the scarcity of creation. Keep this labeled as an editorial projection and show the roster/archetype receipts that support it.

### Baseline behavior

The unchanged Edwards/Wiseman/Ball board remains calm. Do not invent alternate fallout. “Reality holds” is acceptable. Supporting copy may state that the report is preserving and recapping the historical fork rather than simulating a nonexistent change.

## Hero-package payload

Add a compact structured hero package owned by Python. JavaScript must render it, not compose it.

A recommended shape under `league_fallout.lead_story.lead` is:

```txt
hero_package
  kicker: string
  declaration: string
  impact_summary: string
  closing_bow: string|null
  time_span:
    start_year: integer
    end_year: integer
    label: string
  impact_domains: string[]
  causal_receipts: Receipt[]             # max 4
    year, label, text
    tier: fact|sourced_characterization|strong_inference|editorial_projection
    source_ids: string[]
  rabbit_holes: RabbitHole[]             # max 3; distinct causal clusters
    title, summary, years[], teams[], players[]
    certainty, impact_domain, candidate_id
  confidence: Medium|Low
```

Keep `headline` and `summary` populated for compatibility. `headline` should normally mirror the declarative hero. `summary` should remain useful to older renderers.

Keep payloads compact because all 2,730 reports ship in the offline cache. Reuse existing cache interning/compression behavior and avoid embedding entire source records in every scenario.

### Rabbit-hole selection

Choose supporting rabbit holes from distinct causal clusters, not merely candidates ranked two through four. Prefer breadth across impact domains:

- one drafting-team/team-building branch;
- one erased-history/rivalry/transaction branch;
- one league/conference/legacy branch.

Avoid repeating the hero in three phrasings. Maximum three.

## Renderer and top-bucket UX

The first results bucket is the main product change.

### Required reading order

1. Dated kicker/time span.
2. Declarative consequence headline.
3. Impact explanation, including human/organizational meaning when relevant.
4. Closing bow when one is earned.
5. Compact causal receipts or confidence treatment.
6. Supporting rabbit holes.
7. Existing numbers, rewrite board, timeline, team fallout, and deep details.

The user should understand the conclusion immediately and then choose how far down the rabbit hole to go.

### `renderDossierHeader`

Refactor it to render the Python-owned `hero_package`, with graceful fallback for old cached reports. Do not generate new analytical prose in JavaScript.

The hero must not:

- ask a rhetorical question;
- begin with generic throat-clearing;
- hide the player/team/year consequence;
- make the user read the rewrite board before learning the verdict;
- reduce Maxey to points/wins while omitting his organizational effect.

### “Most Fascinating Scenario” duplication

Preserve the **Interesting Scenarios** landing accordion, its cards, and all card-click behavior.

On the results page, do not place a second generic “Most Fascinating Scenario” card immediately after a strong hero if it competes with or repeats the hero. Either:

- integrate the matching landscape insight as one supporting rabbit hole when nonduplicative; or
- move/suppress that results-page card while preserving the underlying landscape data and landing functionality.

Do not delete Scenario Landscape merely to solve a presentation problem.

### Visual treatment

Stay inside the current visual system. This is not a broad redesign.

Add only what the hero package needs:

- a clear time-span/kicker treatment;
- readable declarative headline;
- slightly richer impact paragraph;
- an optional closing-bow line;
- compact receipt tiers;
- up to three rabbit-hole cards/rows.

Maintain mobile scanability, sticky nav behavior, accessible HTML, and local/export parity.

## Required gold cases and tests

Add explicit editorial calibration labels and automated tests for these cases.

### Gold A — Maxey / Philadelphia / LeBron

`p1=tyrese-haliburton|p2=tyrese-maxey|p3=desmond-bane`

Requirements:

- Maxey/Philadelphia/LeBron chain wins the hero.
- Declaration contains `2020` and `2026`.
- Declaration names the actual counterfactual drafting team (`Golden State` or `Warriors`).
- Declaration is a statement, not a question.
- Hero explanation includes human/organizational impact, not only production.
- Receipts contain multiple tiers.
- Whole-board cascade remains represented but does not beat the deeper hero.
- Rabbit holes include at least one non-Philadelphia consequence without duplicating the hero.

### Gold B — Haliburton at Golden State

Edwards remains No. 1, Golden State takes Haliburton No. 2, LaMelo remains No. 3.

Requirements:

- The exact Haliburton-for-Sabonis trade erasure remains central.
- The explanation extends beyond “Haliburton never reaches Sacramento/Indiana.”
- Supporting context may connect Golden State’s succession plan and the later Indiana/Eastern landscape, provided the stored facts support it.
- Do not invent a replacement Sacramento–Indiana trade.

### Gold C — Bane and the Warriors–Grizzlies rivalry

Use at least one scenario where Bane is pulled away from Memphis and Golden State’s path is also materially improved.

Requirements:

- A recognizable rivalry/history candidate exists.
- It explains why removing Bane changes the competitive personality of that matchup, not merely Memphis’s spacing statistic.
- If it leads, widen the ending to the contender landscape so it does not feel like isolated trivia.

### Gold D — Complementary-player Top 3

Okongwu / Vassell / Avdija at picks 1–3.

Requirements:

- No belittling or “barely matters” language.
- Hero identifies a supported structural consequence: continued search for primary creation, longer rebuild pressure, or draft/tanking-value skepticism.
- Editorial projection is labeled and causally supported by archetype/team-environment data.
- No invented exact contract or transaction.

### Gold E — Baseline

Edwards / Wiseman / LaMelo in their real slots.

Requirements:

- No alternate fallout is invented.
- Calm baseline result.
- No “wow” theater for a nonexistent change.

### Outcome-first lint/tests

Add deterministic tests asserting that a material hero declaration:

- does not end in `?`;
- does not begin with `What if`, `Imagine`, `Could`, `How`, or generic “This Top 3…” when a more specific dated consequence exists;
- includes at least one named team/player/event beyond a bare selection list;
- includes years when `time_span.end_year - time_span.start_year >= 2`;
- does not use banned insignificance phrases;
- does not claim exact alternate championships/series/awards as fact.

Update existing tests rather than deleting valuable guardrails. If an old assertion conflicts with the approved editorial direction, replace it with a more precise assertion and document why.

## Likely files in scope

Inspect first; then keep edits concentrated in the smallest necessary set:

- `.cursor/rules/nba-project.mdc` only if its locked summary needs the approved horizon clarification
- `README.md`
- `docs/handoff-product-state.md`
- `docs/mvp-decisions.md`
- `docs/analysis-rules.md`
- `docs/report-schema.md`
- `design/product-voice.md`
- `data/sources/verification-notes.json`
- `data/players/2020/historical-ripples.json`
- new reviewed editorial-context data file if warranted
- `logic/redraft2020/data_pack.py`
- `logic/redraft2020/lead_story.py`
- `logic/redraft2020/league_fallout.py`
- `logic/redraft2020/report_schema.py`
- possibly `logic/redraft2020/mock_report.py`
- focused tests under `logic/tests/`
- `tools/calibrate_lead_story.py`
- `app/static/app.js`
- `app/static/app.css`
- generated cache/landscape/export files only through the existing builders

Do not hand-edit anything under `data/generated/`, `dist/`, the exported HTML, or the release ZIP.

## Explicit non-goals

Do not expand this task into:

- a live LLM runtime;
- live APIs;
- a generic NBA knowledge platform;
- other draft years;
- picks 4–14 editing;
- a full draft cascade assigning displaced players to new destinations;
- a trade or salary-cap simulator;
- 2025–26 standings or win-delta simulation;
- injuries, rotations, box scores, games, or possession modeling;
- title odds or fake probabilities;
- an all-30-team numeric dashboard;
- a broad visual redesign;
- accounts, sharing, or multiplayer;
- a rewrite of the existing deterministic engine.

## Implementation sequence

Use a conservative vertical-slice approach.

### Phase 0 — Audit and baseline

1. Confirm branch and clean state.
2. Read required docs/code.
3. Run focused current tests for lead story/cascade if safe.
4. Generate or inspect the current output for the Maxey/Haliburton/Bane gold scenario.
5. Record the before headline, summary, selected candidate, and top candidates.

### Phase 1 — Document the approved change

Update the governing docs to distinguish the 2024–25 numerical horizon from the 2026 editorial consequence horizon and to define outcome-first hero packages. Do not loosen unrelated MVP constraints.

### Phase 2 — Source-backed Maxey vertical slice

Add reviewed sources, time-scoped human/organizational context, and the dated Philadelphia 2026 chain. Extend `DataPack` with tests.

### Phase 3 — Lead Story v2

Generate and score the dated organizational candidate, add obviousness/temporal/organizational support, assemble the hero package and rabbit holes, and preserve compatibility.

### Phase 4 — UI hero

Render the new package in the Quick Verdict bucket. Integrate or suppress redundant results-page landscape treatment. Preserve the rest of the results page and landing behavior.

### Phase 5 — Calibration and edge cases

Add gold labels/tests for Haliburton, Bane rivalry, complementary-player board, and baseline. Fix general rules rather than scenario-specific overrides.

### Phase 6 — Rebuild and verify

Because report payload/data changes will stale the cache, use the existing builders. Run at minimum:

```bash
python3 -m unittest discover -s logic/tests
python3 tools/build_scenario_cache.py
python3 tools/build_scenario_landscape.py
python3 app/export/build_demo_html.py
python3 tools/audit_export.py
python3 tools/quality_gate.py
```

If the repository’s documented build sequence differs after inspection, follow the current scripts and explain the deviation.

Verify:

- local app and offline export render the same hero package;
- all 2,730 scenarios remain available;
- cache freshness passes;
- landscape freshness passes;
- export contains no network calls or source URLs;
- generated artifacts are produced by builders only;
- payload growth remains reasonable;
- existing Interesting Scenarios behavior still works;
- mobile layout remains readable;
- no existing unrelated changes were overwritten.

## Final handoff requirements

When finished, report:

1. The before and after output for the gold Maxey scenario.
2. The exact hero, impact summary, closing bow, receipts, and rabbit holes.
3. What data/schema/model/UI files changed.
4. Which old lock was narrowly reopened and how the docs now express it.
5. Tests and quality-gate results.
6. Generated artifacts rebuilt.
7. Any assumptions or deviations.
8. Known limitations, especially causal claims that remain editorial projections.
9. Recommended next calibration batch.

Do not stop after producing a plan. Implement the bounded vertical slice, run the checks, and return the evidence-backed handoff. If a genuinely product-level ambiguity remains that is not resolved above, stop before making that decision and ask the user. Do not silently choose new basketball truth, taxonomy, or source policy.
