"""Optional private packs. A clean Git checkout must build without them."""

from pathlib import Path

BEYOND_DRAFT = "data/reality/2020/reality-beyond-rewrite.json"
CALCULATOR = "tools/cap_calculator.py"
FINANCE = (
    CALCULATOR,
    "knowledge/contracts/haliburton-contracts.csv",
    "knowledge/cap-rules/season-thresholds.json",
    "knowledge/contracts/team-payrolls.json",
    "knowledge/contracts/step5-team-payrolls.json",
    "knowledge/transactions/haliburton-cap-events.json",
    "knowledge/transactions/step5-cap-events.json",
)
CASES = "what_if_app/cases.json"
CASE_CODE = ("what_if_app/cases.py", "what_if_app/__init__.py")
SCENARIOS = "scenarios"
MITCHELL = ("app/static/trade-timeline.js", "data/trade-timeline/2017/sources.md")
TASTE = "taste/TASTE.md"
HEROES = "evals/golden/redraft-heroes.json"
EXCERPTS = ("evals/golden/pau-gasol-excerpt.md", "evals/golden/harden-adams-excerpt.md")
PRIVATE_MARKERS = FINANCE + CASE_CODE + (CASES, BEYOND_DRAFT, TASTE, HEROES) + MITCHELL + EXCERPTS


def present(root, path):
    target = Path(root) / path
    if target.is_symlink():
        return False
    return target.is_file() or target.is_dir()


def missing(root, paths):
    return [path for path in paths if not present(root, path)]


def private_pack(root):
    return not missing(root, PRIVATE_MARKERS)


def skip(store, label, paths):
    absent = missing(store.root, paths)
    if not absent:
        return False
    store.issue("missing_resource", None, f"{label} not present: " + ", ".join(absent))
    return True
