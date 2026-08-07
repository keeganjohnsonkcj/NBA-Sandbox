"""
Scenario Landscape v1 — insight cards over the precomputed Top 3 cache.

Python reads every cached report envelope and ranks a small, fixed set of
"interesting scenario" cards. This is not a new model and not a prediction
engine: it only ranks movement already present in the transparent heuristic
overlay. JavaScript may render the resulting JSON; it must not recompute these
rankings.
"""

from __future__ import annotations

import json
import re
from pathlib import Path
from typing import Any, Dict, Iterable, List, Optional, Sequence, Tuple

from .data_pack import DataPack, default_data_root, load_data_pack
from .report_schema import CONFIDENCE_BANDS
from .scenario import ALLOWED_MODE, ALLOWED_YEAR, EDITABLE_PICKS
from .scenario_cache import (
    CACHE_VERSION,
    decode_document,
    default_cache_path,
    load_scenario_cache,
    parse_scenario_key,
)

LANDSCAPE_VERSION = "scenario-landscape-v1"
GENERATOR_ID = "scenario_landscape_v1"

LANDSCAPE_NOTES = (
    "Scenario Landscape ranks movement inside the current 2020 Top 3 heuristic "
    "overlay. It is not a prediction engine and not a full season simulation.",
    "Every insight points at a scenario already present in the Top 3 scenario "
    "cache. No new win-delta, displacement, or fallout math is introduced here.",
    "Built offline from the static scenario cache. No live APIs and no LLM calls.",
)

INSIGHT_ORDER = (
    "most_chaotic_top3",
    "biggest_franchise_winner",
    "biggest_franchise_loser",
    "largest_2025_conference_reshuffle",
    "most_value_removed_elsewhere",
    "cleanest_contender_runway",
    "biggest_franchise_identity_swing",
)

INSIGHT_LABELS = {
    "most_chaotic_top3": "Most chaotic Top 3",
    "biggest_franchise_winner": "Biggest franchise winner",
    "biggest_franchise_loser": "Biggest franchise loser",
    "largest_2025_conference_reshuffle": "Largest 2025 conference reshuffle",
    "most_value_removed_elsewhere": "Most value removed from real-world destination",
    "cleanest_contender_runway": "Cleanest contender runway",
    "biggest_franchise_identity_swing": "Biggest franchise identity swing",
}

INSIGHT_CARD_TITLES = {
    "most_chaotic_top3": "Largest reshuffle in this model",
    "biggest_franchise_winner": "Biggest estimated winner",
    "biggest_franchise_loser": "Biggest estimated loser",
    "largest_2025_conference_reshuffle": "Largest reshuffle in this model",
    "most_value_removed_elsewhere": "Most value pulled from reality",
    "cleanest_contender_runway": "Cleanest contender runway in this model",
    "biggest_franchise_identity_swing": "Most identity movement",
}

TIER_WEIGHT = {"high": 3, "medium": 2, "low": 1}
BAND_RANK = {"home": 0, "playoff": 1, "playin": 2, "lottery": 3}


def default_landscape_path(data_root: Optional[Path] = None) -> Path:
    root = Path(data_root) if data_root else default_data_root()
    return root / "generated" / "redraft2020" / "scenario-landscape.json"


def dumps_landscape(landscape: Dict[str, Any]) -> str:
    """Canonical serialization — compact, insertion-ordered, no build-time clock."""
    return json.dumps(landscape, separators=(",", ":"), ensure_ascii=False)


def load_scenario_landscape(path: Optional[Path] = None) -> Dict[str, Any]:
    target = Path(path) if path else default_landscape_path()
    if not target.exists():
        raise FileNotFoundError(
            f"Scenario landscape not found at {target}. "
            "Build it with: python3 tools/build_scenario_landscape.py"
        )
    return json.loads(target.read_text(encoding="utf-8"))


