You are working on the **NBA Sandbox** repository root (this project).

This project is **NBA Sandbox / Redraft Lab: 2020**, a 2020-only, Top 3-only counterfactual NBA analysis lab.

## Current product state

Shipable local app + offline export. Python is the authoritative scenario/report generator. The offline export reads precomputed artifacts; JavaScript must not own model math or landscape ranking.

Quality gate: run `python3 tools/quality_gate.py` after meaningful UI/docs work.

Recent completed passes:

1. Scenario Engine v2
2. Scenario Landscape v1
3. Knowledge Layer Pass v1
4. Results Page Format Pass v1
5. Mobile Dossier Scan Pass v1
6. Basketball Brain v1
7. Ripple Effects / Value Removed v2
8. Reality vs Rewrite Board v1
9. Dossier Polish v1 — Scan Density + Trust Copy Trim
10. **Simplify Results v1 — Main Story vs Deep Details**
    - Principle: tell the alternate timeline quickly; keep the dossier underneath
    - Main story: Your Rewrite → Quick Verdict → 5-Year Timeline → Team Fallout → Why It Happened
    - Detail: Conference board, Ripple, Trust/Method (quieter; no repeated trust chip strips in the verdict)
    - Framing: plausible simulated timelines / alternate season arcs are allowed
    - Still not: game-by-game seasons, injuries, rotations, box scores, or precise standings as “truth”
    - UI/copy only — no win-delta math change; scenario cache stayed current
11. **Demo Hook Pass v1 — Famous Forks + Timeline Story**
    - Famous forks cards (Ball to Minnesota, Warriors skip Wiseman, Later stars Top 3) live inside the landing accordion
    - One click loads picks and runs the timeline
    - 5-year timeline now has an arc summary + season prose beats (from existing season_path; no new math)
    - Host the offline `dist/index.html` for a public resume/demo link
12. **Interesting Scenarios accordion + Most Fascinating Scenario**
    - Landing focus: picks 1–3 + Run timeline
    - Collapsed-by-default **Interesting Scenarios** accordion (Famous forks + landscape Top 3 cards)
    - Results-page landscape callout is suppressed when a strong hero package already carries the story (landing accordion unchanged)
13. **Results Brain v2 — outcome-first hero package**
    - Quick Verdict renders a Python-owned `hero_package` (kicker, declaration, impact, bow, receipts, rabbit holes)
    - Editorial/historical consequence context may reach the **2026 offseason**; standings math stays through **2024–25**
    - Bold editorial projections may lead when evidence-gated; facts / characterizations / inferences / projections stay labeled
    - Terminal claim tier is explicit (`Lead claim: editorial projection`) and distinct from historical dependency certainty
    - Quiet boards use `localized_roster_consequence` with affirmative team-building language (no belittling “barely matters” / “roles more than history” framing)
    - Lead-distribution / board-calibration audits are built by `tools/build_lead_audits.py` (not by unit tests)
14. **Team Intelligence Pack v1.1 — research depth / evidence honesty**
    - Companion all-30 franchise intelligence under `data/teams/intelligence/` (not stuffed into impact-model)
    - Depth honesty: 7 Round 1 `deep` pathway teams; 12 `scaffold`; 11 Priority B `skeleton`
    - Exact-article `intelligence_sources` (no nba.com/news hub masquerades); derived reaction independence
    - World-vs-nerds findings require paired opposing source lanes (`meta/world-versus-nerds.json`)
    - Fact events separate `dependency_claim_tier` from event `claim_tier`
    - New story seeds remain `inactive` / `may_lead=false` — no lead-weight retune, Gold A unchanged
    - Coverage audit: `tools/build_team_intelligence_audit.py`
    - Human packet: `docs/reports/human-calibration-packet-team-intelligence-v1.1.md`
    - Opportunity report: `docs/reports/team-intelligence-opportunity-report-v1.1.md`
15. **Shareable scenario URLs + curated Chaos**
    - Completed timelines get a stable `?s=` query token (three player ids). Hash fragments stay for in-page section jumps.
    - Share copies that URL (native share sheet when available, clipboard fallback).
    - Chaos, next to Reset, loads a random scenario from `app/chaos_pool.json` — an explicit cache-backed butterfly-effect list, not a ranking engine.

Current results page order:

1. Quick Verdict (hero package: kicker → declaration → impact → bow → receipts → rabbit holes)
2. Your Rewrite (Top 3)
3. 5-Year Timeline (from existing season_path win deltas)
4. Team Fallout
5. Why It Happened (Basketball Brain)
6. Conference board (detail)
7. Ripple effects (detail)
8. Trust / Method

## Hard constraints

- Redraft Lab: 2020 only
- Top 3 Rewrite only
- No runtime live APIs
- No LLM calls in app/export
- No trades
- No salary-cap engine
- No fake-precise full-season simulator (game-by-game / injuries / rotations / box scores)
- Plausible simulated timelines / alternate 5-year arcs are in scope as product framing
- Editorial consequence context through 2026 offseason is in scope; 2025–26 standings/win deltas are not
- No other draft years
- No broad UI redesign for its own sake
- Do not change win-delta math unless a clear bug is found
- Do not move analysis/ranking/model logic into JavaScript
- Keep Python authoritative
- Preserve Interesting Scenarios accordion contents and card-click behavior (Famous forks + landscape cards)
- Preserve Reality vs Rewrite board behavior (story may lead with it)
- Preserve sticky Scan chips and anchors
- Keep app/export parity
- Scenario cache and landscape stay fresh (rebuild only when payloads change)

## Preferred honesty language

Use:
- directional heuristic overlay
- static standings adjustment
- fallout estimate
- within this model
- source-backed fact
- internal model assumption
- reviewed static input
- value pulled from reality
- real-world path removed
- Reality vs Rewrite / Your Timeline / Real 2020 Board
- plausible simulated timeline
- alternate season arc / alternate-history sandbox

Avoid:
- true simulator / prediction engine (as product claims)
- guaranteed / would definitely
- title odds
- possession-by-possession
- full roster physics
- full alternate draft / shadow draft / re-simulated draft
- claiming exact game-by-game seasons, injuries, rotations, or precise standings as simulated truth

## Key paths

- App: `app/server.py`, `app/static/app.js`, `app/static/app.css`, `app/static/index.html`
- Export: `app/export/build_demo_html.py`, `app/export/redraft-lab-2020-demo.html`
- Logic: `logic/redraft2020/`
- Data: `data/` especially `data/sources/verification-notes.json`
- Team intelligence: `data/teams/intelligence/`, `docs/team-intelligence-schema.md`
- Generated: `data/generated/redraft2020/top3-scenario-cache.json`, `scenario-landscape.json`, `team-intelligence-coverage-audit.json`
- Gate: `python3 tools/quality_gate.py`

## Verification

At the end of meaningful work, run:

```bash
python3 tools/quality_gate.py
```

If data/report copy changes stale the scenario cache or landscape, rebuild with existing tools, then rerun the quality gate.

Your job now
Continue from this foundation. Prefer the next highest-leverage product improvement that stays inside MVP scope and does not reopen model math unless necessary.

Before coding:

Inspect the current renderer/report payload/docs relevant to the task
Propose a tight plan
Implement conservatively
Keep trust/honesty language aligned with Knowledge Layer Pass v1
Preserve the Simplify Results v1 story hierarchy unless explicitly improving it

Next: usage polish, or a future “multiple simulated timelines” exploration that still avoids fake-precise season physics
