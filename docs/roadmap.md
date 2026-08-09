# Roadmap

**Umbrella (internal):** NBA Sandbox — long-term platform vision  
**First branch / UI:** Redraft Lab: 2020  
**Constraint:** This branch must be solo-builder shippable in weeks, not months.

Lanes: **MVP → Fast follow → Later → Explicit non-goals.**  
Locks: `docs/mvp-decisions.md` · Schema: `docs/report-schema.md`

**Discipline:** Build only Redraft Lab: 2020 for now. Do not implement generic multi-lab platform infrastructure. Other labs stay documented here / in `docs/future-ideas.md` until this branch ships.

---

## Phase 0: Product foundation

- [x] Folder skeleton (scoped to Redraft Lab: 2020 under NBA Sandbox umbrella)
- [x] Lock MVP direction (Top 3 only; no fake-precise full-season sim engine)
- [x] Clarify umbrella vs first-branch relationship
- [x] Lock curated board, horizon, stay-with-drafter, UI context, title, schema policy, data verification
- [x] Align wireframes / voice / prompts to locked decisions
- [x] Assemble static data pack (draft JSON; knowledge inputs still `verified=false`)
- [x] **Knowledge Layer Pass v1** — source-backed baseline facts reviewed; model assumptions explicitly labeled (`data/sources/verification-notes.json`)
- [ ] Optional later: deepen per-field citations on interpretive prose without relabeling model scores as facts
- [x] Implement scenario → deterministic draft diff loop
- [x] Implement schema-valid report generator (deterministic mock; **no LLM**)
- [x] Lock report payload rules (changed picks only; no material-change calm path; confidence ≤ Medium; no section_labels)
- [x] Minimal local UI + 2025 League Fallout Dashboard (`app/server.py`)
- [x] Offline standalone export + `tools/audit_export.py`
- [x] **Scenario Engine v2** — precomputed cache of all 2,730 Top 3 scenarios
      (`logic/redraft2020/scenario_cache.py`, `tools/build_scenario_cache.py`); the export reads
      that cache, so Python is the single owner of the model and `demo-engine.js` no longer
      mirrors win-delta / fit / displacement / fallout math in JavaScript
- [x] **Scenario Landscape v1** — compact insight cards ranked from the scenario cache
      (`logic/redraft2020/scenario_landscape.py`, `tools/build_scenario_landscape.py`); no new model
- [x] Local release quality gate (`tools/quality_gate.py`)
- [ ] Optional later: swap mock generator for constrained LLM — **not required for MVP**; app must keep working without it
- [ ] Promote scaffolded knowledge fields that are not yet central UI drivers (e.g. `why_this_mattered`, contract/league-value labels)

---

## MVP — Phase 1: Redraft Lab: 2020 (Top 3)

- [x] Static local data pack (picks 1–14 reality, curated 15, team context, standings, knowledge layer)
- [x] Scenario builder (edit 1–3; show 4–14 read-only)
- [x] Deterministic draft diff
- [x] Transparent assumption layer (dossier 2022–23; fallout through 2024–25; no movement exceptions)
- [x] Report generator with **schema validation** (deterministic mock)
- [x] Directional heuristic five-year fallout dashboard
- [x] Franchise Impact prose ≤3 teams
- [x] Confidence enum + appendix buckets
- [x] Knowledge-layer honesty pass (facts vs assumptions labeled; model rows stay `verified=false`)
- [x] **Results Page Format Pass v1** — dossier hierarchy (rewrite → fallout → conference board → ripple → trust)
- [x] **Mobile Dossier Scan Pass v1** — sticky section jump nav + anchors; light mobile scan polish (no model math)
- [x] **Basketball Brain v1** — archetypes + team environments + deterministic fit explanations (no new win math)
- [x] **Ripple Effects / Value Removed v2** — sharper displacement copy + structured ripple cards (no win-math change)
- [x] **Reality vs Rewrite Board v1** — side-by-side Top 3 comparison with movement cues (no cascade)
- [x] **Dossier Polish v1** — scan density + trust-copy trim (honesty without echo; no model math)
- [x] **Simplify Results v1** — main story (rewrite → verdict → 5-year timeline → teams → why) vs deep details (board / ripple / trust); plausible simulated-timeline framing; no model math
- [x] **Demo Hook Pass v1** — famous forks + year-by-year timeline prose (no model math)
- [x] **Interesting Scenarios accordion** — collapsed Famous forks + landscape cards; picks 1–3 stay primary; Most Fascinating Scenario in results (presentation only)

**MVP excludes:** Lottery, other years, **other labs**, **multi-lab platform shell**, accounts, sharing, trades, cap engine, fake-precise full season simulation, multiplayer, live APIs, LLM calls, stay-with-drafter exceptions.

---

## Fast follow (still Redraft Lab / 2020)

- [ ] Lottery Rewrite (fixed order; picks 1–14 editable)
- [x] Side-by-side reality vs alternate view (**Reality vs Rewrite Board v1**)
- [x] Report polish from real usage (**Dossier Polish v1**, **Simplify Results v1**)
- [x] **Scenario Landscape v1** — rank a compact set of insight cards over the 2,730 cached
      outcomes (`data/generated/redraft2020/scenario-landscape.json`). Read-and-present only; no
      new model. Later polish: denser clustering / more card types if usage earns it.
- [ ] Optional later: multiple plausible timeline variants per rewrite (still heuristic paths, not game physics)

---

## Later roadmap

### Phase 2: More drafts (still Redraft Lab family)

- [ ] Additional draft years (one at a time)
- [ ] Shareable links / export

### Phase 3: More labs (NBA Sandbox umbrella expands)

- [ ] Labs beyond Redraft (TBD — design only until then)
- [ ] Optional richer assumption packs
- [ ] Only then consider thin shared platform pieces—if clearly earned

### Phase 4: Community and monetization

- [ ] Public naming / IP-safe branding (beyond branch UI title)
- [ ] Community / monetization only after fit
- [ ] Accounts only if truly needed

---

## Explicit non-goals (do not schedule as MVP)

| Non-goal | Why |
|----------|-----|
| Multi-lab platform shell | Premature; ship one branch first |
| Other labs in the codebase now | Stay in future-ideas until earned |
| Fake-precise full simulation engine (game-by-game / injuries / rotations / box scores) | Wrong product; plausible timeline arcs are fine |
| Live LLM report generation | MVP uses deterministic mock; optional later only |
| Player-development physics | Overbuilt |
| Salary-cap engine | Scope explosion |
| Live APIs | Fragility; use local pack |
| Prompt-only report formatting | Schema required |
| Accounts / sharing / multiplayer | Unnecessary to learn |
| Trades / full GM | Different product |
| All-30 scorecards | Dashboard creep |
| Lottery / other years in MVP | Finish Top 3 loop first |

See `docs/future-ideas.md`.
