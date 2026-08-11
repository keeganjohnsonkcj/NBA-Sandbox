#!/usr/bin/env python3
"""
Local release quality gate for Redraft Lab: 2020.

Runs the boring, dependable pre-publish checks in order and fails fast:

    1. unit tests
    2. scenario cache freshness
    3. scenario landscape freshness
    4. lead audit freshness (distribution + board calibration)
    5. export audit
    6. release build

Uses the existing scripts rather than duplicating their logic.

Usage:
    python3 tools/quality_gate.py
"""

from __future__ import annotations

import argparse
import subprocess
import sys
from pathlib import Path
from typing import List, Sequence

REPO = Path(__file__).resolve().parents[1]


def _run_step(name: str, argv: Sequence[str]) -> int:
    print(f"==> {name}")
    print(f"    {' '.join(argv)}")
    sys.stdout.flush()
    sys.stderr.flush()
    result = subprocess.run(list(argv), cwd=str(REPO))
    if result.returncode != 0:
        print(f"FAILED: {name} (exit {result.returncode})", file=sys.stderr)
        return result.returncode
    print(f"OK: {name}")
    print()
    return 0


def main(argv: List[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.parse_args(argv)

    python = sys.executable
    steps = (
        (
            "unit tests",
            [python, "-m", "unittest", "discover", "-s", "logic/tests"],
        ),
        (
            "scenario cache freshness",
            [python, "tools/build_scenario_cache.py", "--check", "--quiet"],
        ),
        (
            "scenario landscape freshness",
            [python, "tools/build_scenario_landscape.py", "--check", "--quiet"],
        ),
        (
            "lead audit freshness",
            [python, "tools/build_lead_audits.py", "--check"],
        ),
        (
            "team intelligence audit",
            [python, "tools/build_team_intelligence_audit.py", "--check"],
        ),
        (
            "team intelligence source audit",
            [python, "tools/build_team_intelligence_source_audit.py", "--check"],
        ),
        (
            "export audit",
            [python, "tools/audit_export.py"],
        ),
        (
            "release build",
            # Freshness was already checked above; release still rebuilds the
            # export, re-audits it, and refreshes dist/ + zip.
            [
                python,
                "tools/build_release.py",
                "--skip-cache-check",
                "--skip-landscape-check",
            ],
        ),
    )

    print("Redraft Lab: 2020 — local release quality gate")
    print(f"Repo: {REPO}")
    print()

    for name, command in steps:
        code = _run_step(name, command)
        if code != 0:
            print("Quality gate FAILED.", file=sys.stderr)
            return code

    print("Quality gate PASSED.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
