"""
Accessors for the static knowledge layer (impact model, fit tags, timelines,
thresholds, draft consensus).

Everything here reads from the local data pack. Nothing here calls a network,
an LLM, or a stats library. Every accessor degrades to a neutral default so a
missing knowledge row can never crash a report.
"""

from __future__ import annotations

from typing import Any, Dict, List, Optional

from .data_pack import DataPack

KNOWLEDGE_MODEL_ID = "static_knowledge_layer_v1"

# Fallback peak win impact when a player has no impact-model row.
# Mirrors the original archetype-tag heuristic so old behaviour still works.
FALLBACK_TIER_PEAK = {"A": 7, "B": 4, "C": 2, "D": 0}

A_TAGS = frozenset(
    {
        "primary-option-upside",
        "lead-playmaker",
        "connector-star",
        "speed-scorer",
        "shot-creator",
        "on-ball-creator",
    }
)
B_TAGS = frozenset(
    {
        "secondary-creator",
        "movement-shooter",
        "pass-first-creator",
        "two-way-wing",
        "3-and-d-wing",
        "rim-protector",
        "athletic-scorer",
    }
)

# Rookie-season scaling. The base season curve assumes an average rookie; this
# lets a genuinely ready rookie land sooner and a project land later.
ROOKIE_IMPACT_CURVE = {"high": 0.55, "moderate": 0.40, "low": 0.25}
DEFAULT_ROOKIE_CURVE = 0.40

OUTCOME_TIER_LABELS = {
    "A": "franchise-defining",
    "B": "high-end starter",
    "C": "rotation piece",
    "D": "did not stick",
}


def archetype_tier(player: Dict[str, Any]) -> str:
    """Legacy archetype-tag tier, used when no impact-model row exists."""
    tags = set(player.get("archetype_tags") or [])
    if tags & A_TAGS:
        return "A"
    if tags & B_TAGS:
        return "B"
    return "C"


def player_model(pack: DataPack, player_id: str) -> Dict[str, Any]:
    """Impact-model row for a player, or a neutral fallback row."""
    row = pack.player_impact.get(player_id)
    if row:
        return row
    curated = pack.curated_players.get(player_id) or {}
    tier = archetype_tier(curated)
    return {
        "player_id": player_id,
        "impact_tier": tier,
        "rookie_year_impact": "moderate",
        "five_year_outcome_tier": "unmodeled",
        "second_contract_status": "unknown",
        "current_league_value_status": "unknown",
        "scores": {"creation": 5, "shooting": 5, "defense": 5, "identity": 5},
        "franchise_identity_value": 5,
        "peak_win_impact": FALLBACK_TIER_PEAK.get(tier, 2),
        "why_this_mattered": "",
        "five_year_note": "",
        "sources": [],
        "verified": False,
        "fallback": True,
    }


def peak_win_impact(pack: DataPack, player_id: str) -> int:
    model = player_model(pack, player_id)
    value = model.get("peak_win_impact")
    if value is None:
        value = FALLBACK_TIER_PEAK.get(model.get("impact_tier") or "C", 2)
    return max(0, min(int(value), 8))


def rookie_curve(pack: DataPack, player_id: str) -> float:
    model = player_model(pack, player_id)
    return ROOKIE_IMPACT_CURVE.get(
        model.get("rookie_year_impact") or "", DEFAULT_ROOKIE_CURVE
    )


def franchise_identity_value(pack: DataPack, player_id: str) -> int:
    model = player_model(pack, player_id)
    return int(model.get("franchise_identity_value") or 0)


def player_scores(pack: DataPack, player_id: str) -> Dict[str, int]:
    scores = (player_model(pack, player_id).get("scores") or {}).copy()
    for key in ("creation", "shooting", "defense", "identity"):
        scores.setdefault(key, 5)
    return {k: int(v) for k, v in scores.items()}


def dominant_skill(pack: DataPack, player_id: str) -> str:
    """Which of the four score axes most defines this player."""
    scores = player_scores(pack, player_id)
    labels = {
        "creation": "creation",
        "shooting": "shooting",
        "defense": "defense",
        "identity": "franchise identity",
    }
    best = max(("creation", "shooting", "defense"), key=lambda k: scores[k])
    return labels[best]


def skill_gap(pack: DataPack, alt_id: str, real_id: str) -> Dict[str, int]:
    """Per-axis difference between the alternate pick and the real pick."""
    alt = player_scores(pack, alt_id)
    real = player_scores(pack, real_id)
    return {key: alt[key] - real[key] for key in alt}


def largest_skill_swing(pack: DataPack, alt_id: str, real_id: str) -> Dict[str, Any]:
    gap = skill_gap(pack, alt_id, real_id)
    axis = max(gap, key=lambda k: abs(gap[k]))
    return {"axis": axis, "delta": gap[axis], "all": gap}


