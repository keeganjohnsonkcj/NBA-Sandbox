# 2020 draft slots — meta

## File

- `picks.json` — fixed pick numbers 1–14 and the team holding each pick on draft night.
- `consensus.json` — interpretive class read / retrospective summaries (**internal model assumptions**).

## Rules

- Static local data only — **no live APIs**
- Draft order is fixed for MVP
- Picks **1–3** → `editable_in_mvp: true`
- Picks **4–14** → read-only historical context in the UI

## Verification

- Slot ownership in `picks.json` is a **source-backed fact** (NBA.com draft results + Basketball-Reference; RealGM cross-check)
- File `verification_status`: `baseline-source-backed`
- `editable_in_mvp` / `show_readonly_context` are product-policy flags, not historical claims
- `consensus.json` stays `verified=false` — compressed editorial reading, not historical fact

## Last updated

- Pack assembled: 2026-07-29
- Knowledge Layer Pass v1: 2026-08-04
