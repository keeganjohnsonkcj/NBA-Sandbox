# Standings (NBA Sandbox shared library)

Reusable **actual regular-season standings** for alternate-timeline timeline fallout work.

## Design

- Lives under the **NBA Sandbox** umbrella data library
- Consumed first by **Redraft Lab: 2020**
- Do **not** fork Redraft-only copies of league-wide standings

## Horizon (standings fallout)

| Season |
|--------|
| 2020-21 |
| 2021-22 |
| 2022-23 |
| 2023-24 |
| 2024-25 |

## Files

| Path | Role |
|------|------|
| `seasons.json` | Horizon index + verification policy |
| `2020-21.json` … `2024-25.json` | Per-season East/West tables |

## Row shape

```txt
StandingRow
  seed: 1..15
  team_id: string          # matches teams/franchise-index.json
  team_name: string
  wins: int
  losses: int
  win_pct: float
```

## Policy

- Static local files only — **no live APIs**
- `source_notes` + `verification_status` required
- **2024-25** is the only source-backed historical baseline
- **2020-21…2023-24** are unverified provisional baselines for directional arcs — never present them as verified facts
