# PRD — Redraft Lab: 2020 (MVP)

**Status:** MVP decisions locked  
**Umbrella (internal):** NBA Sandbox — long-term platform vision  
**First branch / UI title:** **Redraft Lab: 2020**  
**Scope:** 2020 NBA Draft — Top 3 Rewrite only  

Canonical locks: `docs/mvp-decisions.md` · Report shape: `docs/report-schema.md`

**Relationship:** Redraft Lab: 2020 is the first shippable branch *inside* NBA Sandbox—not a separate product. Architecture and folders stay focused on this branch. No multi-lab platform infrastructure and no other labs in build scope.

## Problem

Fans constantly ask “what if this pick went differently?” but answers are hot takes or black-box sims with no clear boundary between history and invention.

## Target user

Basketball-literate fans who want a constrained Top 3 rewrite and a readable alternate-timeline dossier—not a season-long fantasy league or franchise simulator.

---

## 1. MVP (locked)

| Lock | Detail |
|------|--------|
| Umbrella | NBA Sandbox (internal vision; not a second app) |
| UI title / first branch | Redraft Lab: 2020 |
| Lab / year / mode | Redraft Lab · 2020 · Top 3 only |
| Order | Fixed — team slots do not change |
| Editable picks | 1–3 |
| Read-only context | Picks 4–14 (real 2020 outcomes) |
| Player pool | 15 curated names (see `docs/mvp-decisions.md`) |
| Horizon | Dossier through 2022–23; **five-year fallout through 2024–25** |
| Movement | Stay-with-drafter; **no exceptions** |
| Data | Static local pack in app/export; offline sources may include BR / NBA.com/stats / RealGM / Wikipedia; **no live APIs** |
| Report | Schema-validated deterministic mock → **2025 League Fallout Dashboard** |
| Model | Directional heuristic overlay — not a true season simulator |
| Franchise Impact | Prose blurbs for ≤3 affected teams inside the report |

### MVP user stories

1. I open **Redraft Lab: 2020** and see the Top 3 editor prefilled with reality, plus read-only picks 4–14.
2. I reassign picks 1–3 using only the curated 15-player board (no duplicates).
3. I run fallout and see a deterministic “what changed” diff vs real Top 3.
4. I read the **2025 League Fallout Dashboard** (standings through 2024–25) with labeled heuristic layers.
5. I see Franchise Impact prose for at most the teams affected by picks 1–3.

### MVP core flow

```txt
Landing (Redraft Lab: 2020)
  → Edit picks 1–3 (curated board); view 4–14 read-only
  → Run 2025 Fallout
  → 2025 League Fallout Dashboard (schema-validated report)
```

### MVP must-haves

- [x] Static 2020 data pack (picks 1–14 reality, curated board, light team context for Top 3 holders)
- [x] Top 3 board editor + read-only 4–14
- [x] Deterministic draft diff
- [x] Visible assumption manifesto (horizon + stay-with-drafter, no exceptions)
- [x] Schema-validated deterministic mock report (`docs/report-schema.md`) — no LLM
- [x] 2025 League Fallout Dashboard (heuristic win-delta standings)
- [x] Franchise Impact prose ≤3 teams
- [x] Confidence enum + appendix buckets

### MVP analysis model (not a simulation engine)

| Piece | Role |
|-------|------|
| Scenario builder | Captures Top 3 rewrite against curated board |
| Deterministic draft diff | Code-computed changes vs real Top 3 |
| Static local data pack | Local JSON facts + hand-authored knowledge (`verified=false`) |
| Transparent assumption layer | Locked manifesto |
| Report generator | Deterministic mock → **validate against schema** → fallout dashboard |

---

## 2. Fast follow (after MVP ships)

- Lottery Rewrite (picks 1–14 editable; still fixed order)
- Side-by-side real vs alternate view
- Report polish from MVP learnings

---

## 3. Later roadmap

- Additional draft years (still Redraft Lab family) · sharing/export  
- **More labs under the NBA Sandbox umbrella** — docs only until Redraft Lab: 2020 ships  
- Community/monetization only after fit  

See `docs/roadmap.md` and `docs/future-ideas.md`.

---

## 4. Explicit non-goals

- Lottery in MVP · other years · **other labs / multi-lab platform shell** · accounts · sharing · multiplayer · trades UI  
- Salary-cap engine · full season simulation · live APIs · LLM calls  
- Numeric franchise scorecards · all-30 dashboards · prediction/gambling framing  
- Stay-with-drafter exceptions · undrafted / off-board players · prompt-only report formatting  
- Other draft years · accounts · trades / cap UI  

---

## Success metrics (lightweight)

- Solo builder can demo rewrite → schema-valid fallout dashboard  
- Users understand the deterministic diff without confusion  
- Qualitative: “I can tell fact from speculation” / “this is directional, not a sim”  

## Open questions

**Product decisions for MVP are locked** (`docs/mvp-decisions.md`).

Remaining are **implementation / verification choices**, not product blockers:

1. Hand-verification pass for knowledge-layer rows still marked `verified=false`  
2. Which scaffolded knowledge fields become central UI drivers next  
3. Exact team_id / player_id conventions already in use — keep stable when extending pack files
