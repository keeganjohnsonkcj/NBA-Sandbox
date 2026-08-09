"""Scenario builder — validate and normalize a Top 3 Rewrite."""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any, Dict, List, Optional, Tuple

from .data_pack import DataPack

EDITABLE_PICKS = (1, 2, 3)
READONLY_PICKS = tuple(range(4, 15))
ALLOWED_MODE = "top3"
ALLOWED_YEAR = 2020


@dataclass
class ValidationResult:
    ok: bool
    errors: List[str] = field(default_factory=list)
    warnings: List[str] = field(default_factory=list)
    normalized_scenario: Optional[Dict[str, Any]] = None


def _as_selections(raw: Dict[str, Any]) -> List[Dict[str, Any]]:
    if "selections" in raw and raw["selections"] is not None:
        return list(raw["selections"])

    # Convenience shape: {"pick_1": "player-id", ...}
    selections = []
    for n in EDITABLE_PICKS:
        key = f"pick_{n}"
        if key in raw:
            selections.append({"pick_number": n, "player_id": raw[key]})
    return selections


def validate_top3_scenario(
    raw_scenario: Dict[str, Any],
    pack: DataPack,
) -> ValidationResult:
    """
    Validate a Top 3 Rewrite scenario against the static data pack.

    Rules:
    - picks 1–3 must be filled
    - only picks 1–3 are editable (reject attempts to set 4–14)
    - players must be on the curated board
    - no duplicate players among 1–3
    - read-only 4–14 are never part of the scenario mutations
    """
    errors: List[str] = []
    warnings: List[str] = []

    mode = raw_scenario.get("mode", ALLOWED_MODE)
    year = raw_scenario.get("year", ALLOWED_YEAR)

    if mode != ALLOWED_MODE:
        errors.append(f"Unsupported mode '{mode}'. MVP allows only '{ALLOWED_MODE}'.")
    if year != ALLOWED_YEAR:
        errors.append(f"Unsupported year '{year}'. MVP allows only {ALLOWED_YEAR}.")

    # Reject explicit attempts to rewrite read-only picks.
    for key, value in raw_scenario.items():
        if isinstance(key, str) and key.startswith("pick_"):
            try:
                n = int(key.split("_", 1)[1])
            except ValueError:
                continue
            if n in READONLY_PICKS:
                errors.append(
                    f"Pick {n} is read-only historical context and cannot be set in a Top 3 scenario."
                )
            elif n not in EDITABLE_PICKS and key.startswith("pick_"):
                if n > 14 or n < 1:
                    errors.append(f"Pick {n} is outside MVP editor scope (1–3 editable, 4–14 read-only).")

    selections = _as_selections(raw_scenario)
    if "selections" in raw_scenario:
        for row in raw_scenario.get("selections") or []:
            n = row.get("pick_number")
            if n in READONLY_PICKS:
                errors.append(
                    f"Pick {n} is read-only historical context and cannot appear in selections."
                )
            elif n not in EDITABLE_PICKS and n is not None:
                errors.append(
                    f"Pick {n} is not editable in MVP. Only picks 1–3 may be rewritten."
                )

    by_pick: Dict[int, str] = {}
    for row in selections:
        try:
            n = int(row["pick_number"])
        except (KeyError, TypeError, ValueError):
            errors.append(f"Invalid selection row (missing pick_number): {row!r}")
            continue
        player_id = row.get("player_id")
        if not player_id or not isinstance(player_id, str):
            errors.append(f"Pick {n} is missing a valid player_id.")
            continue
        if n in by_pick:
            errors.append(f"Duplicate selection entry for pick {n}.")
            continue
        by_pick[n] = player_id.strip()

    for n in EDITABLE_PICKS:
        if n not in by_pick:
            errors.append(f"Pick {n} must be filled.")

    # Curated board + duplicates
    seen_players = {}
    for n, player_id in sorted(by_pick.items()):
        if n not in EDITABLE_PICKS:
            continue
        if player_id not in pack.curated_player_ids:
            errors.append(
                f"Player '{player_id}' on pick {n} is not on the curated 2020 board."
            )
            continue
        if player_id in seen_players:
            errors.append(
                f"Duplicate player '{player_id}' on picks {seen_players[player_id]} and {n}."
            )
        else:
            seen_players[player_id] = n

    # Data-pack verification warnings (do not block diff)
    unverified_players = [
        pid
        for pid in seen_players
        if not pack.curated_players.get(pid, {}).get("verified", False)
    ]
    if unverified_players:
        warnings.append(
            "Selected curated-board rows remain verified=false "
            f"({len(unverified_players)} selected player(s)): identity fields "
            "(name / original pick / drafting team) are source-backed reviewed "
            "static inputs, but archetype tags, pre-draft profiles, and outcome "
            "summaries are internal model assumptions."
        )
    if pack.pack_meta.get("verification_status") != "hand-verified":
        warnings.append(
            f"Data pack verification_status="
            f"{pack.pack_meta.get('verification_status', 'unknown')}; "
            "baseline draft facts and 2024–25 standings are reviewed static "
            "inputs; 2020–21 through 2023–24 standings are unverified "
            "provisional baselines; impact scores, fit tags, displacement "
            "judgments, and fallout estimates remain internal model assumptions."
        )

    if errors:
        return ValidationResult(ok=False, errors=errors, warnings=warnings)

    normalized = {
        "scenario_id": raw_scenario.get("scenario_id") or "anonymous-top3",
        "mode": ALLOWED_MODE,
        "year": ALLOWED_YEAR,
        "selections": [
            {
                "pick_number": n,
                "player_id": by_pick[n],
                "player_name": pack.player_name(by_pick[n]),
                "team_id": pack.pick_slot(n)["team_id"],
                "team_name": pack.pick_slot(n)["team_name"],
            }
            for n in EDITABLE_PICKS
        ],
        "readonly_picks_note": "Picks 4–14 remain real 2020 outcomes and are not part of this scenario.",
    }

    # Identical-to-reality warning
    if all(
        by_pick[n] == pack.reality(n)["player_id"] for n in EDITABLE_PICKS
    ):
        warnings.append("Alternate Top 3 matches real life exactly — draft diff will show no changes.")

    return ValidationResult(
        ok=True,
        errors=[],
        warnings=warnings,
        normalized_scenario=normalized,
    )


def require_valid_scenario(
    raw_scenario: Dict[str, Any],
    pack: DataPack,
) -> Tuple[Dict[str, Any], List[str]]:
    """Return (normalized_scenario, warnings) or raise ValueError with errors."""
    result = validate_top3_scenario(raw_scenario, pack)
    if not result.ok or result.normalized_scenario is None:
        raise ValueError("; ".join(result.errors) or "Invalid scenario")
    return result.normalized_scenario, result.warnings
