# Draft diff

Implementation: `logic/redraft2020/draft_diff.py`.

## Responsibilities (MVP)

- Deterministic comparison of alternate Top 3 vs real 2020 Top 3
- Emit `what_changed`, teams affected, players moved, players lost by original teams
- Snapshot read-only picks 4–14 as unchanged facts
- Never use an LLM

## Non-responsibilities

Narrative writing · franchise scoring · season simulation