def _metric_int(value: Any) -> int:
    if isinstance(value, bool) or value is None:
        return 0
    if isinstance(value, int):
        return value
    if isinstance(value, float):
        return int(value)
    match = re.search(r"-?\d+", str(value))
    return int(match.group()) if match else 0


def _clamp_confidence(*values: Any) -> str:
    """Keep landscape confidence inside the report rule: Medium or Low only."""
    allowed = [value for value in values if value in CONFIDENCE_BANDS]
    if "Low" in allowed:
        return "Low"
    if "Medium" in allowed:
        return "Medium"
    return "Low"


def _key_metrics(league_fallout: Dict[str, Any]) -> Dict[str, str]:
    return {
        row.get("label"): row.get("value")
        for row in (league_fallout.get("key_metrics") or [])
        if isinstance(row, dict) and row.get("label")
    }


def _horizon_seed_stats(standings_delta: Dict[str, Any]) -> Tuple[int, int]:
    seed_move_abs = 0
    band_rows = 0
    horizon = standings_delta.get("final_horizon_standings") or {}
    for conference in ("east", "west"):
        for row in horizon.get(conference) or []:
            if not isinstance(row, dict):
                continue
            if row.get("band_changed"):
                band_rows += 1
            actual = row.get("actual_seed")
            seed = row.get("seed")
            if isinstance(actual, int) and isinstance(seed, int):
                seed_move_abs += abs(seed - actual)
    return seed_move_abs, band_rows


def _conference_mover_stats(league_fallout: Dict[str, Any]) -> Tuple[int, int]:
    conference = league_fallout.get("conference_fallout") or {}
    mover_count = 0
    band_change_count = 0
    for side in ("east", "west"):
        block = conference.get(side) or {}
        mover_count += int(block.get("mover_count") or 0)
        band_change_count += len(block.get("band_changes") or [])
    return mover_count, band_change_count


def _value_removed_score(league_fallout: Dict[str, Any]) -> Tuple[int, int, int]:
    block = league_fallout.get("value_removed_elsewhere") or {}
    entries = block.get("entries") or []
    tier_score = 0
    high_count = 0
    for entry in entries:
        if not isinstance(entry, dict):
            continue
        tier = entry.get("value_lost_tier")
        tier_score += TIER_WEIGHT.get(tier, 0)
        if tier == "high":
            high_count += 1
    return tier_score, high_count, len(entries)


def _band_improved(card: Dict[str, Any]) -> bool:
    final_band = card.get("final_band")
    actual_band = card.get("final_actual_band")
    if final_band not in BAND_RANK or actual_band not in BAND_RANK:
        return False
    return BAND_RANK[final_band] < BAND_RANK[actual_band]


def _picks_for_key(key: str, pack: DataPack) -> List[Dict[str, Any]]:
    player_ids = parse_scenario_key(key)
    picks: List[Dict[str, Any]] = []
    for pick_number, player_id in zip(EDITABLE_PICKS, player_ids):
        slot = pack.pick_slot(pick_number)
        player = pack.curated_players[player_id]
        picks.append(
            {
                "pick_number": pick_number,
                "team_id": slot["team_id"],
                "team_name": slot["team_name"],
                "player_id": player_id,
                "player_name": player["name"],
            }
        )
    return picks


def _pick_line(picks: Sequence[Dict[str, Any]]) -> str:
    return " / ".join(
        f"#{row['pick_number']} {row['player_name']}" for row in picks
    )


def _better(
    current: Optional[Tuple[Tuple[Any, ...], str, Dict[str, Any]]],
    score: Tuple[Any, ...],
    scenario_key: str,
    payload: Dict[str, Any],
) -> Tuple[Tuple[Any, ...], str, Dict[str, Any]]:
    """Prefer higher score; break ties with lexicographically earlier scenario key."""
    candidate = (score, scenario_key, payload)
    if current is None:
        return candidate
    current_score, current_key, _ = current
    if score > current_score:
        return candidate
    if score == current_score and scenario_key < current_key:
        return candidate
    return current


