"""Transparent, simplified win-delta + adjusted standings (not a simulation engine)."""

from __future__ import annotations

from copy import deepcopy
from typing import Any, Dict, List, Optional, Tuple

from . import knowledge
from .data_pack import DataPack

STANDINGS_SEASONS = (
    "2020-21",
    "2021-22",
    "2022-23",
    "2023-24",
    "2024-25",
)

FINAL_HORIZON_SEASON = "2024-25"
FINAL_HORIZON_NOTE = (
    "Projected from simplified win deltas, not a full season simulation."
)

# Only the final-horizon season is treated as a source-backed historical baseline.
# Earlier seasons remain unverified provisional baselines for directional arcs.
SOURCE_BACKED_STANDINGS_SEASONS = frozenset({FINAL_HORIZON_SEASON})
UNVERIFIED_STANDINGS_STATUS = "unverified-provisional-baseline"
BASELINE_TRUST_SOURCE_BACKED = "source_backed"
BASELINE_TRUST_UNVERIFIED = "unverified_provisional"

# Peak → mild fade (fractions of peak impact). Deterministic, not physics.
# The rookie season is filled in per player from rookie_year_impact.
SEASON_CURVE = {
    "2021-22": 0.75,
    "2022-23": 1.00,
    "2023-24": 0.90,
    "2024-25": 0.80,
}
ROOKIE_SEASON = "2020-21"

# Humility clamp on any single-season win delta.
MAX_SEASON_DELTA = 8

# Legacy archetype tiers, kept so a player with no impact-model row still scores.
TIER_PEAK = dict(knowledge.FALLBACK_TIER_PEAK)
A_TAGS = set(knowledge.A_TAGS)
B_TAGS = set(knowledge.B_TAGS)


def player_tier(player: Dict[str, Any]) -> str:
    return knowledge.archetype_tier(player)


def season_curve(pack: DataPack, player_id: str, season_id: str) -> float:
    if season_id == ROOKIE_SEASON:
        return knowledge.rookie_curve(pack, player_id)
    return SEASON_CURVE.get(season_id, 0.0)


def _label_for_delta(delta: int) -> str:
    ad = abs(delta)
    if ad <= 1:
        mag = "negligible"
    elif ad <= 3:
        mag = "small"
    elif ad <= 6:
        mag = "moderate"
    else:
        mag = "large"
    direction = "positive" if delta > 0 else "negative" if delta < 0 else "flat"
    return f"{mag}_{direction}"


def estimate_peak_impact(pack: DataPack, player_id: str, team_id: str) -> int:
    """Peak single-season win impact for a player in a specific team context."""
    base = knowledge.peak_win_impact(pack, player_id)
    bonus = knowledge.fit_score(pack, player_id, team_id)["bonus"]
    return max(0, min(base + bonus, 10))


