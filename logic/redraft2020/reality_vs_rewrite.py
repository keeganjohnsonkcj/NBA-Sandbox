"""
Reality vs Rewrite Board v1.

Compact Top 3 comparison of the real 2020 board vs the alternate timeline.
Built from the draft diff + displacement cues. No draft cascade. No win math.
"""

from __future__ import annotations

from typing import Any, Dict, List, Optional

from .data_pack import DataPack
from .scenario import EDITABLE_PICKS

BOARD_MODEL = "reality_vs_rewrite_v1"

MOVEMENT_STAYED = "Stayed at pick"
MOVEMENT_WITHIN = "Moved within Top 3"
MOVEMENT_PULLED = "Pulled into Top 3"
MOVEMENT_DISPLACED = "Displaced from Top 3"

ALLOWED_MOVEMENT = frozenset(
    {MOVEMENT_STAYED, MOVEMENT_WITHIN, MOVEMENT_PULLED, MOVEMENT_DISPLACED}
)

CONTEXT_NOTE = (
    "Picks 4–14 remain real-history context; this MVP does not cascade the rest "
    "of the draft."
)


def build_reality_vs_rewrite(
    diff: Dict[str, Any],
    pack: DataPack,
    displacement: Optional[Dict[str, Any]] = None,
) -> Dict[str, Any]:
    """
    Build a 3-row Reality vs Rewrite board.

    Uses the full draft-diff change rows (including unchanged picks). Report
    `what_changed.changes` stays changed-picks-only for schema rules.
    """
    raw_rows = list((diff.get("what_changed") or {}).get("changes") or [])
    by_pick = {int(r["pick_number"]): r for r in raw_rows if r.get("pick_number")}

    alt_by_pick: Dict[int, str] = {}
    for n in EDITABLE_PICKS:
        row = by_pick.get(n) or {}
        alt_by_pick[n] = row.get("alt_player_id") or pack.reality(n)["player_id"]

    alt_top3_ids = set(alt_by_pick.values())
    real_top3_ids = {pack.reality(n)["player_id"] for n in EDITABLE_PICKS}
    real_pick_for = {
        pack.reality(n)["player_id"]: n for n in EDITABLE_PICKS
    }

    ripple_by_player = _ripple_cues(displacement)

    rows: List[Dict[str, Any]] = []
    for n in EDITABLE_PICKS:
        slot = pack.pick_slot(n)
        real = pack.reality(n)
        row = by_pick.get(n) or {}
        real_id = row.get("real_player_id") or real["player_id"]
        alt_id = row.get("alt_player_id") or real_id
        changed = bool(row.get("changed")) if row else alt_id != real_id

        alt_cue = _alt_movement_cue(
            pick_number=n,
            alt_id=alt_id,
            changed=changed,
            real_top3_ids=real_top3_ids,
            real_pick_for=real_pick_for,
            pack=pack,
        )
        real_cue = _real_player_cue(
            real_id=real_id,
            changed=changed,
            alt_top3_ids=alt_top3_ids,
            alt_by_pick=alt_by_pick,
        )

        rows.append(
            {
                "pick_number": n,
                "team_id": slot["team_id"],
                "team_name": slot["team_name"],
                "team_short": _short_team(slot["team_name"]),
                "real_player_id": real_id,
                "real_player_name": pack.player_name(real_id),
                "alt_player_id": alt_id,
                "alt_player_name": pack.player_name(alt_id),
                "changed": changed,
                "status_label": "Changed" if changed else "Unchanged",
                "movement_cue": alt_cue,
                "real_player_cue": real_cue,
                "ripple_cue": ripple_by_player.get(alt_id) if changed else None,
            }
        )

    changed_count = sum(1 for r in rows if r["changed"])
    return {
        "model": BOARD_MODEL,
        "label": "Reality vs Rewrite",
        "subtitle": "Top 3 Comparison",
        "reality_label": "Real 2020 Board",
        "timeline_label": "Your Timeline",
        "summary": _summary(changed_count),
        "context_note": CONTEXT_NOTE,
        "rows": rows,
        "changed_count": changed_count,
        "unchanged_count": len(rows) - changed_count,
    }


def _alt_movement_cue(
    *,
    pick_number: int,
    alt_id: str,
    changed: bool,
    real_top3_ids: set,
    real_pick_for: Dict[str, int],
    pack: DataPack,
) -> str:
    if not changed:
        return MOVEMENT_STAYED
    real_pick = real_pick_for.get(alt_id)
    if real_pick is not None:
        if real_pick == pick_number:
            return MOVEMENT_STAYED
        return MOVEMENT_WITHIN
    curated = pack.curated_players.get(alt_id) or {}
    original = curated.get("original_pick")
    if original is not None and int(original) > 3:
        return MOVEMENT_PULLED
    if alt_id not in real_top3_ids:
        return MOVEMENT_PULLED
    return MOVEMENT_WITHIN


def _real_player_cue(
    *,
    real_id: str,
    changed: bool,
    alt_top3_ids: set,
    alt_by_pick: Dict[int, str],
) -> Optional[str]:
    if not changed:
        return None
    if real_id not in alt_top3_ids:
        return MOVEMENT_DISPLACED
    # Still in the alternate Top 3, but not at this pick.
    for pick, pid in alt_by_pick.items():
        if pid == real_id:
            return MOVEMENT_WITHIN
    return MOVEMENT_DISPLACED


def _ripple_cues(displacement: Optional[Dict[str, Any]]) -> Dict[str, str]:
    out: Dict[str, str] = {}
    for entry in (displacement or {}).get("entries") or []:
        pid = entry.get("player_id")
        if not pid:
            continue
        team = (
            entry.get("real_world_team_name")
            or entry.get("eventual_team_name")
            or entry.get("original_team_name")
            or "a real-world destination"
        )
        short = _short_team(team)
        out[pid] = f"Ripple details below: {short} path removed"
    return out


def _summary(changed_count: int) -> str:
    if changed_count <= 0:
        return "Your timeline matches the real 2020 Top 3 — no alternate rewrite."
    if changed_count == 1:
        return "One Top 3 pick diverges from the real 2020 board."
    return f"{changed_count} Top 3 picks diverge from the real 2020 board."


def _short_team(team_name: str) -> str:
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
        "Los Angeles Lakers": "L.A. Lakers",
        "Los Angeles Clippers": "L.A. Clippers",
    }
    if text in aliases:
        return aliases[text]
    parts = text.split()
    if len(parts) >= 2 and parts[-1] in {"City", "State"}:
        return " ".join(parts[-2:])
    return parts[-1] if parts else text
