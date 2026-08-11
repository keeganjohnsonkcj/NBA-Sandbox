"""Data-backed pairwise lead preferences (human calibration).

Preferences reorder only the named pair when both are lead-eligible.
Scores remain unchanged and inspectable. Selection notes record the judgment.
"""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any, Dict, List, Optional, Sequence, Tuple


def default_pairwise_preferences_path(repo_root: Optional[Path] = None) -> Path:
    root = repo_root or Path(__file__).resolve().parents[2]
    return (
        root
        / "data"
        / "teams"
        / "intelligence"
        / "calibration"
        / "pairwise-preferences-v1.json"
    )


def load_pairwise_preferences(repo_root: Optional[Path] = None) -> Dict[str, Any]:
    path = default_pairwise_preferences_path(repo_root)
    if not path.exists():
        return {"model_version": "pairwise_preferences_v1", "preferences": []}
    return json.loads(path.read_text(encoding="utf-8"))


def validate_pairwise_preferences(doc: Dict[str, Any]) -> List[str]:
    errors: List[str] = []
    prefs = doc.get("preferences")
    if not isinstance(prefs, list):
        return ["pairwise preferences must be a list"]
    seen: set = set()
    for row in prefs:
        if not isinstance(row, dict):
            errors.append("preference row must be an object")
            continue
        pid = str(row.get("preference_id") or "")
        if not pid:
            errors.append("preference missing preference_id")
            continue
        if pid in seen:
            errors.append(f"duplicate preference_id: {pid}")
        seen.add(pid)
        for key in (
            "winner_candidate_id",
            "loser_candidate_id",
            "calibration_version",
            "human_source",
            "rationale",
            "status",
        ):
            if not row.get(key):
                errors.append(f"{pid}: missing {key}")
        if row.get("winner_candidate_id") == row.get("loser_candidate_id"):
            errors.append(f"{pid}: winner and loser cannot match")
        if row.get("scores_remain_visible") is not True:
            errors.append(f"{pid}: scores_remain_visible must be true")
        if row.get("affects_relative_order_only") is not True:
            errors.append(f"{pid}: affects_relative_order_only must be true")
        cond = row.get("triggering_condition") or {}
        if not isinstance(cond, dict) or not cond.get("type"):
            errors.append(f"{pid}: triggering_condition.type required")
    return errors


def _condition_matches(pref: Dict[str, Any], winner: Dict[str, Any], loser: Dict[str, Any]) -> bool:
    cond = pref.get("triggering_condition") or {}
    ctype = str(cond.get("type") or "")
    if ctype != "both_lead_eligible":
        return False
    if not winner.get("lead_eligible", True) or not loser.get("lead_eligible", True):
        return False
    for field, expected in (cond.get("requires_loser_field_equals") or {}).items():
        if loser.get(field) != expected:
            return False
    for field, expected in (cond.get("requires_winner_field_equals") or {}).items():
        if winner.get(field) != expected:
            return False
    return True


def apply_pairwise_preferences(
    lead: Dict[str, Any],
    pool: Sequence[Dict[str, Any]],
    preferences_doc: Optional[Dict[str, Any]] = None,
) -> Tuple[Dict[str, Any], List[str]]:
    """If the current lead is the pairwise loser, promote the winner without changing scores."""
    doc = preferences_doc if preferences_doc is not None else load_pairwise_preferences()
    notes: List[str] = []
    by_id = {str(c.get("candidate_id") or ""): c for c in pool if c.get("candidate_id")}
    current = dict(lead)
    for pref in doc.get("preferences") or []:
        if str(pref.get("status") or "") != "active":
            continue
        winner_id = str(pref.get("winner_candidate_id") or "")
        loser_id = str(pref.get("loser_candidate_id") or "")
        winner = by_id.get(winner_id)
        loser = by_id.get(loser_id)
        if not winner or not loser:
            continue
        if not _condition_matches(pref, winner, loser):
            continue
        # Only resolve this named collision; do not defeat unrelated leaders.
        if str(current.get("candidate_id") or "") != loser_id:
            continue
        promoted = dict(winner)
        # Preserve inspectable scores on both candidates; do not mutate totals.
        promoted["pairwise_calibration"] = {
            "preference_id": pref.get("preference_id"),
            "winner_candidate_id": winner_id,
            "loser_candidate_id": loser_id,
            "winner_score": winner.get("total_score"),
            "loser_score": loser.get("total_score"),
            "scores_remain_visible": True,
            "affects_relative_order_only": True,
            "rationale": pref.get("rationale"),
        }
        note = str(
            pref.get("selection_note")
            or (
                f"Human pairwise calibration: {winner_id} ranks above {loser_id}; "
                "scores unchanged."
            )
        )
        notes.append(note)
        existing = list(current.get("selection_notes") or [])
        promoted["selection_notes"] = existing + notes
        promoted["invariant_applied"] = bool(current.get("invariant_applied"))
        current = promoted
    return current, notes
