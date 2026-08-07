#!/usr/bin/env python3
"""
Build Scenario Landscape v1 from the precomputed Top 3 scenario cache.

Reads data/generated/redraft2020/top3-scenario-cache.json and writes a compact,
deterministic insight document:

    data/generated/redraft2020/scenario-landscape.json

Python owns the rankings. The UI/export only read this file. No new model math,
no live APIs, no LLM calls.

Usage:
    python3 tools/build_scenario_landscape.py              # build + write
    python3 tools/build_scenario_landscape.py --out PATH   # write elsewhere
    python3 tools/build_scenario_landscape.py --check      # verify the file on disk
    python3 tools/build_scenario_landscape.py --quiet      # suppress detail
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
if str(REPO) not in sys.path:
    sys.path.insert(0, str(REPO))

from logic.redraft2020.scenario_cache import (  # noqa: E402
    default_cache_path,
    load_scenario_cache,
)
from logic.redraft2020.scenario_landscape import (  # noqa: E402
    build_scenario_landscape,
    default_landscape_path,
    dumps_landscape,
)


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--out",
        type=Path,
        default=None,
        help="output path (default: data/generated/redraft2020/scenario-landscape.json)",
    )
    parser.add_argument(
        "--cache",
        type=Path,
        default=None,
        help="scenario cache path (default: data/generated/redraft2020/top3-scenario-cache.json)",
    )
    parser.add_argument(
        "--check",
        action="store_true",
        help="rebuild in memory and fail if the file on disk differs",
    )
    parser.add_argument("--quiet", action="store_true", help="suppress detail output")
    args = parser.parse_args(argv)

    cache_path = args.cache or default_cache_path()
    target = args.out or default_landscape_path()

    if not cache_path.exists():
        print(
            f"Scenario cache missing: {cache_path}\n"
            "Build it first: python3 tools/build_scenario_cache.py",
            file=sys.stderr,
        )
        return 1

    cache = load_scenario_cache(cache_path)
    landscape = build_scenario_landscape(cache=cache)
    payload = dumps_landscape(landscape)
    meta = landscape["meta"]

    if args.check:
        if not target.exists():
            print(f"Scenario landscape missing: {target}", file=sys.stderr)
            return 1
        if target.read_text(encoding="utf-8") != payload:
            print(
                f"Scenario landscape at {target} is stale — rerun "
                "tools/build_scenario_landscape.py",
                file=sys.stderr,
            )
            return 1
        if not args.quiet:
            print(f"Scenario landscape is current: {target}")
            print(
                f"  - {meta['insight_count']} insights over "
                f"{meta['scenario_count']} cached scenarios"
            )
        else:
            print(f"Scenario landscape is current: {target}")
        return 0

    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(payload, encoding="utf-8")

    if not args.quiet:
        print(f"Wrote {target}")
        print(f"  - insights: {meta['insight_count']}")
        print(f"  - source scenarios: {meta['scenario_count']}")
        print(f"  - baseline key: {meta['baseline_scenario_key']}")
        for insight in landscape["insights"]:
            print(f"  - {insight['id']}: {insight['scenario_key']}")
        print(f"  - size: {target.stat().st_size} bytes")
    else:
        print(f"Wrote {target}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
