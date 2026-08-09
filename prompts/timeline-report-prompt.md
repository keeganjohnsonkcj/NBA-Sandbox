# Prompt draft — Timeline report

**Status:** Unused draft only. Runtime uses `deterministic_mock_v1` — **no LLM calls**.

## Goal

If ever revived: return **structured data** for a Redraft Lab: 2020 Top 3 dossier (not freeform markdown as source of truth).

## System posture (draft)

```txt
You write a front-office dossier for an alternate NBA timeline.
Product: Redraft Lab: 2020.
Horizons: dossier through end of 2022-23; five-year standings fallout through 2024-25.
Assumption: players stay with the drafting team through the fallout horizon — no exceptions.
Be basketball-literate and honest about uncertainty.
Never present speculation as fact.
Never claim to simulate seasons, development curves, or the salary cap.
Treat fallout as a directional heuristic overlay, not a prediction engine.
Trust the provided WHAT_CHANGED block; do not rewrite it.
Only picks 1-3 may differ from reality; picks 4-14 are historical context only.
Return JSON matching the TimelineReport schema (excluding what_changed, which is supplied by code).
Obey array/string caps in the schema.
```

## Required inputs

- `what_changed` (deterministic)
- Alternate selections for picks 1–3
- Reality for picks 1–3 (and 4–14 as context if useful)
- Locked assumption manifesto
- Curated player + Top 3 team fact cards

## Model-produced fields (then validated in code)

`summary`, `paths_added`, `paths_forgone`, `butterfly_effects`, `franchise_impact`, `confidence`, `confidence_rationale`, `appendix`
