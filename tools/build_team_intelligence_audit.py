#!/usr/bin/env python3
"""
Validate Team Intelligence Pack and build coverage audit artifact.

Usage:
  python3 tools/build_team_intelligence_audit.py
  python3 tools/build_team_intelligence_audit.py --check
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path
from typing import List, Optional

REPO = Path(__file__).resolve().parents[1]
if str(REPO) not in sys.path:
    sys.path.insert(0, str(REPO))

from logic.redraft2020.data_pack import load_data_pack  # noqa: E402
from logic.redraft2020.team_intelligence import (  # noqa: E402
    assert_no_network_dependency,
    build_coverage_audit,
    default_audit_path,
    load_pack,
    validate_pack,
)


def _dumps(payload) -> str:
    return json.dumps(payload, indent=2, ensure_ascii=False) + "\n"


def main(argv: Optional[List[str]] = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--out",
        type=Path,
        default=default_audit_path(),
        help="Coverage audit output path",
    )
    parser.add_argument(
        "--check",
        action="store_true",
        help="Validate pack and fail if on-disk audit differs from rebuild",
    )
    args = parser.parse_args(argv)

    data_pack = load_data_pack()
    pack = load_pack(data_pack.root)
    errors = validate_pack(
        pack,
        franchise_ids=list(data_pack.franchise_by_id),
        source_status=data_pack.source_status,
        known_player_ids=list(data_pack.curated_players),
    )
    errors.extend(assert_no_network_dependency(pack))
    if errors:
        print("Team Intelligence Pack validation FAILED:", file=sys.stderr)
        for err in errors:
            print(f"  - {err}", file=sys.stderr)
        return 1

    audit = build_coverage_audit(pack)
    text = _dumps(audit)

    if args.check:
        if not args.out.exists():
            print(f"Missing audit artifact: {args.out}", file=sys.stderr)
            return 1
        existing = args.out.read_text(encoding="utf-8")
        if existing != text:
            print(
                f"Team intelligence coverage audit stale at {args.out}. "
                "Rebuild with tools/build_team_intelligence_audit.py",
                file=sys.stderr,
            )
            return 1
        print("OK: team intelligence pack valid and coverage audit fresh")
        return 0

    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(text, encoding="utf-8")
    print(f"Wrote {args.out}")
    print(
        f"Teams={audit['team_count']} round1_deep={audit['priority_a_round1_deep_count']} "
        f"scaffold={audit['scaffold_count']} skeleton={audit['skeleton_count']}"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
