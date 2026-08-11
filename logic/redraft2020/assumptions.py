"""Transparent assumption layer — locked MVP manifesto (no AI, no exceptions)."""

from __future__ import annotations

from typing import Any, Dict, List


def get_assumption_manifesto() -> Dict[str, Any]:
    """Return the locked Redraft Lab: 2020 assumption manifesto."""
    items: List[Dict[str, str]] = [
        {
            "id": "umbrella",
            "statement": "NBA Sandbox is the internal umbrella vision; this branch is Redraft Lab: 2020 only.",
        },
        {
            "id": "mode",
            "statement": "Top 3 Rewrite only — Lottery and other years are out of MVP scope.",
        },
        {
            "id": "fixed_order",
            "statement": "Draft order / team slots stay fixed to real 2020 pick holders.",
        },
        {
            "id": "editable_picks",
            "statement": "Only picks 1–3 are editable; picks 4–14 are read-only historical context.",
        },
        {
            "id": "player_pool",
            "statement": "Selectable players for picks 1–3 come only from the curated 15-player 2020 board.",
        },
        {
            "id": "horizon_dossier",
            "statement": "Core dossier prose is anchored through the end of the 2022–23 NBA season.",
        },
        {
            "id": "horizon_standings",
            "statement": (
                "Standings fallout covers 2020-21 through 2024-25: 2024-25 is the "
                "source-backed baseline; 2020-21 through 2023-24 are unverified "
                "provisional baselines; adjusted tables are modeled outputs."
            ),
        },
        {
            "id": "horizon_editorial_consequence",
            "statement": (
                "Editorial and historical-consequence context may reference dated "
                "real events through the 2026 offseason. This does not add 2025-26 "
                "win deltas, standings, injuries, rotations, or title odds."
            ),
        },
        {
            "id": "stay_with_drafter",
            "statement": "Any player placed via the rewrite remains with that drafting team through the standings horizon — no exceptions in this model.",
        },
        {
            "id": "win_delta_model",
            "statement": "Win changes use transparent_win_delta_v1 (archetype + fit + opportunity + season curve) — labeled ranges, not precise forecasts.",
        },
        {
            "id": "unaffected_teams",
            "statement": (
                "Teams not involved in the Top 3 rewrite keep baseline win totals; "
                "only relative seeds may move. Adjusted standings are modeled outputs."
            ),
        },
        {
            "id": "no_trades_ui",
            "statement": "Trades and salary-cap modeling are not part of the rewrite UI or this diff layer.",
        },
        {
            "id": "no_simulation_engine",
            "statement": "This is a deterministic draft diff + humble standings overlay — not a full season simulation engine.",
        },
    ]
    return {
        "layer": "assumption",
        "branch": "redraft-lab-2020",
        "items": items,
        "statements": [item["statement"] for item in items],
    }