def compute_team_season_deltas(
    diff: Dict[str, Any],
    pack: DataPack,
) -> List[Dict[str, Any]]:
    """
    For each affected Top 3 team, estimate labeled win deltas by season.

    Net delta ≈ +impact(alt) - impact(real), scaled by season curve.
    Not exact. Confidence is Low/Medium only.
    """
    if not diff.get("ok") or not diff.get("what_changed"):
        return []

    changed = [r for r in diff["what_changed"]["changes"] if r.get("changed")]
    if not changed:
        return []

    out: List[Dict[str, Any]] = []
    for row in changed:
        team_id = row["team_id"]
        team = pack.top3_teams.get(team_id) or {}
        alt_id = row["alt_player_id"]
        real_id = row["real_player_id"]
        gain_peak = estimate_peak_impact(pack, alt_id, team_id)
        loss_peak = estimate_peak_impact(pack, real_id, team_id)
        alt_fit = knowledge.fit_score(pack, alt_id, team_id)
        real_fit = knowledge.fit_score(pack, real_id, team_id)
        # Losing the real path hurts; gaining alt helps. Net can be +/-.
        season_rows = []
        for season in STANDINGS_SEASONS:
            if season == ROOKIE_SEASON:
                # Each player arrives at his own rookie-season readiness.
                alt_curve = round(knowledge.rookie_curve(pack, alt_id), 2)
                real_curve = round(knowledge.rookie_curve(pack, real_id), 2)
                raw = gain_peak * alt_curve - loss_peak * real_curve
            else:
                shared = SEASON_CURVE[season]
                alt_curve = shared
                real_curve = shared
                raw = (gain_peak - loss_peak) * shared
            delta = int(round(raw))
            delta = max(-MAX_SEASON_DELTA, min(MAX_SEASON_DELTA, delta))
            components: Dict[str, Any] = {
                "alt_player_id": alt_id,
                "real_player_id": real_id,
                "alt_peak_impact": gain_peak,
                "real_peak_impact": loss_peak,
                # Always both curves: rookie seasons may differ; later seasons
                # repeat the shared multiplier on each side. No legacy
                # single season_curve field — that misrepresented rookies.
                "alt_season_curve": alt_curve,
                "real_season_curve": real_curve,
                "fit_bonus_alt": alt_fit["bonus"],
                "fit_bonus_real": real_fit["bonus"],
            }
            season_rows.append(
                {
                    "season_id": season,
                    "win_delta": delta,
                    "delta_label": _label_for_delta(delta),
                    "components": components,
                }
            )
        out.append(
            {
                "team_id": team_id,
                "team_name": team.get("team_name")
                or pack.pick_slot(row["pick_number"])["team_name"],
                "conference": pack.conference_for(team_id),
                "pick_number": row["pick_number"],
                "confidence": "Low",
                "model": "transparent_win_delta_v1",
                "by_season": season_rows,
                "fit": {
                    "alt": alt_fit,
                    "real": real_fit,
                    "team_note": knowledge.team_fit(pack, team_id).get("fit_note", ""),
                },
                "notes": [
                    "Static impact-model scores plus a team fit adjustment — not a season simulator.",
                    "Unaffected teams stay at baseline wins; only Top 3 rewrite teams receive deltas.",
                ],
            }
        )
    return out


def standings_baseline_trust(season_id: str, verification_status: Optional[str] = None) -> str:
    """
    Classify a season baseline as source-backed or unverified provisional.

    Fail closed: only seasons in SOURCE_BACKED_STANDINGS_SEASONS (currently
    2024–25) may resolve to source-backed, and only with an explicit
    baseline-source-backed status. Early seasons, unknown seasons, empty
    statuses, and accidental mislabels all return unverified.
    """
    if season_id not in SOURCE_BACKED_STANDINGS_SEASONS:
        return BASELINE_TRUST_UNVERIFIED
    status = (verification_status or "").strip().lower()
    if status == "baseline-source-backed":
        return BASELINE_TRUST_SOURCE_BACKED
    return BASELINE_TRUST_UNVERIFIED


def standings_baseline_label(trust: str) -> str:
    if trust == BASELINE_TRUST_SOURCE_BACKED:
        return "Source-backed baseline"
    return "Unverified provisional baseline"


def build_actual_standings_reference(pack: DataPack) -> Dict[str, Any]:
    """Season → path/trust metadata for UI honesty labels (not a second library)."""
    out: Dict[str, Any] = {}
    for season in STANDINGS_SEASONS:
        actual = pack.standings_for(season)
        status = actual.get("verification_status") or UNVERIFIED_STANDINGS_STATUS
        trust = standings_baseline_trust(season, status)
        out[season] = {
            "path": f"data/standings/{season}.json",
            "games_in_season": actual.get("games_in_season"),
            "verification_status": status,
            "baseline_trust": trust,
            "baseline_label": standings_baseline_label(trust),
            "verified": trust == BASELINE_TRUST_SOURCE_BACKED,
            "source_notes": actual.get("source_notes"),
        }
    return out