def _score_scenarios(
    cache: Dict[str, Any],
) -> Dict[str, Optional[Tuple[Tuple[Any, ...], str, Dict[str, Any]]]]:
    winners: Dict[str, Optional[Tuple[Tuple[Any, ...], str, Dict[str, Any]]]] = {
        insight_id: None for insight_id in INSIGHT_ORDER
    }
    encoding = cache["encoding"]
    keys = cache["scenario_keys"]

    for position, scenario_key in enumerate(keys):
        envelope = decode_document(encoding, encoding["roots"][position])
        report = envelope.get("report") or {}
        if not report.get("material_change"):
            continue

        league_fallout = report.get("league_fallout") or {}
        standings_delta = report.get("standings_delta") or {}
        metrics = _key_metrics(league_fallout)
        cards = [
            card
            for card in (standings_delta.get("impact_cards") or [])
            if isinstance(card, dict)
        ]
        seed_move_abs, band_rows = _horizon_seed_stats(standings_delta)
        mover_count, band_change_count = _conference_mover_stats(league_fallout)
        five_year = _metric_int(metrics.get("Five-year win swing"))
        seed_movers = _metric_int(metrics.get("2024-25 seed movers"))
        lines_crossed = _metric_int(metrics.get("Real lines crossed"))
        franchises = _metric_int(metrics.get("Franchises changed"))
        chaos_score = (
            five_year
            + seed_movers * 2
            + lines_crossed * 3
            + band_change_count * 4
            + franchises
            + mover_count
        )
        winners["most_chaotic_top3"] = _better(
            winners["most_chaotic_top3"],
            (chaos_score, five_year, seed_movers, lines_crossed, band_change_count),
            scenario_key,
            {
                "chaos_score": chaos_score,
                "five_year_win_swing": five_year,
                "seed_movers": seed_movers,
                "lines_crossed": lines_crossed,
                "band_change_count": band_change_count,
                "mover_count": mover_count,
                "franchises_changed": franchises,
                "confidence": _clamp_confidence(
                    report.get("confidence"),
                    league_fallout.get("confidence"),
                    standings_delta.get("confidence"),
                ),
            },
        )

        reshuffle_score = seed_move_abs + band_rows * 3 + mover_count
        winners["largest_2025_conference_reshuffle"] = _better(
            winners["largest_2025_conference_reshuffle"],
            (reshuffle_score, seed_move_abs, band_rows, mover_count),
            scenario_key,
            {
                "reshuffle_score": reshuffle_score,
                "seed_move_abs": seed_move_abs,
                "band_rows": band_rows,
                "mover_count": mover_count,
                "confidence": _clamp_confidence(
                    report.get("confidence"),
                    league_fallout.get("confidence"),
                    standings_delta.get("confidence"),
                ),
            },
        )

        tier_score, high_count, entry_count = _value_removed_score(league_fallout)
        if entry_count:
            entries = (league_fallout.get("value_removed_elsewhere") or {}).get(
                "entries"
            ) or []
            winners["most_value_removed_elsewhere"] = _better(
                winners["most_value_removed_elsewhere"],
                (tier_score, high_count, entry_count),
                scenario_key,
                {
                    "tier_score": tier_score,
                    "high_count": high_count,
                    "entry_count": entry_count,
                    "players": [
                        entry.get("player_name")
                        for entry in entries
                        if isinstance(entry, dict) and entry.get("player_name")
                    ],
                    "summary": (league_fallout.get("value_removed_elsewhere") or {}).get(
                        "summary"
                    ),
                    "confidence": _clamp_confidence(
                        report.get("confidence"),
                        (report.get("displacement") or {}).get("confidence"),
                        league_fallout.get("confidence"),
                    ),
                },
            )

        for card in cards:
            total = int(card.get("total_win_delta") or 0)
            peak = int(card.get("peak_win_delta") or 0)
            impact = int(card.get("impact_score") or 0)
            identity = int(card.get("identity_shift") or 0)
            skill = abs(int(card.get("skill_swing_delta") or 0))
            team_name = card.get("team_name") or card.get("team_id") or "Franchise"
            confidence = _clamp_confidence(
                card.get("confidence"),
                report.get("confidence"),
                standings_delta.get("confidence"),
            )
            supporting = {
                "team_id": card.get("team_id"),
                "team_name": card.get("team_name"),
                "player_id": card.get("alt_player_id"),
                "player_name": card.get("alt_player_name"),
                "peak_win_delta": peak,
                "total_win_delta": total,
                "identity_shift": identity,
                "skill_swing_axis": card.get("skill_swing_axis"),
                "skill_swing_delta": card.get("skill_swing_delta"),
                "final_seed": card.get("final_seed"),
                "final_actual_seed": card.get("final_actual_seed"),
                "final_band": card.get("final_band"),
                "final_actual_band": card.get("final_actual_band"),
            }

            if total > 0 or peak > 0:
                winners["biggest_franchise_winner"] = _better(
                    winners["biggest_franchise_winner"],
                    (total, peak, impact),
                    scenario_key,
                    {
                        "team_name": team_name,
                        "total_win_delta": total,
                        "peak_win_delta": peak,
                        "impact_score": impact,
                        "confidence": confidence,
                        "supporting": [supporting],
                    },
                )

            if total < 0 or peak < 0:
                winners["biggest_franchise_loser"] = _better(
                    winners["biggest_franchise_loser"],
                    (-total, -peak, impact),
                    scenario_key,
                    {
                        "team_name": team_name,
                        "total_win_delta": total,
                        "peak_win_delta": peak,
                        "impact_score": impact,
                        "confidence": confidence,
                        "supporting": [supporting],
                    },
                )

            if identity > 0 or skill > 0:
                winners["biggest_franchise_identity_swing"] = _better(
                    winners["biggest_franchise_identity_swing"],
                    (identity, skill, abs(total)),
                    scenario_key,
                    {
                        "team_name": team_name,
                        "identity_shift": identity,
                        "skill_swing_delta": card.get("skill_swing_delta"),
                        "skill_swing_axis": card.get("skill_swing_axis"),
                        "total_win_delta": total,
                        "confidence": confidence,
                        "supporting": [supporting],
                    },
                )

            band_improved = _band_improved(card)
            seed_improved = (
                isinstance(card.get("final_seed"), int)
                and isinstance(card.get("final_actual_seed"), int)
                and card["final_seed"] < card["final_actual_seed"]
            )
            contender_band = card.get("final_band") in {"home", "playoff"}
            if (total > 0 or peak > 0) and (
                band_improved or seed_improved or contender_band
            ):
                runway_score = (
                    (3 if band_improved and contender_band else 0)
                    + (2 if band_improved else 0)
                    + (1 if seed_improved else 0)
                    + (1 if contender_band else 0),
                    total,
                    peak,
                    impact,
                )
                winners["cleanest_contender_runway"] = _better(
                    winners["cleanest_contender_runway"],
                    runway_score,
                    scenario_key,
                    {
                        "team_name": team_name,
                        "total_win_delta": total,
                        "peak_win_delta": peak,
                        "band_improved": band_improved,
                        "seed_improved": seed_improved,
                        "final_band": card.get("final_band"),
                        "final_actual_band": card.get("final_actual_band"),
                        "confidence": confidence,
                        "supporting": [supporting],
                    },
                )

    return winners


