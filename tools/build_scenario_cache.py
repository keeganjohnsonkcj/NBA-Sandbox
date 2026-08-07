#!/usr/bin/env python3
"""
Build the precomputed Top 3 scenario cache (Scenario Engine v2).

Runs every ordered, no-duplicate Top 3 from the curated 15-player board through
the authoritative Python report path and writes one deterministic JSON document:

    data/generated/redraft2020/top3-scenario-cache.json

The standalone export embeds that file instead of re-implementing the model in
JavaScript. Offline only — static data pack in, JSON out. No live APIs, no LLM
calls. No build-time clock is written into the file (two builds of the same
tree are byte-identical; pack fields like accessed_date are curated, not now()).

Usage:
    python3 tools/build_scenario_cache.py                # build + write
    python3 tools/build_scenario_cache.py --out PATH     # write elsewhere
    python3 tools/build_scenario_cache.py --check        # verify the file on disk
    python3 tools/build_scenario_cache.py --quiet        # no progress counter
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
if str(REPO) not in sys.path:
    sys.path.insert(0, str(REPO))

from logic.redraft2020.scenario_cache import (  # noqa: E402
    build_scenario_cache,
    default_cache_path,
    dumps_cache,
    expected_scenario_count,
)


def _progress(done: int, total: int) -> None:
    if done == total or done % 100 == 0:
        sys.stderr.write(f"\r  generating scenarios {done}/{total}")
        sys.stderr.flush()
        if done == total:
            sys.stderr.write("\n")


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--out",
        type=Path,
        default=None,
        help="output path (default: data/generated/redraft2020/top3-scenario-cache.json)",
    )
    parser.add_argument(
        "--check",
        action="store_true",
        help="rebuild in memory and fail if the file on disk differs",
    )
    parser.add_argument("--quiet", action="store_true", help="suppress progress output")
    args = parser.parse_args(argv)

    target = args.out or default_cache_path()
    cache = build_scenario_cache(progress=None if args.quiet else _progress)
    payload = dumps_cache(cache)

    meta = cache["meta"]
    expected = expected_scenario_count(meta["player_count"])
    if meta["scenario_count"] != expected:
        print(
            f"Scenario count mismatch: got {meta['scenario_count']}, expected {expected}",
            file=sys.stderr,
        )
        return 1

    if args.check:
        if not target.exists():
            print(f"Scenario cache missing: {target}", file=sys.stderr)
            return 1
        if target.read_text(encoding="utf-8") != payload:
            print(
                f"Scenario cache at {target} is stale — rerun "
                "tools/build_scenario_cache.py",
                file=sys.stderr,
            )
            return 1
        size = target.stat().st_size
        print(f"Scenario cache is current: {target}")
        print(f"  - {meta['scenario_count']} scenarios, {size} bytes")
        return 0

    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(payload, encoding="utf-8")

    nodes = len(cache["encoding"]["nodes"])
    print(f"Wrote {target}")
    print(f"  - scenarios: {meta['scenario_count']} (board of {meta['player_count']})")
    print(f"  - baseline key: {meta['baseline_scenario_key']}")
    print(f"  - encoding: {meta['encoding']} ({nodes} interned nodes)")
    print(f"  - size: {target.stat().st_size} bytes")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
