"""Deterministic draft diff — alternate Top 3 vs real 2020 Top 3."""

from __future__ import annotations

from typing import Any, Dict, List

from .assumptions import get_assumption_manifesto
from .data_pack import DataPack
from .scenario import EDITABLE_PICKS, READONLY_PICKS


def compute_draft_diff(
    normalized_scenario: Dict[str, Any],
    pack: DataPack,
    *,
    warnings: List[str] | None = None,
    errors: List[str] | None = None,
) -> Dict[str, Any]:
    """
    Compare alternate picks 1–3 to reality.

    Output is deterministic and code-authored (never LLM).
    """
    warnings = list(warnings or [])
    errors = list(errors or [])

    alt_by_pick = {
        int(row["pick_number"]): row["player_id"]
        for row in normalized_scenario["selections"]
    }

    change_rows: List[Dict[str, Any]] = []
    unchanged_pick_numbers: List[int] = []
    teams_affected: List[str] = []
    players_moved: List[Dict[str, Any]] = []
    players_lost: List[Dict[str, Any]] = []

    real_top3_ids = {n: pack.reality(n)["player_id"] for n in EDITABLE_PICKS}

    for n in EDITABLE_PICKS:
        slot = pack.pick_slot(n)
        real = pack.reality(n)
        alt_id = alt_by_pick[n]
        changed = alt_id != real["player_id"]
        row = {
            "pick_number": n,
            "team_id": slot["team_id"],
            "team_name": slot["team_name"],
            "real_player_id": real["player_id"],
            "real_player_name": real["player_name"],
            "alt_player_id": alt_id,
            "alt_player_name": pack.player_name(alt_id),
            "changed": changed,
            "layer": "fact",
        }
        change_rows.append(row)
        if changed:
            teams_affected.append(slot["team_id"])
            players_lost.append(
                {
                    "team_id": slot["team_id"],
                    "team_name": slot["team_name"],
                    "pick_number": n,
                    "player_id": real["player_id"],
                    "player_name": real["player_name"],
                    "note": "Team no longer receives this player at this pick vs real life.",
                }
            )
        else:
            unchanged_pick_numbers.append(n)

    # Players who land on a different pick than their real original Top-3 slot,
    # or enter Top 3 from outside real Top 3.
    for n in EDITABLE_PICKS:
        alt_id = alt_by_pick[n]
        real_pick_for_player = next(
            (rp for rp, pid in real_top3_ids.items() if pid == alt_id),
            None,
        )
        curated = pack.curated_players.get(alt_id, {})
        original_pick = curated.get("original_pick")
        if real_pick_for_player == n and alt_id == real_top3_ids[n]:
            continue
        players_moved.append(
            {
                "player_id": alt_id,
                "player_name": pack.player_name(alt_id),
                "to_pick": n,
                "to_team_id": pack.pick_slot(n)["team_id"],
                "to_team_name": pack.pick_slot(n)["team_name"],
                "from_real_top3_pick": real_pick_for_player,
                "original_draft_pick": original_pick,
                "original_team_id": curated.get("original_team_id"),
            }
        )

    # Read-only context snapshot (always real life; never mutated by scenario)
    readonly_context = []
    for n in READONLY_PICKS:
        slot = pack.pick_slot(n)
        real = pack.reality(n)
        readonly_context.append(
            {
                "pick_number": n,
                "team_id": slot["team_id"],
                "team_name": slot["team_name"],
                "player_id": real["player_id"],
                "player_name": real["player_name"],
                "changed": False,
                "layer": "fact",
            }
        )

    manifesto = get_assumption_manifesto()

    fact_metadata = [
        {
            "id": "real_top3",
            "statement": "Real 2020 picks 1–3 are loaded from the static reality data pack.",
        },
        {
            "id": "readonly_4_14",
            "statement": "Picks 4–14 remain unchanged real outcomes (read-only context).",
        },
        {
            "id": "fixed_slots",
            "statement": "Team slots for each pick number are fixed to draft-night holders in the static pack.",
        },
        {
            "id": "diff_deterministic",
            "statement": "This draft diff is computed in code from scenario vs reality — not model-authored.",
        },
    ]

    what_changed = {
        "changes": change_rows,
        "unchanged_pick_numbers": unchanged_pick_numbers,
        "changed_pick_numbers": [r["pick_number"] for r in change_rows if r["changed"]],
        "readonly_context_unchanged": True,
        "readonly_picks": readonly_context,
    }

    return {
        "ok": len(errors) == 0,
        "branch": "redraft-lab-2020",
        "ui_title": "Redraft Lab: 2020",
        "mode": "top3",
        "year": 2020,
        "scenario_id": normalized_scenario.get("scenario_id"),
        "scenario": normalized_scenario,
        "what_changed": what_changed,
        "teams_affected": teams_affected,
        "teams_affected_count": len(teams_affected),
        "players_moved": players_moved,
        "players_lost_by_original_teams": players_lost,
        "validation": {
            "errors": errors,
            "warnings": warnings,
        },
        "fact_metadata": fact_metadata,
        "assumption_metadata": manifesto,
        "layers": {
            "facts": [f["statement"] for f in fact_metadata],
            "assumptions": manifesto["statements"],
            "speculation": [],
        },
    }