def build_adjusted_standings(
    pack: DataPack,
    team_deltas: List[Dict[str, Any]],
) -> Dict[str, Any]:
    """Apply team win deltas to actual standings; re-seed within each conference."""
    delta_map: Dict[Tuple[str, str], int] = {}
    for team in team_deltas:
        for row in team["by_season"]:
            delta_map[(team["team_id"], row["season_id"])] = int(row["win_delta"])

    actual_ref = build_actual_standings_reference(pack)
    projected = {}
    playoff_notes: List[str] = []

    for season in STANDINGS_SEASONS:
        actual = pack.standings_for(season)
        projected[season] = {"east": [], "west": []}
        for conf in ("east", "west"):
            rows = deepcopy(actual["conferences"][conf])
            games = int(actual.get("games_in_season") or 82)
            for row in rows:
                tid = row["team_id"]
                d = delta_map.get((tid, season), 0)
                new_wins = max(0, min(games, int(row["wins"]) + d))
                new_losses = games - new_wins
                row["actual_wins"] = row["wins"]
                row["actual_losses"] = row["losses"]
                row["actual_seed"] = row["seed"]
                row["win_delta"] = d
                row["wins"] = new_wins
                row["losses"] = new_losses
                row["win_pct"] = round(new_wins / games, 3) if games else 0.0
                row["directly_affected"] = d != 0
                row["affected"] = d != 0

            # Tie-break on real seed order, not team name: two untouched teams
            # with the same record should not invent a reshuffle between them.
            rows.sort(key=lambda r: (-r["wins"], -r["win_pct"], r["actual_seed"]))
            for seed, row in enumerate(rows, start=1):
                old = row["actual_seed"]
                row["seed"] = seed
                row["seed_delta"] = old - seed  # positive => moved up
                row["seed_mover"] = old != seed
                row["affected"] = bool(row.get("directly_affected") or row.get("seed_mover"))
                annotate_standings_row(row)
                if row["seed_mover"]:
                    direction = "up" if seed < old else "down"
                    playoff_notes.append(
                        f"{season} {conf.upper()}: {row['team_name']} "
                        f"{old}→{seed} ({direction}); ΔW {row['win_delta']:+d}."
                    )
            projected[season][conf] = rows

    impact_cards = _build_impact_cards(team_deltas, projected, pack)
    final_horizon = _final_horizon_standings(projected)
    implications = _build_standings_implications(final_horizon, impact_cards)

    return {
        "model": "transparent_win_delta_v1",
        "seasons": list(STANDINGS_SEASONS),
        "band_definitions": knowledge.band_definitions(pack),
        "thresholds": _threshold_reference(pack),
        "actual_standings_reference": actual_ref,
        "projected_adjusted_standings": projected,
        "final_horizon_standings": final_horizon,
        "affected_team_win_deltas": team_deltas,
        "impact_cards": impact_cards,
        "standings_implications": implications,
        "playoff_seed_notes": playoff_notes[:12],
        "unaffected_teams_note": (
            "Teams not involved in the Top 3 rewrite keep baseline win totals; "
            "only relative seeding may change when affected teams move. "
            "Adjusted tables are modeled outputs."
        ),
        "how_this_estimate_works": [
            "Only the 2024–25 standings table is a source-backed historical baseline.",
            "Seasons 2020–21 through 2023–24 are unverified provisional baselines used for directional arcs — not cited historical facts.",
            "Only teams involved in the Top 3 rewrite receive estimated win deltas.",
            "Unaffected teams stay at (or near) baseline win totals; adjusted tables and fallout are modeled outputs.",
            "This is a transparent heuristic overlay — not a full season simulation.",
        ],
        "uncertainty_notes": [
            "Win deltas are labeled estimates from a transparent heuristic — not predictions.",
            "Early-horizon baselines (2020–21…2023–24) remain unverified provisional inputs.",
            "Opponent strength, injuries, coaching, and transactions are not modeled.",
            "Play-in and tie-breaker nuances are ignored beyond win totals.",
            "Confidence for standings fallout stays Low/Medium by product policy.",
        ],
        "confidence": "Low",
    }


def _threshold_reference(pack: DataPack) -> Dict[str, Any]:
    """Real seed-band win lines per season, so band talk cites an actual number."""
    out: Dict[str, Any] = {}
    for season in STANDINGS_SEASONS:
        out[season] = {
            conf: knowledge.season_thresholds(pack, season, conf)
            for conf in ("east", "west")
        }
    return out


