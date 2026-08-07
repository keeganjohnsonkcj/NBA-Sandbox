# Wireframes (text-only)

MVP UI title: **Redraft Lab: 2020** (first branch under NBA Sandbox). Locks: `docs/mvp-decisions.md`.  
Directional heuristic fallout — not a season simulator. No live APIs / LLM calls.

---

## 1. Landing

```txt
┌─────────────────────────────────────────────┐
│  Redraft Lab: 2020                          │
│                                             │
│  Top 3 Rewrite                              │
│                                             │
│  Rewrite picks 1–3 from a curated board.    │
│  Draft order stays fixed.                   │
│  Picks 4–14 stay as real history (read-only)│
│  Fallout: directional five-year view        │
│  through 2024–25 (dossier through 2022–23).  │
│                                             │
│  [ Start Top 3 rewrite ]                    │
└─────────────────────────────────────────────┘
```

---

## 2. Draft board editor

```txt
┌─────────────────────────────────────────────┐
│  Redraft Lab: 2020 · Top 3 Rewrite          │
│                                             │
│  EDITABLE                                   │
│  Pick  Team        Player (curated board)   │
│  1     TEAM-A   [ dropdown / search ]       │
│  2     TEAM-B   [ dropdown / search ]       │
│  3     TEAM-C   [ dropdown / search ]       │
│                                             │
│  READ-ONLY CONTEXT (real 2020)              │
│  Pick  Team        Player                   │
│  4     ...         (locked)                 │
│  ...                                        │
│  14    ...         (locked)                 │
│                                             │
│  Validation: curated 15 only; no duplicates │
│                                             │
│  Assumptions (always visible):              │
│  · Fixed draft order                        │
│  · Fallout through 2024–25 (heuristic)      │
│  · Stay with drafting team — no exceptions  │
│  · Static local data · not a prediction     │
│                                             │
│  [ Reset to reality ]  [ Run 2025 Fallout ] │
└─────────────────────────────────────────────┘
```

---

## 3. Report (2025 League Fallout Dashboard)

```txt
┌─────────────────────────────────────────────┐
│  Redraft Lab: 2020 · 2025 League Fallout    │
│  Horizon: fallout through 2024–25            │
│  Confidence: Medium · directional model     │
│                                             │
│  Big headline result                        │
│  Biggest winner / loser / identity          │
│  Compact metric strip                       │
│  East / West standings (season chips)       │
│  Value removed elsewhere (if any)           │
│  Expandable detail / methodology / appendix │
└─────────────────────────────────────────────┘
```