def _build_insight(
    insight_id: str,
    scenario_key: str,
    payload: Dict[str, Any],
    pack: DataPack,
) -> Dict[str, Any]:
    picks = _picks_for_key(scenario_key, pack)
    pick_line = _pick_line(picks)
    confidence = _clamp_confidence(payload.get("confidence"))
    honesty = (
        "Ranking inside the current 2020 Top 3 heuristic overlay — "
        "not a prediction or a full season simulation."
    )
    supporting = payload.get("supporting") or []

    if insight_id == "most_chaotic_top3":
        value = int(payload["chaos_score"])
        summary = (
            f"{pick_line} produces the most combined movement across affected "
            f"franchises, seed movers, and band changes within this model."
        )
        metric = {
            "label": "Combined movement score",
            "value": value,
            "display": str(value),
            "components": {
                "five_year_win_swing": payload["five_year_win_swing"],
                "seed_movers": payload["seed_movers"],
                "lines_crossed": payload["lines_crossed"],
                "band_change_count": payload["band_change_count"],
                "mover_count": payload["mover_count"],
                "franchises_changed": payload["franchises_changed"],
            },
        }
        explanation = (
            "Sum of five-year win swing, seed movers, real lines crossed, "
            "conference band-change count, franchises changed, and mover count "
            "already present on the cached fallout report."
        )
    elif insight_id == "biggest_franchise_winner":
        value = int(payload["total_win_delta"])
        summary = (
            f"{payload['team_name']} posts the strongest positive five-year "
            f"win swing in this model under {pick_line}."
        )
        metric = {
            "label": "Five-year win swing",
            "value": value,
            "display": f"+{value} W",
            "peak_win_delta": payload["peak_win_delta"],
            "impact_score": payload["impact_score"],
            "team_name": payload["team_name"],
        }
        explanation = (
            "Largest positive total_win_delta on an impact card in the cached "
            "standings-delta section."
        )
    elif insight_id == "biggest_franchise_loser":
        value = int(payload["total_win_delta"])
        summary = (
            f"{payload['team_name']} absorbs the strongest negative five-year "
            f"win swing in this model under {pick_line}."
        )
        metric = {
            "label": "Five-year win swing",
            "value": value,
            "display": f"{value} W",
            "peak_win_delta": payload["peak_win_delta"],
            "impact_score": payload["impact_score"],
            "team_name": payload["team_name"],
        }
        explanation = (
            "Largest negative total_win_delta on an impact card in the cached "
            "standings-delta section."
        )
    elif insight_id == "largest_2025_conference_reshuffle":
        value = int(payload["reshuffle_score"])
        summary = (
            f"{pick_line} creates the largest final-horizon seed and band "
            f"movement across either conference within this model."
        )
        metric = {
            "label": "Conference reshuffle score",
            "value": value,
            "display": str(value),
            "components": {
                "seed_move_abs": payload["seed_move_abs"],
                "band_rows": payload["band_rows"],
                "mover_count": payload["mover_count"],
            },
        }
        explanation = (
            "Absolute 2024-25 seed movement plus weighted band changes and "
            "conference mover counts from the cached fallout tables."
        )
    elif insight_id == "most_value_removed_elsewhere":
        value = int(payload["tier_score"])
        players = ", ".join(payload.get("players") or []) or "rewritten picks"
        summary = (
            f"{pick_line} pulls the most real-world destination value elsewhere "
            f"in this model ({players})."
        )
        metric = {
            "label": "Value-removed tier score",
            "value": value,
            "display": f"{payload['high_count']} high / {payload['entry_count']} entries",
            "tier_score": value,
            "high_count": payload["high_count"],
            "entry_count": payload["entry_count"],
        }
        explanation = (
            "Weighted sum of cached value_lost_tier ranks on "
            "league_fallout.value_removed_elsewhere entries."
        )
        if payload.get("summary"):
            supporting = [
                {
                    "note": payload["summary"],
                    "players": payload.get("players") or [],
                }
            ]
    elif insight_id == "cleanest_contender_runway":
        value = int(payload["total_win_delta"])
        from_band = payload.get("final_actual_band") or "?"
        to_band = payload.get("final_band") or "?"
        summary = (
            f"{payload['team_name']} draws the cleanest contender-relevant runway "
            f"in this model under {pick_line} ({from_band} → {to_band}). "
            f"This is a fallout estimate, not a title claim."
        )
        metric = {
            "label": "Five-year win swing",
            "value": value,
            "display": f"+{value} W",
            "peak_win_delta": payload["peak_win_delta"],
            "final_band": to_band,
            "final_actual_band": from_band,
            "team_name": payload["team_name"],
        }
        explanation = (
            "Positive impact card with improved final-horizon band/seed toward "
            "home-court or playoff bands. Explicitly not a championship claim."
        )
        honesty = (
            "Contender runway is a directional fallout estimate inside this model — "
            "not a championship forecast or a locked playoff berth."
        )
    elif insight_id == "biggest_franchise_identity_swing":
        value = int(payload["identity_shift"])
        axis = payload.get("skill_swing_axis") or "identity"
        summary = (
            f"{payload['team_name']} shows the largest identity / skill-axis "
            f"movement in this model under {pick_line} ({axis})."
        )
        metric = {
            "label": "Identity shift",
            "value": value,
            "display": str(value),
            "skill_swing_axis": axis,
            "skill_swing_delta": payload.get("skill_swing_delta"),
            "total_win_delta": payload.get("total_win_delta"),
            "team_name": payload["team_name"],
        }
        explanation = (
            "Largest identity_shift on an impact card, with skill-swing magnitude "
            "as the tie-break — standings may barely move."
        )
    else:  # pragma: no cover - guarded by INSIGHT_ORDER
        raise ValueError(f"Unknown insight id: {insight_id}")

    return {
        "id": insight_id,
        "label": INSIGHT_LABELS[insight_id],
        "card_title": INSIGHT_CARD_TITLES[insight_id],
        "scenario_key": scenario_key,
        "picks": picks,
        "summary": summary,
        "metric": metric,
        "metric_explanation": explanation,
        "honesty_note": honesty,
        "confidence": confidence,
        "supporting": supporting,
    }