def short_team_name(team_name: str) -> str:
    """Last word of the team name, so row notes stay scannable."""
    parts = str(team_name or "").split()
    return parts[-1] if parts else str(team_name or "")


def annotate_standings_row(row: Dict[str, Any]) -> Dict[str, Any]:
    """
    Attach band membership and a short human-readable movement note.

    Row notes read like `7→2 +4W` or `6→7 · relative reshuffle` so the table
    can say what happened without a legend.
    """
    seed = row.get("seed")
    actual_seed = row.get("actual_seed")
    delta = int(row.get("win_delta") or 0)
    direct = bool(row.get("directly_affected"))
    seed_moved = (
        seed is not None and actual_seed is not None and int(seed) != int(actual_seed)
    )
    relative = seed_moved and not direct

    band = knowledge.seed_band(seed)
    actual_band = knowledge.seed_band(actual_seed)

    if direct and seed_moved:
        note = f"{actual_seed}→{seed} {delta:+d}W"
        kind = "direct"
    elif direct and delta != 0:
        note = f"seed holds · {delta:+d}W"
        kind = "direct"
    elif relative:
        note = f"{actual_seed}→{seed} · relative reshuffle"
        kind = "relative"
    else:
        note = ""
        kind = "none"

    row["band"] = band
    row["band_label"] = knowledge.band_label(band)
    row["actual_band"] = actual_band
    row["band_changed"] = band != actual_band
    row["band_direction"] = (
        "up"
        if knowledge.BAND_ORDER[band] < knowledge.BAND_ORDER[actual_band]
        else "down"
        if band != actual_band
        else "flat"
    )
    row["row_note"] = note
    row["note_kind"] = kind
    row["movement_line"] = (
        f"{short_team_name(row.get('team_name'))} {note}" if note else ""
    )
    return row


SLIM_ROW_KEYS = (
    "seed",
    "team_id",
    "team_name",
    "wins",
    "losses",
    "actual_seed",
    "actual_wins",
    "actual_losses",
    "win_delta",
    "band",
    "band_label",
    "actual_band",
    "band_changed",
    "band_direction",
    "row_note",
    "note_kind",
    "movement_line",
)


