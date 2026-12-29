# Phase 1A handoff

Phase 1A built a local evidence library for NBA Sandbox and populated it from material already on this machine. Redraft Lab was left in place. The remembered historical statistics archive was not found. Coverage below is what the collection actually contains.

The working index is `nba_library/local/collection.sqlite3`. Rebuild with `python3 -B -m nba_library build`. Full usage is in [README.md](README.md).

This Phase 1A change set is the `nba_library/` package and its documents. The research pack the library reads (`knowledge/`, `scenarios/`, `standards/`, `taste/`, `what_if_app/`, and related untracked files) was already in the working tree and is not added to git by this handoff.

A clean Git checkout builds a partial index from the committed pack. Private recovery is documented in [RECOVERY.md](RECOVERY.md). Closeout results are at the end of this handoff.

## What was built

- A stdlib SQLite + FTS5 library under `nba_library/`, schema version 1.
- Adapters for the 2020 draft pack, franchise intelligence, standings, finance excerpts, saved cases, route assessments, Keegan’s calibration and taste notes, project guidance, and the earlier checkout / Kylor starter kit.
- A tested import path for recovered CSV/JSONL statistics, including gzip, dated IDs, and explicit crosswalks.
- A CLI for coverage, identity lookup, search, record inspection, route tracing, version history, gaps, and the resource register.
- Repeatable rebuilds. Unchanged inputs do not rewrite the database.

Redraft Lab, the public export, the what-if app, and original source files were not migrated, renamed, or generalized.

## Discovery

Searched:

- this working tree, including untracked research
- `~/Documents/GitHub/NBA-Sandbox`
- `~/Downloads/keegan-nba-sandbox` and `keegan-nba-sandbox.zip`
- `~/Downloads/NBA-Sandbox-Kylor-Complete-Review.zip`
- `~/Downloads/NBA-Sandbox-Kylor-AI-Reading-Copy.txt`
- local demo zips

Looked for CSV, SQLite, Parquet, Excel, box-score, and stats archives. The live tree has standings JSON for five seasons and one contracts CSV used by the Haliburton cap notes. The earlier checkout has the same standings seasons and no extra statistics archive. The starter kit and review zip are documentation and Redraft snapshots. Installed `.venv` packages such as `nba_api` are client code, not a downloaded historical dataset, and were not used.

No historical player, game, or box-score library was found. Originals were left in place.

## Resource register

Current rebuild: 334 registered paths.

| Treatment | Count | Meaning |
| --- | ---: | --- |
| included | 206 | Read into records or used as a comparison copy |
| reference | 14 | Identical starter text, URL-audit history, or a freshness rule |
| excluded | 114 | Implementation, caches, templates, authoring code, or release artifacts |

Included material by area: `data/` 80, `docs/` 29, `scenarios/` 26, Kylor starter 12, `evals/` 9, `knowledge/` 7, plus charter, standards, taste, skills, and five differing files from the earlier checkout.

Excluded reasons: implementation/interface/test 80, franchise authoring code 9, generated caches 8, templates 8, release artifacts 6, unused collectors 2, example input 1. Generated Redraft caches and `dist/index.html` are excluded so they are not treated as independent evidence.

Inspect the full register with `python3 -B -m nba_library resources`.

## What was incorporated

Live collection after rebuild: 1,563 records, 184 open flags, fingerprint `9e0d0b02d5911947f13c770047ee6623e7fb50769f7b5cfec0c8848982051c2d`.

| Kind | Count |
| --- | ---: |
| franchises | 30 |
| players | 157 |
| 2020 draft picks | 60 |
| standings rows | 150 (30 reviewed, 120 provisional) |
| quantitative team-seasons | 162 |
| transactions | 32 |
| named movements | 87 |
| route assessments | 23 |
| contract rows | 44 |
| payroll snapshots | 34 |
| saved case documents | 24 |
| distinct documents | 123 |
| distinct reference URLs | 344 |
| external statistical rows | 0 |

Evidence layers in the current collection: measurement 251, research 224, editorial 197, characterization 157, history 149, alternate 137, model 134, guidance 94, verification 94, derived 56, unknown 44, personal 21, archive 5.

Overlapping 2020 draft files reconcile to 60 picks. Pick 12 keeps three origins and both retrieval dates. 2020-21 through 2023-24 standings stay provisional. 2024-25 is reviewed. Finance coverage is limited to Indiana, Sacramento, Miami, Philadelphia, Memphis, and Orlando, and only for the seasons those files actually contain.

## Coverage by franchise, season, and era

Research depth from the existing franchise pack: 7 deep, 12 scaffold, 11 skeleton. Deep: Charlotte, Golden State, Indiana, Memphis, Minnesota, Philadelphia, Sacramento.

Every franchise has five standings seasons and one reviewed 2024-25 row. That is standings coverage, not a full franchise history.

