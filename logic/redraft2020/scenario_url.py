"""
Compact, durable URL tokens for cached Top 3 scenarios.

The public query value is the three stable player ids in pick order,
joined by `.` — not display names and not the full report payload.

Canonical cache keys remain `p1=id|p2=id|p3=id`. This module only
translates between that key and the shorter query token.
"""

from __future__ import annotations

import re
from typing import List, Optional, Sequence

from .scenario_cache import parse_scenario_key, scenario_key

QUERY_PARAM = "s"
COMPACT_SEPARATOR = "."
PLAYER_ID_RE = re.compile(r"^[a-z0-9]+(?:-[a-z0-9]+)*$")


def compact_token_from_player_ids(player_ids: Sequence[str]) -> str:
    ids = [str(player_id or "").strip() for player_id in player_ids]
    if len(ids) != 3:
        raise ValueError(f"A compact scenario token needs exactly 3 player ids, got {len(ids)}.")
    if any(not PLAYER_ID_RE.match(player_id) for player_id in ids):
        raise ValueError(f"Player ids are not URL-safe: {ids!r}")
    if len(set(ids)) != 3:
        raise ValueError(f"Compact scenario token cannot contain duplicates: {ids!r}")
    return COMPACT_SEPARATOR.join(ids)


def compact_token_from_scenario_key(key: str) -> str:
    return compact_token_from_player_ids(parse_scenario_key(key))


def player_ids_from_compact_token(token: str) -> List[str]:
    raw = str(token or "").strip()
    if not raw:
        raise ValueError("Empty compact scenario token.")
    parts = raw.split(COMPACT_SEPARATOR)
    if len(parts) != 3:
        raise ValueError(f"Malformed compact scenario token: {token!r}")
    if any(not PLAYER_ID_RE.match(part) for part in parts):
        raise ValueError(f"Malformed compact scenario token: {token!r}")
    if len(set(parts)) != 3:
        raise ValueError(f"Compact scenario token cannot contain duplicates: {token!r}")
    return parts


def scenario_key_from_compact_token(token: str) -> str:
    return scenario_key(player_ids_from_compact_token(token))


def try_player_ids_from_compact_token(token: str) -> Optional[List[str]]:
    try:
        return player_ids_from_compact_token(token)
    except ValueError:
        return None
