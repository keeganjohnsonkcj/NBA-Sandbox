# Assumption layer

Implementation: `logic/redraft2020/assumptions.py`.

## Locked values attached to every diff

| Rule | Value |
|------|--------|
| Dossier horizon | Through end of 2022–23 NBA season |
| Fallout horizon | Five seasons 2020–21 … 2024–25 (default 2024–25) |
| Movement | Stay with drafting team; **no exceptions** |
| Order | Fixed 2020 slots |
| Pool | Curated 15 only for picks 1–3 |
| Cap / trades | Not modeled |
| Engine | Deterministic draft diff + heuristic win-delta overlay — not a simulation engine |
| LLM | None — deterministic mock report only |

Source of truth: `docs/mvp-decisions.md`.
