# NBA Sandbox local library

This package is a private, rebuildable index of basketball material already on disk. It sits beside Redraft Lab and the what-if app. Neither application reads it. Redraft Lab’s locked files, public export, and scenario cache are not migrated or rewritten.

The live collection is `nba_library/local/collection.sqlite3`. That file is gitignored. Rebuild it from the working tree.

A clean Git checkout can build from the committed Redraft pack: 14 actual 2020 selections and five standings seasons. Private research, finance files, saved cases, taste notes, and the full 60-pick draft file are optional. If they are missing, the build records that gap instead of failing. If they later disappear from an existing richer index, the rebuild refuses to replace that index unless `--allow-removals` is given.

## Build

From the repository root, with Python 3.9+ and the standard library only:

```sh
python3 -B -m nba_library build
python3 -B -m nba_library build --starter ../keegan-nba-sandbox --previous ~/Documents/GitHub/NBA-Sandbox
```

A second build with unchanged inputs is a no-op. The builder writes a candidate database, checks integrity and provenance, then replaces the live file. A failed import leaves the previous collection in place.

Optional flags:

- `--home PATH` — private index and imports directory
- `--allow-removals` — confirm that a previously indexed optional source is gone, or that a registered statistics file was replaced

## Inspect

```sh
python3 -B -m nba_library coverage
python3 -B -m nba_library coverage franchises
python3 -B -m nba_library coverage seasons
python3 -B -m nba_library coverage decades
python3 -B -m nba_library about Hali
python3 -B -m nba_library search --entity GSW --period 2020
python3 -B -m nba_library show pick:NBA:2020:12
python3 -B -m nba_library trace haliburton-sabonis-2022
python3 -B -m nba_library gaps conflict
python3 -B -m nba_library resources excluded
python3 -B -m nba_library history RECORD_ID
```

Add `--json` for machine-readable output. `about` resolves aliases such as `Hali`, `GSW`, and `SAC`. Ambiguous names such as `Los Angeles` require a full identity key.

Each record keeps its evidence layer: history, measurement, characterization, research, derived, model, alternate, editorial, personal, guidance, verification, unknown, or archive. A Redraft chain node labeled `fact` stays alternate history. Provisional standings stay provisional. Keegan’s raw calibration stays personal.

## Add recovered statistics

Place a CSV or JSONL file, optionally gzipped, under `nba_library/local/imports/` with a JSON sidecar of the same stem. The sidecar must declare:

- dataset `id`, `provider`, `retrieved_on`, `method`, and `grain` (`player_season`, `team_season`, or `player_team_season`)
- column mappings, including dated provider IDs
- explicit player and team crosswalks
- metric names and units
- missing-value markers, never zero

The importer does not match on display names. Unknown IDs stay unresolved. Missing values stay null with an availability state. A later rebuild picks the files up. Do not scrape a provider or drop an unreviewed dump into the research pack.

## Tests

```sh
python3 -B -m unittest discover -s nba_library/tests -v
```

These tests build disposable indexes. They do not write the live collection.

`test_public.py`, `test_stats.py`, and `test_recover.py` run on a clean checkout. `test_library.py` needs the private research pack and skips when those files are absent.

## Backup and restore

See [RECOVERY.md](RECOVERY.md). A local restore test or recovery package is not an off-device backup.

## What this collection is not

It is not a complete NBA historical database. Standings currently cover 2020-21 through 2024-25. There is no general player, game, box-score, roster, or league-wide transaction archive. Selected case files, franchise notes, and finance excerpts are indexed with their original limits. See [PHASE_1A_HANDOFF.md](PHASE_1A_HANDOFF.md).
