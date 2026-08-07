# Logic examples

Run from the **repo root**:

```bash
# Schema-validated mock TimelineReport envelope
python3 -m logic.redraft2020.cli logic/examples/sample_top3_scenario.json

# Draft diff only
python3 -m logic.redraft2020.cli --diff-only logic/examples/sample_top3_scenario.json

python3 logic/examples/demo_top3_diff.py
```

No UI. No external LLM. No live APIs.
