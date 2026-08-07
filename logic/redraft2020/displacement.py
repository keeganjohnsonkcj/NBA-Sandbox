"""
Value removed elsewhere (Ripple Effects / Value Removed v2).

When a player is pulled into the Top 3, he never reaches the destination that
actually mattered for him. This module reports that opportunity cost as static
context. It does not re-simulate picks 4-60 and it does not claim what the
displaced franchise does instead.
"""

from __future__ import annotations

from typing import Any, Dict, List, Optional, Sequence

from .data_pack import DataPack

DISPLACEMENT_MODEL = "displacement_context_v2"
TRUST_LABEL = "Internal model assumption"

TIER_WEIGHT = {"high": 3, "medium": 2, "low": 1}
VALUE_TYPES = frozenset(
    {
        "franchise identity reset",
        "lead creation",
        "playoff-fit shooting",
        "second-side scoring",
        "rotation stability",
        "developmental runway",
        "trade-value pathway",
        "defensive identity",
        "low-maintenance role player value",
    }
)
DIRECT_OR_DOWNSTREAM = frozenset({"direct", "downstream"})
CONFIDENCE_BANDS = frozenset({"Medium", "Low"})

EDITABLE_TOP3 = (1, 2, 3)


def _pulled_from_outside_top3(pack: DataPack, player_id: str) -> bool:
    """True when this player's real draft slot was outside picks 1-3."""
    curated = pack.curated_players.get(player_id) or {}
    original = curated.get("original_pick")
    if original is None:
        return False
    return int(original) > 3


def build_displacement_section(
    diff: Dict[str, Any],
    pack: DataPack,
) -> Dict[str, Any]:
    """
    Build the 'value removed elsewhere' payload for a draft diff.

    Always returns a dict. When nothing was pulled from outside the real Top 3,
    entries is empty and the summary says so plainly.
    """
    changes = [
        row
        for row in (diff.get("what_changed") or {}).get("changes") or []
        if row.get("changed")
    ]

    entries: List[Dict[str, Any]] = []
    for row in changes:
        alt_id = row.get("alt_player_id")
        if not alt_id or not _pulled_from_outside_top3(pack, alt_id):
            continue
        note = pack.displacement.get(alt_id)
        curated = pack.curated_players.get(alt_id) or {}
        if not note:
            entries.append(_unmodeled_entry(pack, row, curated))
            continue
        entries.append(_entry_from_note(pack, row, curated, note))

    entries.sort(
        key=lambda e: (
            TIER_WEIGHT.get(e["value_lost_tier"], 0),
            TIER_WEIGHT.get(e.get("lost_value_tier") or "", 0),
            e["to_pick"],
        ),
        reverse=True,
    )

    return {
        "model": DISPLACEMENT_MODEL,
        "entries": entries,
        "summary": _summary(entries),
        "conference_landscape_changes": any(
            e.get("conference_landscape_changes") for e in entries
        ),
        "conferences_touched": sorted(
            {c for e in entries for c in e.get("conferences_touched") or []}
        ),
        "scope_note": (
            "Only picks 1-3 are rewritten. We report what leaves the real-world "
            "destination and stop there — the rest of the draft is not re-simulated."
        ),
        "confidence": "Low",
        "trust_label": TRUST_LABEL,
        "language_note": (
            "Value pulled from reality inside a directional heuristic overlay. "
            "Fallout estimate — not a trade simulator or prediction engine."
        ),
    }