def build_scenario_landscape(
    cache: Optional[Dict[str, Any]] = None,
    data_root: Optional[Path] = None,
) -> Dict[str, Any]:
    """
    Derive the compact Scenario Landscape document from the Top 3 scenario cache.

    Reads cached report fields only. Does not regenerate win deltas or fallout.
    """
    pack = load_data_pack(data_root)
    cache_doc = cache if cache is not None else load_scenario_cache(default_cache_path(data_root))
    meta = cache_doc.get("meta") or {}
    scored = _score_scenarios(cache_doc)

    insights: List[Dict[str, Any]] = []
    for insight_id in INSIGHT_ORDER:
        winner = scored.get(insight_id)
        if winner is None:
            raise ValueError(
                f"Scenario Landscape could not rank insight {insight_id!r} — "
                "no qualifying material scenario found in the cache."
            )
        _score, scenario_key, payload = winner
        insights.append(_build_insight(insight_id, scenario_key, payload, pack))

    return {
        "landscape_version": LANDSCAPE_VERSION,
        "meta": {
            "generator": GENERATOR_ID,
            "source_cache_version": cache_doc.get("cache_version") or CACHE_VERSION,
            "source_generator": meta.get("generator"),
            "mode": meta.get("mode") or ALLOWED_MODE,
            "year": meta.get("year") or ALLOWED_YEAR,
            "editable_picks": list(EDITABLE_PICKS),
            "scenario_count": meta.get("scenario_count") or len(cache_doc.get("scenario_keys") or []),
            "baseline_scenario_key": meta.get("baseline_scenario_key"),
            "insight_count": len(insights),
            "insight_ids": list(INSIGHT_ORDER),
            "notes": list(LANDSCAPE_NOTES),
        },
        "insights": insights,
    }


def iter_insight_ids() -> Iterable[str]:
    return INSIGHT_ORDER
