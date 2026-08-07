"""CLI: draft diff and/or schema-validated mock TimelineReport."""

from __future__ import annotations

import json
import sys
from pathlib import Path

from .pipeline import build_draft_diff_from_scenario
from .report_generator import build_timeline_report_from_scenario


def main(argv: list | None = None) -> int:
    args = list(sys.argv[1:] if argv is None else argv)
    mode = "report"
    path_args = []
    for arg in args:
        if arg in {"--diff-only", "--report"}:
            mode = "diff" if arg == "--diff-only" else "report"
        else:
            path_args.append(arg)

    if not path_args:
        path = (
            Path(__file__).resolve().parents[1]
            / "examples"
            / "sample_top3_scenario.json"
        )
    else:
        path = Path(path_args[0])

    raw = json.loads(path.read_text(encoding="utf-8"))
    if mode == "diff":
        result = build_draft_diff_from_scenario(raw)
    else:
        result = build_timeline_report_from_scenario(raw)

    json.dump(result, sys.stdout, indent=2)
    sys.stdout.write("\n")
    return 0 if result.get("ok") else 1


if __name__ == "__main__":
    raise SystemExit(main())
