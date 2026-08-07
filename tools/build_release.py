#!/usr/bin/env python3
"""
Build the shareable release artifacts for Redraft Lab: 2020, in order.

    scenario cache  ->  scenario landscape  ->  app/export/redraft-lab-2020-demo.html
                                           ->  dist/index.html
                                           ->  redraft-lab-2020-demo.zip

This only orchestrates existing steps so the publish package cannot drift from
the export, and the export cannot drift from the scenario cache / landscape.
Everything runs offline against the static data pack.

Usage:
    python3 tools/build_release.py                  # check cache + landscape, then export + audit + dist + zip
    python3 tools/build_release.py --rebuild-cache  # regenerate the cache (+ landscape) first
    python3 tools/build_release.py --skip-cache-check  # trust the on-disk cache (faster; unsafe if model/data changed)
    python3 tools/quality_gate.py                   # recommended pre-publish path
"""

from __future__ import annotations

import argparse
import shutil
import sys
import zipfile
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
if str(REPO) not in sys.path:
    sys.path.insert(0, str(REPO))
EXPORT_DIR = REPO / "app" / "export"
if str(EXPORT_DIR) not in sys.path:
    sys.path.insert(0, str(EXPORT_DIR))

from build_demo_html import OUT as EXPORT_HTML  # noqa: E402
from build_demo_html import main as build_export  # noqa: E402
from logic.redraft2020.scenario_cache import default_cache_path  # noqa: E402
from logic.redraft2020.scenario_landscape import default_landscape_path  # noqa: E402
from tools.audit_export import audit  # noqa: E402
from tools.build_scenario_cache import main as build_cache  # noqa: E402
from tools.build_scenario_landscape import main as build_landscape  # noqa: E402

DIST = REPO / "dist"
DIST_HTML = DIST / "index.html"
DIST_README = DIST / "README.txt"
ZIP_PATH = REPO / "redraft-lab-2020-demo.zip"

# Fixed so repeated builds of the same source tree produce identical zips.
ZIP_DATE_TIME = (2020, 1, 1, 0, 0, 0)


def build_zip() -> None:
    with zipfile.ZipFile(ZIP_PATH, "w", zipfile.ZIP_DEFLATED) as archive:
        for source in (DIST_HTML, DIST_README):
            info = zipfile.ZipInfo(source.name, date_time=ZIP_DATE_TIME)
            info.compress_type = zipfile.ZIP_DEFLATED
            info.external_attr = 0o644 << 16
            archive.writestr(info, source.read_bytes())


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    group = parser.add_mutually_exclusive_group()
    group.add_argument(
        "--rebuild-cache",
        action="store_true",
        help="regenerate the Top 3 scenario cache before building",
    )
    group.add_argument(
        "--skip-cache-check",
        action="store_true",
        help="skip the freshness check (default is to fail if the cache is stale)",
    )
    # Kept so earlier docs/commands that pass --check-cache still work.
    group.add_argument(
        "--check-cache",
        action="store_true",
        help=argparse.SUPPRESS,
    )
    landscape_group = parser.add_mutually_exclusive_group()
    landscape_group.add_argument(
        "--rebuild-landscape",
        action="store_true",
        help="regenerate Scenario Landscape from the on-disk scenario cache",
    )
    landscape_group.add_argument(
        "--skip-landscape-check",
        action="store_true",
        help="skip landscape freshness check (default is to fail if landscape is stale)",
    )
    args = parser.parse_args(argv)

    if args.rebuild_cache:
        if build_cache(["--quiet"]) != 0:
            return 1
        # Landscape is derived from the cache; rebuild it whenever the cache rebuilds.
        if build_landscape(["--quiet"]) != 0:
            return 1
    elif not args.skip_cache_check:
        # Default: refuse to ship a release that embeds a stale scenario cache.
        if build_cache(["--check", "--quiet"]) != 0:
            return 1

    if args.rebuild_cache:
        pass  # already rebuilt landscape above
    elif args.rebuild_landscape:
        if build_landscape(["--quiet"]) != 0:
            return 1
    elif not args.skip_landscape_check:
        if build_landscape(["--check", "--quiet"]) != 0:
            return 1

    if build_export() != 0:
        return 1

    problems = audit(EXPORT_HTML)
    if problems:
        print(f"Offline export audit FAILED for {EXPORT_HTML}", file=sys.stderr)
        for problem in problems:
            print(f"  - {problem}", file=sys.stderr)
        return 1

    DIST.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(EXPORT_HTML, DIST_HTML)
    if not DIST_README.exists():
        print(f"Missing {DIST_README}", file=sys.stderr)
        return 1
    build_zip()

    print("Release artifacts:")
    for label, path in (
        ("scenario cache", default_cache_path()),
        ("scenario landscape", default_landscape_path()),
        ("standalone export", EXPORT_HTML),
        ("dist html", DIST_HTML),
        ("zip package", ZIP_PATH),
    ):
        size = path.stat().st_size
        print(f"  - {label:<18} {size:>9,} bytes  ({size / 1024 / 1024:.2f} MB)  {path.relative_to(REPO)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