| Season | Standings | Reviewed | Provisional | Payroll snapshots | External stats |
| --- | ---: | ---: | ---: | ---: | ---: |
| 2019-20 | 0 | 0 | 0 | 0 | 0 |
| 2020-21 | 30 | 0 | 30 | 4 | 0 |
| 2021-22 | 30 | 0 | 30 | 4 | 0 |
| 2022-23 | 30 | 0 | 30 | 4 | 0 |
| 2023-24 | 30 | 0 | 30 | 4 | 0 |
| 2024-25 | 30 | 30 | 0 | 6 | 0 |
| 2025-26 | 0 | 0 | 0 | 6 | 0 |
| 2026-27 | 0 | 0 | 0 | 6 | 0 |

Decade rollup uses season start, not a basketball-era taxonomy. The 2020s hold all 150 standings rows. The 2000s and 2010s contain only selected cited transaction excerpts: Pau/Marc Gasol rights in 2008, and the Harden / Adams / Holiday legs. Those examples are not era coverage. There is no ABA, BAA, relocation, or pre-2020 season table in the collection. The schema can store those leagues and dated team names when a recovered dataset is imported.

## Conflicts, gaps, and unavailable material

Open flags: research gap 75, source gap 47, missing input 27, conflict 8, identity 6, unverified 5, calibration 4, unresolved source 4, missing basis 3, coverage 2, basis 1, freshness 1, missing resource 1.

Conflicts left unresolved:

- 2022-23 apron sources disagree
- Bane announcement date: June 15 vs later descriptions
- Haliburton second-round pick year: 2023 vs 2027 biography entry
- Wiseman date: July 5 register vs July 4 tracker
- Philadelphia Jaylen Brown date: 2026-02-01 in Team Intelligence vs 2026-07-06 in the Maxey ledger
- Philadelphia LeBron date: 2026-07-01 vs 2026-07-27
- Draft README still says pending while slot metadata and the registry describe reviewed holders
- Franchise index identity fields are marked reviewed while the franchise file still says pending hand verification

Other preserved limits:

- Four saved cases remain `awaiting_review`. The Mitchell prototype stays `private_prototype`.
- The earlier checkout’s Maxey preference is archived separately from the live inactive rule.
- Team Intelligence URL audit dated 2026-08-11 is older than the existing 45-day rule. The date was not changed and no URLs were refreshed.
- Composite staff labels such as `payton-pritchard-era-context` stay unresolved.
- No general roster, game, playoff-series, or transaction archive.
- No complete dated team books or league-wide contract schedules.
- No measured rows from an external historical statistics archive.

## Demonstrations

These commands were run against the live collection:

```sh
python3 -B -m nba_library about Hali
python3 -B -m nba_library trace haliburton-sabonis-2022
python3 -B -m nba_library about Sacramento --kind transaction
python3 -B -m nba_library about GSW --kind pick
python3 -B -m nba_library about "Desmond Bane"
python3 -B -m nba_library show chain_node:gsw-drafts-bane-not-wiseman
python3 -B -m nba_library coverage seasons
python3 -B -m nba_library gaps conflict
python3 -B -m nba_library search --layer personal
```

What they show:

- Haliburton resolves across pick, board, contract, transaction, case, and ledger records.
- Sacramento–Indiana traces Holiday → Huerter → Fox as hard asset dependencies. Siakam/Brown stays sourced context and does not block history.
- Golden State’s 2020 picks are Wiseman at 2, Mannion at 48, and Jessup at 51. The 2020-21 standing remains provisional, 39-33 in a 72-game season.
- Bane’s Orlando trade is a cited 2024-25 transaction with both recorded rights paths.
- A Redraft chain node whose payload says `claim_tier: fact` is stored as alternate / `rewrite:fact`.
- Season coverage shows standings only from 2020-21 through 2024-25, with zero external statistical rows.
- Keegan’s raw calibration responses and taste annotations remain personal and verbatim, including original spelling.

## Tests

Run on this machine after the last polish:

| Check | Result |
| --- | --- |
| `python3 -B -m unittest discover -s nba_library/tests` | 23 passed |
| `python3 -B -m unittest discover -s logic/tests` | 398 passed |
| `python3 -B -m unittest discover -s tools/tests` | 12 passed |
| `python3 -B -m unittest what_if_app.test_app` | 8 passed |
| `python3 -B evals/run_golden.py --diff` | 6/6 match |
| `python3 -B tools/audit_export.py` | passed |
| `python3 -B tools/build_team_intelligence_audit.py --check` | passed |
| `node --check what_if_app/static/app.js` | passed |

A clean rebuild in a temporary directory matched the live fingerprint. Repeat build of the live collection returned `unchanged`. Library tests confirmed that importing a matching standings CSV does not promote a provisional season to reviewed.

