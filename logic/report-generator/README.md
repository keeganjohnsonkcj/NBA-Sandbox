# Report generator

Implementation: `logic/redraft2020/report_generator.py`, `mock_report.py`, `report_schema.py`.

## This milestone

- Deterministic **mock** TimelineReport from a draft diff (**no LLM calls**)
- Schema validation against `docs/report-schema.md`
- Rejects over-cap / invalid shapes
- Surfaces data-pack `verified=false` warnings from the diff step
- Builds directional five-year fallout (through 2024–25), not a season simulation

## Pipeline

```txt
scenario → draft diff → mock report → validate_timeline_report → envelope
```

## Non-responsibilities

UI · live APIs · external LLM calls · season simulation · prompt-only formatting as source of truth

## Try it

```bash
python3 -m logic.redraft2020.cli logic/examples/sample_top3_scenario.json
python3 -m unittest logic.tests.test_report_generator logic.tests.test_scenario_diff
```
