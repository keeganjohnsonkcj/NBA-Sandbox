# MVP decisions (locked)

**Status:** Locked — ready to guide implementation planning

| | |
|--|--|
| **Umbrella (internal)** | **NBA Sandbox** — long-term platform vision / codename |
| **First branch (UI + build focus)** | **Redraft Lab: 2020** — first shippable MVP inside that umbrella |

Redraft Lab: 2020 is **not** a separate project. Do not build other labs or a generic multi-lab platform shell yet.

This file is the source of truth for locked MVP decisions. Other docs should match it.

---

## 1. Curated selectable player board

Only these players may be assigned to picks **1–3**:

1. Anthony Edwards  
2. James Wiseman  
3. LaMelo Ball  
4. Patrick Williams  
5. Isaac Okoro  
6. Onyeka Okongwu  
7. Killian Hayes  
8. Obi Toppin  
9. Deni Avdija  
10. Devin Vassell  
11. Tyrese Haliburton  
12. Aaron Nesmith  
13. Cole Anthony  
14. Tyrese Maxey  
15. Desmond Bane  

No undrafted players, no other draft years, no names outside this list.

---

## 2. Timeline horizon

Three locked horizons (numerical vs editorial stay distinct):

| Layer | Horizon |
|-------|---------|
| Core dossier / stay-with-drafter prose | Through end of **2022–23** |
| Standings / **2025 League Fallout Dashboard** | Five seasons **2020–21 … 2024–25** (default view **2024–25**) |
| Editorial / historical consequence context (Results Brain v2) | **2020 draft through the 2026 offseason** |

The fallout layer is a **directional heuristic overlay** (win deltas + re-sort), not a true season simulator. Do not invent possession- or game-level certainty.

**Narrow reopen (Results Brain v2):** source-backed historical comparison and editorial-consequence prose may reference dated real events through the **2026 offseason**. This does **not** extend standings, win deltas, games, injuries, rotations, title odds, or a sixth simulated season. Keep `horizon` (standings/dossier) and `editorial_consequence_horizon` as separate metadata.

---

## 3. Stay-with-drafter assumption

**No exceptions in MVP.**

Any player placed on a team via the Top 3 rewrite is assumed to **remain with that drafting team** through the standings fallout horizon (**2024–25**).

Real-world post-draft trades are **not** imported into the alternate timeline.

---

## 4. Picks 4+ UI

- **Editable:** picks 1–3 only  
- **Read-only historical context:** picks **4–14** (real 2020 outcomes)  
- Picks 15+ are not required in the MVP editor UI  

---

## 5. Naming / surface

- **Product UI (first branch):** `Redraft Lab: 2020`  
- **Internal umbrella / codename:** `NBA Sandbox` (long-term vision; not the UI title; not a second app)  

---

## 6. Report enforcement

Use a **structured report schema from day one** (`docs/report-schema.md`).

- Do **not** rely on prompt-only formatting.
- `what_changed.changes` = **changed picks only** (no 4–14 in report payload).
- Unchanged Top 3 → valid report with `material_change: false` and calm “No material draft change” copy.
- Confidence is **Medium | Low only** (never High) for MVP humility.
- Generator is **`deterministic_mock_v1`** — **no LLM calls** in the runtime app or export.
- No `section_labels` on the report object (UI concern later).

---

## 7. Data verification

- **Static local** data pack under `data/` (runtime app and export read these files only)
- Allowed reference sources for building/checking the pack offline: Basketball Reference, NBA.com/stats, RealGM, Wikipedia
- The app **must not** call live APIs at runtime — only local checked files
- Optional collectors (`nba_api`, `sportsipy`) may live under `tools/collectors/` only; they never run inside app/export
- Knowledge-layer model inputs are hand-authored and currently carry **`verified=false`**; some fields are scaffolded but not yet central UI drivers

---

## Locked assumption manifesto (MVP)

| Rule | Value |
|------|--------|
| Umbrella | NBA Sandbox (internal vision only for now) |
| Lab / year / mode | Redraft Lab · 2020 · Top 3 Rewrite (first branch) |
| Draft order | Fixed to real 2020 slots |
| Editable picks | 1–3 |
| Player pool | Curated board above (15 names) |
| Context picks | 4–14 read-only reality |
| Horizon | Dossier through 2022–23; five-year fallout through 2024–25; editorial consequence context through 2026 offseason (no 2025–26 standings math) |
| Movement | Stay with drafting team; **zero exceptions** |
| Cap / trades UI | Not modeled |
| Analysis stack | Scenario → diff → assumptions → deterministic mock report + heuristic fallout |

## Source Verification and Model Assumptions

Baseline facts can be source-backed inside this MVP: real 2020 draft picks, team names/conferences, and the 2024-25 standings baseline. Player archetype tags, player profiles, team-fit blurbs, impact-model scores, win-delta estimates, and every alternate-timeline effect remain internal model assumptions (`verified=false`). The alternate timeline must never be described as source-verified, as a prediction engine, or as a full season simulation.