def _entry_from_note(
    pack: DataPack,
    row: Dict[str, Any],
    curated: Dict[str, Any],
    note: Dict[str, Any],
) -> Dict[str, Any]:
    tier = _tier(note)
    to_team_id = row.get("team_id")
    real_team_id = (
        note.get("real_world_team_id")
        or note.get("eventual_team_id")
        or note.get("original_team_id")
    )
    real_team_name = (
        note.get("real_world_team_name")
        or note.get("eventual_team_name")
        or note.get("original_team_name")
        or (pack.team_name_for(real_team_id) if real_team_id else "a real-world destination")
    )
    original_id = note.get("original_team_id")
    eventual_id = note.get("eventual_team_id") or original_id
    directness = note.get("direct_or_downstream")
    if directness not in DIRECT_OR_DOWNSTREAM:
        directness = (
            "downstream"
            if eventual_id and original_id and eventual_id != original_id
            else "direct"
        )

    path_removed = (note.get("path_removed_summary") or "").strip()
    why = (note.get("why_it_mattered") or "").strip()
    value_type = note.get("value_type") or "rotation stability"
    if value_type not in VALUE_TYPES:
        value_type = "rotation stability"
    role = (note.get("real_world_role") or "").strip()
    tags = _tags(note, pack, row["alt_player_id"])
    confidence = note.get("confidence") or "Low"
    if confidence not in CONFIDENCE_BANDS:
        confidence = "Low"

    headline = path_removed or _headline(pack, row, curated, note, tier, real_team_name)
    value_lost = (note.get("value_lost_summary") or "").strip()
    if not value_lost and path_removed:
        value_lost = path_removed

    return {
        "player_id": row["alt_player_id"],
        "player_name": curated.get("name") or row["alt_player_id"],
        "to_pick": int(row.get("pick_number") or 0),
        "to_team_id": to_team_id,
        "to_team_name": pack.team_name_for(to_team_id),
        "original_pick": note.get("original_pick") or curated.get("original_pick"),
        "original_team_id": original_id,
        "original_team_name": note.get("original_team_name"),
        "eventual_team_id": eventual_id,
        "eventual_team_name": note.get("eventual_team_name"),
        "real_world_team_id": real_team_id,
        "real_world_team_name": real_team_name,
        "real_world_role": role,
        "value_type": value_type,
        "lost_value_tier": tier,
        "value_lost_tier": tier,
        "direct_or_downstream": directness,
        "real_world_path": note.get("real_world_path") or "",
        "path_removed_summary": path_removed or headline,
        "value_lost_summary": value_lost,
        "why_it_mattered": why
        or (
            "Within this static fallout estimate, the erased path is directional "
            "context — not proof of a series or title swing."
        ),
        "basketball_value_tags": tags,
        "headline": headline,
        "confidence": confidence,
        "confidence_note": note.get("confidence_note") or "",
        "trust_label": TRUST_LABEL,
        "input_kind": note.get("input_kind") or "mixed_fact_and_assumption",
        "conference_landscape_changes": bool(note.get("conference_landscape_changes")),
        "conferences_touched": list(note.get("conferences_touched") or []),
        "effect_kind": (
            "Downstream displacement — value pulled from a later real-world destination"
            if directness == "downstream"
            else "Direct displacement — value pulled from the original drafting team"
        ),
        "modeled": True,
    }


def _unmodeled_entry(
    pack: DataPack,
    row: Dict[str, Any],
    curated: Dict[str, Any],
) -> Dict[str, Any]:
    to_team_id = row.get("team_id")
    original_team_id = curated.get("original_team_id")
    original_name = curated.get("original_team_name") or (
        pack.team_name_for(original_team_id) if original_team_id else None
    )
    return {
        "player_id": row["alt_player_id"],
        "player_name": curated.get("name") or row["alt_player_id"],
        "to_pick": int(row.get("pick_number") or 0),
        "to_team_id": to_team_id,
        "to_team_name": pack.team_name_for(to_team_id),
        "original_pick": curated.get("original_pick"),
        "original_team_id": original_team_id,
        "original_team_name": original_name,
        "eventual_team_id": original_team_id,
        "eventual_team_name": original_name,
        "real_world_team_id": original_team_id,
        "real_world_team_name": original_name or "a real-world destination",
        "real_world_role": "",
        "value_type": "developmental runway",
        "lost_value_tier": "low",
        "value_lost_tier": "low",
        "direct_or_downstream": "direct",
        "real_world_path": "",
        "path_removed_summary": "Displacement not yet modeled for this player path.",
        "value_lost_summary": (
            "This player leaves his real draft slot, but we have no written "
            "displacement note for him yet."
        ),
        "why_it_mattered": "No hand-authored note. Treat the removed value as unknown.",
        "basketball_value_tags": [],
        "headline": "Displacement not yet modeled",
        "confidence": "Low",
        "confidence_note": "No hand-authored note. Treat the removed value as unknown.",
        "trust_label": TRUST_LABEL,
        "input_kind": "internal_model_assumption",
        "conference_landscape_changes": False,
        "conferences_touched": [],
        "effect_kind": "Displacement effect — value pulled from outside the real Top 3",
        "modeled": False,
    }


