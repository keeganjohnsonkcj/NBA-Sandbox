#!/usr/bin/env python3
"""
Build Results Brain lead-distribution and board-calibration audit artifacts.

Usage:
  python3 tools/build_lead_audits.py
  python3 tools/build_lead_audits.py --check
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

from logic.redraft2020.lead_audits import (  # noqa: E402
    build_board_calibration_audit,
    build_lead_distribution_audit,
    default_audit_dir,
)
from logic.redraft2020.scenario_cache import (  # noqa: E402
    default_cache_path,
    load_scenario_cache,
)


def _dumps(payload) -> str:
    return json.dumps(payload, indent=2, ensure_ascii=False) + "\n"


def build_artifacts(out_dir: Path) -> dict:
    cache_path = default_cache_path()
    if not cache_path.exists():
        raise FileNotFoundError(
            f"Scenario cache missing at {cache_path}. "
            "Build it first: python3 tools/build_scenario_cache.py"
        )
    cache = load_scenario_cache(cache_path)
    distribution = build_lead_distribution_audit(cache)
    calibration = build_board_calibration_audit()
    out_dir.mkdir(parents=True, exist_ok=True)
    dist_path = out_dir / "lead-distribution-audit.json"
    cal_path = out_dir / "board-calibration-audit.json"
    dist_path.write_text(_dumps(distribution), encoding="utf-8")
    cal_path.write_text(_dumps(calibration), encoding="utf-8")
    return {
        "distribution_path": dist_path,
        "calibration_path": cal_path,
        "distribution": distribution,
        "calibration": calibration,
    }


def main(argv: Optional[List[str]] = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--out-dir",
        type=Path,
        default=default_audit_dir(),
        help="Directory for audit JSON artifacts",
    )
    parser.add_argument(
        "--check",
        action="store_true",
        help="Fail if on-disk audits differ from a fresh in-memory rebuild",
    )
    args = parser.parse_args(argv)

    if args.check:
        cache = load_scenario_cache(default_cache_path())
        expected_dist = _dumps(build_lead_distribution_audit(cache))
        expected_cal = _dumps(build_board_calibration_audit())
        dist_path = args.out_dir / "lead-distribution-audit.json"
        cal_path = args.out_dir / "board-calibration-audit.json"
        if not dist_path.exists() or not cal_path.exists():
            print(
                f"Lead audits missing under {args.out_dir}. "
                "Run: python3 tools/build_lead_audits.py",
                file=sys.stderr,
            )
            return 1
        actual_dist = dist_path.read_text(encoding="utf-8")
        actual_cal = cal_path.read_text(encoding="utf-8")
        if actual_dist != expected_dist or actual_cal != expected_cal:
            print(
                "Lead audits are stale — rerun tools/build_lead_audits.py",
                file=sys.stderr,
            )
            return 1
        print(f"Lead audits are current: {args.out_dir}")
        return 0

    result = build_artifacts(args.out_dir)
    dist = result["distribution"]
    print(f"Wrote {result['distribution_path']}")
    print(
        f"  - scenarios: {dist['scenario_count']}; "
        f"maxey={dist.get('maxey_projection_leads', dist.get('maxey_leads'))}; "
        f"hali_braid={dist.get('haliburton_identity_braid_leads')}; "
        f"edwards={dist.get('edwards_identity_leads')}; "
        f"gsw_bane={dist.get('gsw_bane_bridge_leads')}; "
        f"bane_rivalry={dist.get('bane_rivalry_leads')}"
    )
    print(f"Wrote {result['calibration_path']}")
    print(f"  - calibration rows: {len(result['calibration'])}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