Redraft unit tests rewrote `app/export/redraft-lab-2020-demo.html` and `data/generated/redraft2020/scenario-landscape.json` as those tests already do. `dist/index.html` was not rewritten. The Team Intelligence URL freshness rule still fails its own 45-day check; the library records that as a flag and does not refresh sources.

## How to add more

1. Put new research in its existing project location, with source, date, and claim tier.
2. Rebuild: `python3 -B -m nba_library build`.
3. For a recovered statistics dump, add the file and sidecar under `nba_library/local/imports/` as described in the README. Use a new dataset ID for a revised file, or `--allow-removals` if replacing a registered file.
4. Inspect with `coverage`, `gaps`, and `show` before treating a new row as usable.

Do not scrape, do not name-match provider IDs, and do not mark provisional standings verified because a second file repeats the same numbers.

## Phase 1B should build on

Phase 1B can assume a local, provenance-preserving index and a statistics import path. It should not assume historical coverage.

Useful next work, in order:

1. Recover or replace the missing historical statistics archive, then import it through the sidecar path with dated crosswalks.
2. Review the eight open conflicts and the four cases still awaiting Keegan’s marks.
3. Decide which missing domains to fill first: rosters, games, playoffs, or league-wide transactions.
4. Keep Redraft Lab on its own locked pack unless a later decision explicitly connects it.

Open decisions this phase did not make: database product beyond local SQLite, source-refresh policy, ABA/relocation identity rules beyond dated import labels, and whether Redraft Lab should ever read this library.

## Closing answers

**What can Keegan now actually do that he could not do before?**  
He can rebuild one local collection, look up a player or team across draft, finance, research, cases, and his own notes, trace a recorded asset route, and see what is missing or in conflict without opening each file by hand.

**What basketball information has been successfully incorporated?**  
The 2020 draft pack, five standings seasons, 30 franchise intelligence files, selected contracts and payrolls, 32 cited transactions, saved what-if cases, Redraft model and editorial material, and Keegan’s calibration and taste notes.

**What information was previously disconnected or underutilized?**  
Standings, finance excerpts, franchise notes, case ledgers, route evidence, source registries, and personal calibration lived in separate folders and apps. They are now queryable together, with their original evidence status kept.

**Did you locate the previously downloaded historical NBA statistical datasets?**  
No. They were not in this tree, the earlier checkout, the starter kit, or the inspected archives.

**What remains unavailable?**  
A general historical statistics archive, game and box-score records, complete rosters, league-wide transactions, full team books, and most seasons outside 2020-21 through 2024-25.

**How much of the historical NBA record do we actually possess?**  
A 2020-centered research slice plus five standings seasons and a handful of cited older trades. That is not a historical NBA database.

**How can additional information be incorporated?**  
Add sourced files in place, or drop a recovered statistics file and sidecar into `nba_library/local/imports/`, then rebuild and inspect coverage and gaps.

**What should Phase 1B build upon?**  
This library, its provenance rules, and the statistics import path. Phase 1B should fill real missing records and resolve flagged conflicts, not treat the current collection as complete history.

## Closeout

The committed `1b87d33` build failed because it imported untracked private code. Optional packs are now skipped when absent. A proposed Git snapshot was built twice in a blank directory with a clean home: 1,008 records, 160 flags, 14 picks, 150 standings rows, fingerprint `f0bd543c270937e061ad5c6ed57630d8fd9032647ff97c5112fa100a697a006b`. The second build was a no-op.

That clean index can answer pick 12 and its sources, a Haliburton lookup, and the provisional 2020-21 Golden State standing. It reports missing finance, cases, taste notes, picks 15–60, and historical statistics. It cannot answer the private 60-pick draft, saved cases, contracts, or taste notes.

The original collection was copied to a private safety directory outside Git before restore tests. That local copy is not an off-device backup. An isolated restore matched the original file hash, 1,563 records, 184 flags, revision 6, and 100 prior versions. A cold rebuild matched the active fingerprint and had revision 1 with no versions. After restore, another rebuild stayed `unchanged` and kept the 100 versions. The fingerprint excludes `versions`. Restore now verifies every backed-up file, accepts only a nonexistent path or an actual empty directory even if `--replace` is supplied, rejects leftover `.writer` locks and destination symlinks, and publishes only after the staged database and import tree match the backup. A separate on-device recovery package holds the collection and the inputs needed beyond Git. That package currently has 186 manifest entries for 182 distinct paths. Git alone is partial. The private package needs a separate off-device copy. Machine-specific package locations stay out of Git.

Closeout library tests: 43 run on the restored checkout; 27 passed and 16 skipped on the clean snapshot. `test_library.py` needs the private research pack. The coverage-loss guard that removes the private 60-pick file also needs that file. The 2,730-scenario export audit passed and the export was left unchanged. The Team Intelligence URL freshness check still fails on the 2026-08-11 audit date; dates were not changed.
