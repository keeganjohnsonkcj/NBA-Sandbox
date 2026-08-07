# Scenario builder

Implementation: `logic/redraft2020/scenario.py` (+ `pipeline.py` entrypoint).

## Responsibilities (MVP)

- Load-backed validation of a **Top 3 Rewrite** against the static data pack
- Prefill expectations: picks 1–3 required; 4–14 must not be mutated
- Curated 15-player board only; reject duplicates and off-board ids
- Emit a normalized scenario object for the draft-diff step

## Non-responsibilities

Lottery rewriting · trades · LLM calls · UI

## Try it

```bash
python3 -m logic.redraft2020.cli logic/examples/sample_top3_scenario.json
python3 -m unittest logic.tests.test_scenario_diff
```