def _tier(note: Dict[str, Any]) -> str:
    tier = note.get("lost_value_tier") or note.get("value_lost_tier") or "low"
    return tier if tier in TIER_WEIGHT else "low"


def _tags(note: Dict[str, Any], pack: DataPack, player_id: str) -> List[str]:
    tags = [str(t).strip() for t in (note.get("basketball_value_tags") or []) if t]
    if tags:
        return _dedupe(tags, limit=4)
    # Light enrichment from Basketball Brain archetypes when tags are absent.
    arch = pack.player_archetypes.get(player_id) or {}
    fallback: List[str] = []
    for role in list(arch.get("primary_roles") or [])[:2]:
        fallback.append(str(role))
    for trait in list(arch.get("offensive_traits") or [])[:1]:
        fallback.append(str(trait))
    if note.get("value_type"):
        fallback.append(str(note["value_type"]))
    return _dedupe(fallback, limit=4)


def _dedupe(items: Sequence[str], limit: int = 4) -> List[str]:
    out: List[str] = []
    for item in items:
        clean = str(item).strip()
        if clean and clean not in out:
            out.append(clean)
        if len(out) >= limit:
            break
    return out


def _headline(
    pack: DataPack,
    row: Dict[str, Any],
    curated: Dict[str, Any],
    note: Dict[str, Any],
    tier: str,
    real_team_name: str,
) -> str:
    name = curated.get("name") or row["alt_player_id"]
    lost = _short(real_team_name)
    role = (note.get("real_world_role") or "").strip()
    value_type = (note.get("value_type") or "").strip()
    if role:
        return f"{lost} no longer gets {name} as its {role}."
    if value_type:
        return f"{lost} loses {name}'s {value_type}."
    to_team = _short(pack.team_name_for(row.get("team_id")))
    if tier == "high":
        return f"{to_team} gain {name}; {lost} lose the path that actually mattered"
    if tier == "medium":
        return f"{to_team} gain {name}; {lost} lose a real rotation piece"
    return f"{to_team} gain {name}; {lost} barely notice"


def _short(team_name: Optional[str]) -> str:
    text = str(team_name or "")
    aliases = {
        "Golden State Warriors": "Golden State",
        "Minnesota Timberwolves": "Minnesota",
        "Charlotte Hornets": "Charlotte",
        "Portland Trail Blazers": "Portland",
        "San Antonio Spurs": "San Antonio",
        "Philadelphia 76ers": "Philadelphia",
        "New York Knicks": "New York",
        "Oklahoma City Thunder": "Oklahoma City",
    }
    if text in aliases:
        return aliases[text]
    parts = text.split()
    if len(parts) >= 2 and parts[-1] in {"City", "State"}:
        return " ".join(parts[-2:])
    return parts[-1] if parts else text


def _summary(entries: List[Dict[str, Any]]) -> str:
    if not entries:
        return (
            "Nobody was pulled out of a real-world path. Every alternate pick was "
            "already a real Top 3 selection."
        )
    high = [e for e in entries if e["value_lost_tier"] == "high"]
    teams = sorted(
        {
            _short(e.get("real_world_team_name") or e.get("eventual_team_name") or "")
            for e in entries
            if e.get("real_world_team_name") or e.get("eventual_team_name")
        }
    )
    team_list = ", ".join(t for t in teams if t)
    if high:
        lead = high[0]
        path = (lead.get("path_removed_summary") or "").strip()
        if path:
            base = path.rstrip(".")
            if len(entries) > 1:
                return f"{base}. Value also leaves {team_list}."
            return f"{base}."
        lost = _short(lead.get("real_world_team_name") or "a team")
        base = (
            f"{lead['player_name']} is pulled out of the path that made him matter, "
            f"so {lost} never get it"
        )
        if len(entries) > 1:
            return f"{base}. Value also leaves {team_list}."
        return f"{base}."
    return (
        f"Some real-world value leaves {team_list}, but none of it was "
        f"franchise-defining inside this fallout estimate."
    )
