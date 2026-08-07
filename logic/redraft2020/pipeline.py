"""Orchestrate: load pack → validate scenario → deterministic draft diff."""

from __future__ import annotations

from pathlib import Path
from typing import Any, Dict, Optional

from .data_pack import load_data_pack
from .draft_diff import compute_draft_diff
from .scenario import validate_top3_scenario


def build_draft_diff_from_scenario(
    raw_scenario: Dict[str, Any],
    data_root: Optional[Path] = None,
) -> Dict[str, Any]:
    """
    Full MVP logic slice entrypoint.

    Always returns a dict. If validation fails, ok=False and errors are populated;
    what_changed is omitted.
    """
    pack = load_data_pack(data_root)
    validation = validate_top3_scenario(raw_scenario, pack)

    if not validation.ok or validation.normalized_scenario is None:
        return {
            "ok": False,
            "branch": "redraft-lab-2020",
            "ui_title": "Redraft Lab: 2020",
            "mode": raw_scenario.get("mode", "top3"),
            "year": raw_scenario.get("year", 2020),
            "scenario_id": raw_scenario.get("scenario_id"),
            "validation": {
                "errors": validation.errors,
                "warnings": validation.warnings,
            },
            "what_changed": None,
            "teams_affected": [],
            "players_moved": [],
            "players_lost_by_original_teams": [],
            "fact_metadata": [],
            "assumption_metadata": None,
            "layers": {"facts": [], "assumptions": [], "speculation": []},
        }

    return compute_draft_diff(
        validation.normalized_scenario,
        pack,
        warnings=validation.warnings,
        errors=validation.errors,
    )