def player_fit_tags(pack: DataPack, player_id: str) -> List[str]:
    """
    Translate impact-model scores into the shared team fit vocabulary.

    Deriving these instead of hand-listing them keeps the fit language honest:
    if a player's scores change, his fit tags change with them.
    """
    scores = player_scores(pack, player_id)
    model = player_model(pack, player_id)
    curated = pack.curated_players.get(player_id) or {}
    position = (curated.get("position") or "").upper()
    archetypes = " ".join(curated.get("archetype_tags") or []).lower()
    is_big = position in {"C", "PF"}

    tags: List[str] = []
    if scores["creation"] >= 7:
        tags.append("on-ball-creation")
    elif scores["creation"] >= 5:
        tags.append("secondary-creation")
    if scores["shooting"] >= 7:
        tags.append("off-ball-shooting")
        if "movement" in archetypes or "shot-maker" in archetypes:
            tags.append("movement-shooting")
    if scores["defense"] >= 7:
        tags.append("rim-protection" if is_big else "point-of-attack-defense")
    if position in {"SF", "PF"} or "wing" in archetypes:
        tags.append("wing-size")
    if scores["creation"] <= 2 and scores["shooting"] <= 5:
        tags.append("low-usage-finishing")

    rookie = model.get("rookie_year_impact")
    if rookie == "high":
        tags.append("immediate-contributor")
    elif rookie == "low":
        tags.append("long-runway-project")

    return tags


def fit_score(pack: DataPack, player_id: str, team_id: str) -> Dict[str, Any]:
    """
    How well a player's derived fit tags match what a team wanted.

    Returns the raw bonus (-2..+2) plus the matched tags so the UI can explain
    itself instead of showing an unexplained number.
    """
    fit = team_fit(pack, team_id)
    tags = set(player_fit_tags(pack, player_id))
    wants = set(fit.get("wants") or [])
    avoids = set(fit.get("avoids") or [])
    matched = sorted(tags & wants)
    clashed = sorted(tags & avoids)
    bonus = max(-2, min(2, len(matched) - len(clashed)))
    return {
        "bonus": bonus,
        "matched_wants": matched,
        "matched_avoids": clashed,
        "player_tags": sorted(tags),
        "has_team_row": not fit.get("fallback"),
    }


def team_fit(pack: DataPack, team_id: str) -> Dict[str, Any]:
    row = pack.team_fit_tags.get(team_id)
    if row:
        return row
    return {
        "team_id": team_id,
        "wants": [],
        "tolerates": [],
        "avoids": [],
        "fit_note": "",
        "fallback": True,
    }


def team_timeline(pack: DataPack, team_id: str) -> Dict[str, Any]:
    row = pack.team_timelines.get(team_id)
    if row:
        return row
    return {
        "team_id": team_id,
        "window_2020": "unmodeled",
        "window_2025": "unmodeled",
        "identity_2020": "",
        "identity_2025": "",
        "arc_note": "",
        "fallback": True,
    }


def season_thresholds(pack: DataPack, season_id: str, conference: str) -> Dict[str, Any]:
    """Actual home-court / playoff / play-in win lines for a season+conference."""
    row = (pack.standings_thresholds.get("seasons_by_id") or {}).get(season_id) or {}
    conf = row.get(conference) or {}
    return {
        "season_id": season_id,
        "conference": conference,
        "games_in_season": row.get("games_in_season"),
        "home_court_line": conf.get("home_court_line"),
        "playoff_line": conf.get("playoff_line"),
        "play_in_line": conf.get("play_in_line"),
        "note": row.get("note") or "",
    }


def band_definitions(pack: DataPack) -> List[Dict[str, Any]]:
    return list(pack.standings_thresholds.get("band_definitions") or [])


def seed_band(seed: Optional[int]) -> str:
    if seed is None:
        return "lottery"
    seed = int(seed)
    if seed <= 4:
        return "home"
    if seed <= 6:
        return "playoff"
    if seed <= 10:
        return "playin"
    return "lottery"


BAND_LABELS = {
    "home": "Home court",
    "playoff": "Playoff",
    "playin": "Play-in",
    "lottery": "Lottery",
}

BAND_ORDER = {"home": 0, "playoff": 1, "playin": 2, "lottery": 3}


def band_label(band_key: str) -> str:
    return BAND_LABELS.get(band_key, band_key)


def draft_consensus(pack: DataPack) -> Dict[str, Any]:
    return pack.draft_consensus or {}


def consensus_value_note(pack: DataPack, player_id: str) -> str:
    """One-line retrospective note if the class consensus singled this player out."""
    retro = (pack.draft_consensus or {}).get("five_year_retrospective") or {}
    for row in retro.get("biggest_value_winners") or []:
        if row.get("player_id") == player_id:
            return f"Class value winner: {row.get('why', '')}".strip()
    for row in retro.get("biggest_value_losers") or []:
        if row.get("player_id") == player_id:
            return f"Class value loser: {row.get('why', '')}".strip()
    return ""


def knowledge_status(pack: DataPack) -> Dict[str, Any]:
    """Compact summary of which knowledge layers actually loaded."""
    return {
        "model": KNOWLEDGE_MODEL_ID,
        "player_impact_rows": len(pack.player_impact),
        "displacement_rows": len(pack.displacement),
        "team_fit_rows": len(pack.team_fit_tags),
        "team_timeline_rows": len(pack.team_timelines),
        "player_archetype_rows": len(pack.player_archetypes),
        "team_environment_rows": len(pack.team_environments),
        "threshold_seasons": len(
            (pack.standings_thresholds.get("seasons_by_id") or {})
        ),
        "has_draft_consensus": bool(pack.draft_consensus),
        "all_model_inputs_unverified": True,
    }
