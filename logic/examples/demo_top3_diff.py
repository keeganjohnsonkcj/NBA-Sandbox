#!/usr/bin/env python3
"""Demo: load static pack, validate Top 3 scenario, print deterministic draft diff."""

from __future__ import annotations

import json
import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[2]
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

from logic.redraft2020 import build_draft_diff_from_scenario


def main() -> int:
    scenario_path = Path(__file__).with_name("sample_top3_scenario.json")
    raw = json.loads(scenario_path.read_text(encoding="utf-8"))
    result = build_draft_diff_from_scenario(raw)
    print(json.dumps(result, indent=2))
    return 0 if result.get("ok") else 1


if __name__ == "__main__":
    raise SystemExit(main())
