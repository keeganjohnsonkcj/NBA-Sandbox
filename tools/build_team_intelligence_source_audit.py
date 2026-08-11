#!/usr/bin/env python3
"""
Build / check Team Intelligence source-verification audit (offline).

Usage:
  python3 tools/build_team_intelligence_source_audit.py
  python3 tools/build_team_intelligence_source_audit.py --check

Does not fetch URLs. The checked-in audit must match registry verification fields.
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
    build_source_audit,
    default_source_audit_path,
    validate_intelligence_sources,
    validate_source_audit,
)


def _dumps(payload) -> str:
    return json.dumps(payload, indent=2, ensure_ascii=False) + "\n"


def main(argv: Optional[List[str]] = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--out",
        type=Path,
        default=default_source_audit_path(),
        help="Source audit output path",
    )
    parser.add_argument(
        "--check",
        action="store_true",
        help="Fail if on-disk audit differs from rebuild or fails freshness checks",
    )
    args = parser.parse_args(argv)

    data_pack = load_data_pack()
    source_status = data_pack.source_status
    errors = validate_intelligence_sources(source_status)
    if errors:
        print("Intelligence source registry validation FAILED:", file=sys.stderr)
        for err in errors:
            print(f"  - {err}", file=sys.stderr)
        return 1

    audit = build_source_audit(source_status)
    text = _dumps(audit)

    if args.check:
        if not args.out.exists():
            print(f"Missing source audit artifact: {args.out}", file=sys.stderr)
            return 1
        existing = json.loads(args.out.read_text(encoding="utf-8"))
        check_errors = validate_source_audit(existing, source_status)
        if args.out.read_text(encoding="utf-8") != text:
            check_errors.append(
                f"Team intelligence source audit stale at {args.out}. "
                "Rebuild with tools/build_team_intelligence_source_audit.py"
            )
        if check_errors:
            print("Team Intelligence source audit check FAILED:", file=sys.stderr)
            for err in check_errors:
                print(f"  - {err}", file=sys.stderr)
            return 1
        print(
            "OK: team intelligence source audit fresh "
            f"(exact_verified={audit['exact_verified_source_count']}/"
            f"{audit['intelligence_source_count']})"
        )
        return 0

    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(text, encoding="utf-8")
    print(f"Wrote {args.out}")
    totals = audit["totals"]
    print(
        "exact_verified={ev} verified_resolves={vr} paywalled={vp} "
        "blocked={ba} broken={br} unverified={uv}".format(
            ev=audit["exact_verified_source_count"],
            vr=totals["verified_resolves"],
            vp=totals["verified_paywalled"],
            ba=totals["blocked_by_automation"],
            br=totals["broken"],
            uv=totals["unverified"],
        )
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
