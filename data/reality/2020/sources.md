# Reality sources — 2020

## File

- `actual-draft.json` — real outcomes for picks **1–14** (fact layer for diffs and read-only UI context).

## Policy

- Static, hand-verified local data only — **no live APIs** at runtime
- Reference sources used while building/checking the pack:
  - https://www.basketball-reference.com/draft/NBA_2020.html
  - https://www.nba.com/news/2020-nba-draft-results-picks-1-60
  - https://www.nba.com/draft/2020
  - https://basketball.realgm.com/nba/draft/past_drafts/2020
  - https://en.wikipedia.org/wiki/2020_NBA_draft (low-stakes cross-check only)
- Every pick **1–14** row currently has `verified: true` with concrete source notes
- Registry: `data/sources/verification-notes.json` (`input_kind: source_backed_fact`)

## What is verified here

- Historical pick number → drafting team → player identity for picks 1–14
- Pick 14: Boston selected Aaron Nesmith (Memphis conveyance)

## What is not verified here

- Alternate-timeline claims
- Win deltas, fit judgments, displacement value tiers, or any fallout estimate
- Those remain **internal model assumptions** elsewhere in the pack

## Status after Knowledge Layer Pass v1 (2026-08-04)

- [x] Hand-verify all 14 pick → team → player rows
- [x] Fill concrete source citations per row
- [x] Confirm pick 14 conveyance wording (Boston via Memphis)
- [x] Draft-night trades after the pick announcement stay out of alternate timelines (MVP default)

## Last updated

- Pack assembled: 2026-07-29
- Baseline fact sign-off / Knowledge Layer Pass v1: 2026-08-04
