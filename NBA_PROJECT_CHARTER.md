# NBA Project Charter

## Purpose

This repository serves two layers:

1. **Redraft Lab: 2020** — a protected, working MVP for exploring alternate 2020 Top 3 draft timelines.
2. **A broader NBA knowledge system** — still in discovery; intended to combine trustworthy quantitative data with carefully sourced qualitative basketball judgment.

For the knowledge system, the database and software serve the basketball ideas; the available data model should not dictate the product. Redraft Lab remains governed by its own locked MVP decisions unless those decisions are explicitly reopened.

This charter is the canonical agreement for product thinking, research, data design, and implementation across both layers. Change it deliberately when the product direction changes.

## Two project layers

This repository currently holds two related but distinct layers. Do not collapse them.

1. **Redraft Lab: 2020** is an existing, protected working MVP. Its locked decisions and documentation (for example `docs/mvp-decisions.md`, `docs/PRD.md`, and related Redraft Lab specs) remain authoritative for that product unless they are explicitly reopened.
2. **The broader NBA knowledge system** is a separate but potentially related initiative still in discovery. Do not infer its schema, taxonomy, source policy, database, or architecture from Redraft Lab.

Do not retrofit, migrate, rename, or generalize Redraft Lab for the broader system. Whether Redraft Lab eventually consumes the knowledge system will be a future explicit product decision.

## Division of responsibility ("church and state")

The separation is between kinds of work, not a rigid ban on particular tools.

### Product and reasoning work

Use Codex/ChatGPT or another reasoning partner to:

- clarify the product idea, audience, experience, and success criteria;
- define basketball concepts, controlled vocabularies, qualitative tags, era adjustments, and evaluation rules;
- research sources and distinguish facts, interpretations, and opinions;
- propose schemas and example records before implementation hardens them;
- critique implementation results, identify gaps, and prepare the next bounded handoff.

### Repository execution work

Use Cursor or another repository-aware coding agent to:

- inspect the existing codebase and follow its conventions;
- implement approved schemas, migrations, ingestion, tests, interfaces, and UI;
- run the software and report concrete results;
- surface ambiguities instead of quietly making product or basketball judgments;
- return a concise handoff describing changes, tests, assumptions, and unresolved decisions.

Codex may also inspect, edit, and test repository files when asked. Cursor may suggest product questions. The boundary exists to prevent implementation convenience from silently becoming product truth.

## Non-negotiable data principles

- Preserve provenance: important facts and qualitative claims should be traceable to a source, author, and retrieval or observation date where practical.
- Separate raw/source data, normalized canonical data, and derived/editorial judgments.
- Do not store multi-valued concepts as comma-separated text when they need to be searched, filtered, weighted, or revised independently.
- Do not reduce every qualitative observation to a fixed tag. Support controlled tags plus notes, evidence, confidence, time/era scope, and attribution.
- Treat player abilities and reputations as time-dependent. A career phase or season context may matter more than a single career-wide label.
- Treat team identity as time-dependent across ownership, front office, coaching, roster, competitive, and cultural eras.
- Distinguish fact, metric, model output, sourced characterization, and house/editorial judgment.
- Keep nicknames, aliases, franchises, relocations, and historical team identities explicit rather than overwriting history.
- Do not scrape or automate a source until its access method, terms, stability, and attribution requirements have been reviewed.
- Prefer reversible migrations, small vertical slices, fixtures, and tests over a large speculative build.

## Decision sequence

Before a database build begins, agree on:

1. The first user and the first valuable experience.
2. The questions the system must answer.
3. A small set of example players, teams, and eras that expose edge cases.
4. The qualitative vocabulary and how disputed or uncertain judgments are represented.
5. Source hierarchy, provenance rules, and refresh expectations.
6. The minimum schema needed for the first vertical slice.
7. Acceptance criteria for the implementation.

Cross-era simulators and matchup engines come later. Their criteria, uncertainty, era translation, and explanation mechanism must be designed and challenged before implementation.

## Handoff contract

Every reasoning-to-implementation handoff should contain:

- objective and user value;
- relevant approved decisions and examples;
- files or system areas in scope;
- explicit non-goals;
- constraints and invariants;
- acceptance criteria and tests;
- open questions Cursor must not decide silently.

Every implementation-to-reasoning handoff should contain:

- what changed and where;
- tests or checks run and their results;
- assumptions made;
- deviations from the prompt;
- unresolved questions and recommended next step.

## Current status

- **Redraft Lab: 2020:** Existing protected MVP with locked product decisions. Treat those locks as authoritative for Redraft Lab work unless explicitly reopened.
- **Broader NBA knowledge system:** Still in discovery. Do not assume the player/team schema, data sources, taxonomy, database engine, ingestion method, or UI architecture has been approved merely because it appears in an example or in Redraft Lab artifacts.