def _slim_rows(rows: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
    out = []
    for r in rows or []:
        slim = {key: r.get(key) for key in SLIM_ROW_KEYS}
        slim["win_delta"] = r.get("win_delta", 0)
        slim["directly_affected"] = bool(r.get("directly_affected"))
        slim["seed_mover"] = bool(r.get("seed_mover"))
        slim["affected"] = bool(r.get("affected"))
        out.append(slim)
    return out


def _final_horizon_standings(projected: Dict[str, Any]) -> Dict[str, Any]:
    """Compact 2024-25 adjusted East/West for the quick visual section."""
    tables = projected.get(FINAL_HORIZON_SEASON) or {}
    return {
        "season_id": FINAL_HORIZON_SEASON,
        "note": FINAL_HORIZON_NOTE,
        "east": _slim_rows(tables.get("east")),
        "west": _slim_rows(tables.get("west")),
    }


def _build_impact_cards(
    team_deltas: List[Dict[str, Any]],
    projected: Dict[str, Any],
    pack: DataPack,
) -> List[Dict[str, Any]]:
    """Compact per-team impact cards with path + composite score for UI scanning."""
    cards: List[Dict[str, Any]] = []
    for team in team_deltas:
        by_season = team.get("by_season") or []
        if not by_season:
            continue
        peak = max(by_season, key=lambda s: abs(int(s.get("win_delta") or 0)))
        best = max(by_season, key=lambda s: int(s.get("win_delta") or 0))
        worst = min(by_season, key=lambda s: int(s.get("win_delta") or 0))
        total_delta = sum(int(s.get("win_delta") or 0) for s in by_season)
        season_path = [
            {
                "season_id": s["season_id"],
                "win_delta": int(s.get("win_delta") or 0),
            }
            for s in by_season
        ]

        conf = team.get("conference") or "west"
        peak_rows = (projected.get(peak["season_id"]) or {}).get(conf) or []
        peak_row = next(
            (r for r in peak_rows if r.get("team_id") == team["team_id"]), None
        )
        final_rows = (projected.get(FINAL_HORIZON_SEASON) or {}).get(conf) or []
        final_row = next(
            (r for r in final_rows if r.get("team_id") == team["team_id"]), None
        )

        actual_seed = peak_row.get("actual_seed") if peak_row else None
        adjusted_seed = peak_row.get("seed") if peak_row else None
        final_actual = final_row.get("actual_seed") if final_row else None
        final_seed = final_row.get("seed") if final_row else None

        comps = (by_season[0].get("components") or {})
        alt_id = comps.get("alt_player_id") or ""
        real_id = comps.get("real_player_id") or ""
        alt = pack.curated_players.get(alt_id) or {}
        real = pack.curated_players.get(real_id) or {}
        team_ctx = pack.top3_teams.get(team["team_id"]) or {}
        alt_peak = int(comps.get("alt_peak_impact") or 0)
        real_peak = int(comps.get("real_peak_impact") or 0)
        fit_alt = int(comps.get("fit_bonus_alt") or 0)

        seed_move = 0
        if final_actual is not None and final_seed is not None:
            seed_move = abs(int(final_actual) - int(final_seed))
        elif actual_seed is not None and adjusted_seed is not None:
            seed_move = abs(int(actual_seed) - int(adjusted_seed))

        alt_model = knowledge.player_model(pack, alt_id)
        real_model = knowledge.player_model(pack, real_id)
        swing = knowledge.largest_skill_swing(pack, alt_id, real_id)
        timeline = knowledge.team_timeline(pack, team["team_id"])
        identity_shift = abs(
            knowledge.franchise_identity_value(pack, alt_id)
            - knowledge.franchise_identity_value(pack, real_id)
        )

        bracket = _bracket_leverage_points(final_actual, final_seed)
        peak_delta = int(peak.get("win_delta") or 0)
        impact_score = (
            abs(peak_delta) * 2
            + abs(total_delta) // 2
            + seed_move * 3
            + bracket * 2
            + abs(alt_peak - real_peak)
            + identity_shift
            + fit_alt
        )

        primary_factor = _classify_primary_factor(alt, real, team_ctx, peak_delta)
        headline = _impact_headline(
            team_id=team["team_id"],
            team_name=team.get("team_name") or team["team_id"],
            alt_name=alt.get("name") or "alternate pick",
            real_name=real.get("name") or "real pick",
            peak_delta=peak_delta,
            primary_factor=primary_factor,
        )
        story = _franchise_story_line(
            team_id=team["team_id"],
            alt_name=alt.get("name") or "alternate pick",
            real_name=real.get("name") or "real pick",
            peak_delta=peak_delta,
            primary_factor=primary_factor,
            final_seed=final_seed,
            final_actual=final_actual,
        )

        cards.append(
            {
                "team_id": team["team_id"],
                "team_name": team.get("team_name"),
                "conference": conf,
                "pick_number": team.get("pick_number"),
                "alt_player_id": alt_id,
                "real_player_id": real_id,
                "alt_player_name": alt.get("name") or alt_id,
                "real_player_name": real.get("name") or real_id,
                "identity_shift": identity_shift,
                "skill_swing_axis": swing["axis"],
                "skill_swing_delta": swing["delta"],
                "skill_swing_all": swing["all"],
                "alt_outcome_tier": alt_model.get("five_year_outcome_tier"),
                "real_outcome_tier": real_model.get("five_year_outcome_tier"),
                "alt_second_contract": alt_model.get("second_contract_status"),
                "real_second_contract": real_model.get("second_contract_status"),
                "alt_league_value": alt_model.get("current_league_value_status"),
                "real_league_value": real_model.get("current_league_value_status"),
                "window_2020": timeline.get("window_2020"),
                "window_2025": timeline.get("window_2025"),
                "identity_2025": timeline.get("identity_2025"),
                "fit_note": knowledge.team_fit(pack, team["team_id"]).get("fit_note", ""),
                "final_band": (final_row or {}).get("band"),
                "final_actual_band": (final_row or {}).get("actual_band"),
                "final_band_changed": bool((final_row or {}).get("band_changed")),
                "final_row_note": (final_row or {}).get("row_note") or "",
                "peak_season": peak["season_id"],
                "peak_win_delta": peak_delta,
                "peak_delta_label": peak.get("delta_label"),
                "total_win_delta": total_delta,
                "season_path": season_path,
                "best_season": best["season_id"],
                "best_win_delta": int(best.get("win_delta") or 0),
                "worst_season": worst["season_id"],
                "worst_win_delta": int(worst.get("win_delta") or 0),
                "actual_seed": actual_seed,
                "adjusted_seed": adjusted_seed,
                "final_actual_seed": final_actual,
                "final_seed": final_seed,
                "final_wins": final_row.get("wins") if final_row else None,
                "final_losses": final_row.get("losses") if final_row else None,
                "actual_wins": peak_row.get("actual_wins") if peak_row else None,
                "adjusted_wins": peak_row.get("wins") if peak_row else None,
                "impact_score": impact_score,
                "primary_factor": primary_factor,
                "headline": headline,
                "story_line": story,
                "confidence": team.get("confidence") or "Low",
                "uncertainty_note": (
                    "Estimate only — schedule, health, and roster chaos are not modeled."
                ),
            }
        )
    cards.sort(
        key=lambda c: (
            abs(int(c.get("impact_score") or 0)),
            abs(int(c.get("peak_win_delta") or 0)),
        ),
        reverse=True,
    )
    return cards


def _bracket_leverage_points(
    actual_seed: Optional[int], adjusted_seed: Optional[int]
) -> int:
    if actual_seed is None or adjusted_seed is None:
        return 0
    a, s = int(actual_seed), int(adjusted_seed)
    points = 0
    # Playoff / play-in band (~top 10)
    if (a > 10) != (s > 10):
        points += 2
    # Home-court top-4 band
    if (a > 4) != (s > 4):
        points += 2
    elif (a > 6) != (s > 6):
        points += 1
    return points


def _classify_primary_factor(
    alt: Dict[str, Any],
    real: Dict[str, Any],
    team: Dict[str, Any],
    peak_delta: int,
) -> str:
    alt_tags = " ".join(alt.get("archetype_tags") or []).lower()
    real_tags = " ".join(real.get("archetype_tags") or []).lower()
    need = (team.get("team_need_at_draft") or "").lower()
    direction = (
        team.get("roster_direction_2020")
        or team.get("team_building_direction")
        or ""
    ).lower()
    blob = f"{alt_tags} {real_tags} {need}"

    if "golden-state" in (team.get("team_id") or "") or "curry" in direction or "contention" in direction:
        if abs(peak_delta) >= 3 or "scorer" in alt_tags or "creator" in alt_tags:
            return "late-window contention fit"
    if any(k in blob for k in ("playmak", "creat", "initiat", "on-ball", "passer", "lead-playmaker")):
        return "creation"
    if any(k in blob for k in ("shoot", "spacer", "movement-shooter", "3-and-d")):
        return "shooting/spacing"
    if any(k in blob for k in ("rim-protect", "two-way", "defender")):
        return "defensive fit"
    if any(k in blob for k in ("developmental", "toolsy")):
        return "development runway"
    if abs(peak_delta) <= 1:
        return "franchise identity"
    return "franchise identity"


def _impact_headline(
    team_id: str,
    team_name: str,
    alt_name: str,
    real_name: str,
    peak_delta: int,
    primary_factor: str,
) -> str:
    short = team_name.replace("Minnesota ", "").replace("Golden State ", "").replace(
        "Charlotte ", ""
    )
    if "golden-state" in team_id:
        if peak_delta > 0:
            return f"{short} gain the cleanest late-Steph runway"
        if peak_delta < 0:
            return f"{short} soften the next contention window"
    if "charlotte" in team_id:
        if peak_delta < 0:
            return f"{short} lose their franchise identity engine"
        if peak_delta > 0:
            return f"{short} upgrade their offensive hub"
    if "minnesota" in team_id:
        if abs(peak_delta) <= 1:
            return f"{short} change style more than wins"
        if peak_delta > 0:
            return f"{short} get a cleaner creation runway"
        return f"{short} pay an identity tax in the win column"
    if peak_delta > 0:
        return f"{short} get a cleaner five-year runway via {primary_factor}"
    if peak_delta < 0:
        return f"{short} take the harshest five-year downgrade"
    return f"{short} flip roster identity more than the standings"


def _franchise_story_line(
    team_id: str,
    alt_name: str,
    real_name: str,
    peak_delta: int,
    primary_factor: str,
    final_seed: Optional[int],
    final_actual: Optional[int],
) -> str:
    seed_moved = (
        final_seed is not None
        and final_actual is not None
        and int(final_seed) != int(final_actual)
    )
    seed_bit = ""
    if seed_moved and peak_delta == 0:
        seed_bit = (
            f" Relative seed move {final_actual}→{final_seed} — no team win change; "
            f"moved by conference reshuffle."
        )
    elif seed_moved:
        seed_bit = f" Final 2024–25 seed moves {final_actual}→{final_seed}."
    elif final_seed is not None:
        seed_bit = f" Final 2024–25 seed holds near {final_seed}."

    if "golden-state" in team_id and peak_delta > 0:
        return (
            f"{alt_name} instead of {real_name} sharpens late-window contention fit — "
            f"title window gets cleaner without inventing a ring.{seed_bit}"
        )
    if "charlotte" in team_id and peak_delta < 0:
        return (
            f"{alt_name} instead of {real_name} costs Charlotte its offensive hub — "
            f"playoff path gets harder in this directional model.{seed_bit}"
        )
    if "minnesota" in team_id and abs(peak_delta) <= 1:
        return (
            f"{alt_name} instead of {real_name} mostly changes franchise identity — "
            f"style shift over standings swing.{seed_bit}"
        )
    if peak_delta > 0:
        return (
            f"{alt_name} over {real_name} lifts {primary_factor} — "
            f"five-year shape improves in this directional model.{seed_bit}"
        )
    if peak_delta < 0:
        return (
            f"{alt_name} over {real_name} weakens {primary_factor} — "
            f"five-year shape softens without fake certainty.{seed_bit}"
        )
    return (
        f"{alt_name} over {real_name} is mostly a {primary_factor} swap — "
        f"identity changes more than wins.{seed_bit}"
    )


def _build_standings_implications(
    final_horizon: Dict[str, Any],
    impact_cards: List[Dict[str, Any]],
) -> Dict[str, Any]:
    movers: List[Dict[str, Any]] = []
    playoff_line: List[str] = []
    home_court: List[str] = []

    for conf in ("east", "west"):
        for row in final_horizon.get(conf) or []:
            actual = row.get("actual_seed")
            seed = row.get("seed")
            if actual is None or seed is None or actual == seed:
                continue
            direction = "up" if seed < actual else "down"
            movers.append(
                {
                    "team_id": row.get("team_id"),
                    "team_name": row.get("team_name"),
                    "conference": conf,
                    "actual_seed": actual,
                    "seed": seed,
                    "direction": direction,
                    "directly_affected": bool(row.get("directly_affected")),
                }
            )
            name = row.get("team_name") or row.get("team_id")
            if (actual > 10) != (seed > 10):
                if seed <= 10:
                    playoff_line.append(
                        f"{name} pushes into the playoff/play-in band ({actual}→{seed})."
                    )
                else:
                    playoff_line.append(
                        f"{name} slips outside the playoff/play-in band ({actual}→{seed})."
                    )
            if (actual > 4) != (seed > 4):
                if seed <= 4:
                    home_court.append(
                        f"{name} gain top-4 home-court leverage ({actual}→{seed})."
                    )
                else:
                    home_court.append(
                        f"{name} lose top-4 home-court leverage ({actual}→{seed})."
                    )

    movers.sort(
        key=lambda m: (
            0 if m.get("directly_affected") else 1,
            -abs(int(m["actual_seed"]) - int(m["seed"])),
        )
    )

    if not movers and not any(
        abs(int(c.get("peak_win_delta") or 0)) >= 3 for c in impact_cards
    ):
        summary = "No major standings movement"
    elif not movers:
        summary = "Win totals shift, but 2024–25 seeds mostly hold"
    else:
        up = sum(1 for m in movers if m["direction"] == "up")
        down = sum(1 for m in movers if m["direction"] == "down")
        summary = f"{up} team(s) move up, {down} move down in 2024–25"

    return {
        "summary": summary,
        "movers": movers[:8],
        "playoff_line_notes": playoff_line[:4],
        "home_court_notes": home_court[:4],
        "has_major_movement": bool(movers or playoff_line or home_court),
    }


def build_standings_delta_section(
    diff: Dict[str, Any],
    pack: DataPack,
) -> Optional[Dict[str, Any]]:
    """Return standings_delta payload, or a no-shift stub when Top 3 unchanged."""
    changed = [
        r for r in (diff.get("what_changed") or {}).get("changes") or [] if r.get("changed")
    ]
    if not diff.get("ok"):
        return None
    if not changed:
        baseline = _baseline_final_horizon(pack)
        return {
            "model": "transparent_win_delta_v1",
            "seasons": list(STANDINGS_SEASONS),
            "band_definitions": knowledge.band_definitions(pack),
            "thresholds": _threshold_reference(pack),
            "material_standings_shift": False,
            "actual_standings_reference": build_actual_standings_reference(pack),
            "projected_adjusted_standings": None,
            "final_horizon_standings": baseline,
            "affected_team_win_deltas": [],
            "impact_cards": [],
            "standings_implications": {
                "summary": "No major standings movement",
                "movers": [],
                "playoff_line_notes": [],
                "home_court_notes": [],
                "has_major_movement": False,
            },
            "playoff_seed_notes": [
                "No material draft change — no standings shift applied."
            ],
            "unaffected_teams_note": "All teams remain at baseline standings.",
            "how_this_estimate_works": [
                "Only the 2024–25 standings table is a source-backed historical baseline.",
                "Seasons 2020–21 through 2023–24 are unverified provisional baselines used for directional arcs — not cited historical facts.",
                "Only teams involved in the Top 3 rewrite receive estimated win deltas.",
                "Unaffected teams stay at (or near) baseline win totals; the table is then re-sorted.",
                "This is a transparent heuristic overlay — not a full season simulation.",
            ],
            "uncertainty_notes": [
                "Baseline reality standings only; no alternate fallout.",
                "Early-horizon baselines (2020–21…2023–24) remain unverified provisional inputs.",
            ],
            "confidence": "Medium",
        }

    team_deltas = compute_team_season_deltas(diff, pack)
    section = build_adjusted_standings(pack, team_deltas)
    section["material_standings_shift"] = True
    return section


def _baseline_final_horizon(pack: DataPack) -> Dict[str, Any]:
    """Actual 2024-25 standings when Top 3 is unchanged."""
    actual = pack.standings_for(FINAL_HORIZON_SEASON)

    def slim(rows: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        prepared = []
        for r in rows or []:
            seed = r.get("seed")
            row = {
                "seed": seed,
                "team_id": r.get("team_id"),
                "team_name": r.get("team_name"),
                "wins": r.get("wins"),
                "losses": r.get("losses"),
                "actual_seed": seed,
                "actual_wins": r.get("wins"),
                "actual_losses": r.get("losses"),
                "win_delta": 0,
                "directly_affected": False,
                "seed_mover": False,
                "affected": False,
            }
            prepared.append(annotate_standings_row(row))
        return _slim_rows(prepared)

    return {
        "season_id": FINAL_HORIZON_SEASON,
        "note": FINAL_HORIZON_NOTE,
        "east": slim((actual.get("conferences") or {}).get("east")),
        "west": slim((actual.get("conferences") or {}).get("west")),
    }
