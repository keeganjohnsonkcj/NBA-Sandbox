"""
2025 League Fallout Dashboard payload.

Turns the standings overlay plus the static knowledge layer into the handful of
things a reader actually wants first: what happened, who gained, who paid, whose
identity changed, and how each conference looks at the end of the horizon.

Everything here is presentation logic over already-computed numbers. It invents
no new estimates and makes no claims about titles.
"""

from __future__ import annotations

import re
from typing import Any, Dict, List, Optional

from . import knowledge
from .data_pack import DataPack
from .lead_story import build_lead_story, lead_headline_from_story
from .win_delta import FINAL_HORIZON_SEASON, short_team_name

# Lead summaries often use pick slots like "No. 1"; do not treat those as
# sentence boundaries when extracting the Quick verdict opener.
_FIRST_SENTENCE_SPLIT = re.compile(r"(?<!No)\. ")

FALLOUT_MODEL = "league_fallout_v1"
LANGUAGE_NOTE = "Directional model, not a prediction."

CONFERENCE_LABELS = {"east": "Eastern Conference", "west": "Western Conference"}

BAND_PHRASE = {
    "home": "home court",
    "playoff": "the automatic playoff band",
    "playin": "the play-in band",
    "lottery": "the lottery",
}

WINDOW_PHRASE = {
    "contending": "a contender",
    "closing-window": "a closing window",
    "rising": "a rising team",
    "retooling": "a retooling roster",
    "rebuilding": "a rebuild",
    "stalled": "a stalled roster",
}


def _win_noun(n: int) -> str:
    """Singular win for ±1; wins otherwise."""
    return "win" if abs(int(n)) == 1 else "wins"


def _signed_wins(n: int) -> str:
    value = int(n)
    return f"{value:+d} {_win_noun(value)}"


def _count_wins(n: int) -> str:
    value = abs(int(n))
    return f"{value} {_win_noun(value)}"


def build_league_fallout(
    diff: Dict[str, Any],
    pack: DataPack,
    standings_delta: Optional[Dict[str, Any]],
    displacement: Optional[Dict[str, Any]],
) -> Dict[str, Any]:
    """Build the dashboard payload. Always returns a dict, even on a baseline board."""
    sd = standings_delta or {}
    disp = displacement or {}
    cards = list(sd.get("impact_cards") or [])
    material = bool(sd.get("material_standings_shift")) and bool(cards)

    if not material:
        baseline = _baseline_payload(sd, disp)
        baseline["lead_story"] = _public_lead_story(
            build_lead_story(diff, pack, sd, disp)
        )
        return baseline

    spotlights = _build_spotlights(cards, pack)
    conference = _build_conference_fallout(sd, cards)
    metrics = _build_key_metrics(sd, cards, conference, disp)
    # Spotlights still expose drafting-team winner/loser/identity. The dossier
    # headline is chosen separately by Lead Story Selector so competing
    # consequences can outrank generic local runway copy when warranted.
    lead_story = build_lead_story(diff, pack, sd, disp)
    fallback = (
        spotlights["lead"]["headline"]
        if spotlights.get("lead")
        else "The rewrite reshapes roster incentives more than the title board"
    )
    headline = lead_headline_from_story(lead_story, fallback)

    return {
        "model": FALLOUT_MODEL,
        "season_id": FINAL_HORIZON_SEASON,
        "result_kind": "material",
        "headline": headline,
        "subhead": _subhead(cards, conference, disp, lead_story),
        "result_line": _result_line(spotlights, conference, lead_story),
        "biggest_winner": spotlights["winner"],
        "biggest_loser": spotlights["loser"],
        "most_changed_identity": spotlights["identity"],
        "conference_fallout": conference,
        "key_metrics": metrics,
        "value_removed_elsewhere": {
            "summary": disp.get("summary") or "",
            "entries": list(disp.get("entries") or []),
            "conference_landscape_changes": bool(
                disp.get("conference_landscape_changes")
            ),
            "trust_label": disp.get("trust_label") or "Internal model assumption",
            "language_note": disp.get("language_note")
            or "Value pulled from reality inside a directional heuristic overlay.",
            "scope_note": disp.get("scope_note") or "",
        },
        "lead_story": _public_lead_story(lead_story),
        "language_note": LANGUAGE_NOTE,
        "confidence": sd.get("confidence") or "Low",
    }


def _baseline_payload(sd: Dict[str, Any], disp: Dict[str, Any]) -> Dict[str, Any]:
    return {
        "model": FALLOUT_MODEL,
        "season_id": FINAL_HORIZON_SEASON,
        "result_kind": "baseline",
        "headline": "Reality holds",
        "subhead": "The Top 3 matches the real 2020 board, so there is no fallout to score.",
        "result_line": (
            "Every team finishes 2024-25 exactly where it really did. "
            "Change a pick to see the league bend."
        ),
        "biggest_winner": None,
        "biggest_loser": None,
        "most_changed_identity": None,
        "conference_fallout": _empty_conference_fallout(sd),
        "key_metrics": [
            {"label": "Franchises changed", "value": "0", "note": "Baseline board"},
            {"label": "2024-25 seed movers", "value": "0", "note": "No re-sort applied"},
            {"label": "Band changes", "value": "0", "note": "No line crossed"},
            {
                "label": "Value removed elsewhere",
                "value": "None",
                "note": "Nobody left a real-world path",
            },
        ],
        "value_removed_elsewhere": {
            "summary": disp.get("summary")
            or "Nobody was pulled out of a real-world path.",
            "entries": [],
            "conference_landscape_changes": False,
            "trust_label": "Internal model assumption",
            "language_note": (
                "Value pulled from reality inside a directional heuristic overlay."
            ),
            "scope_note": disp.get("scope_note") or "",
        },
        "lead_story": None,
        "language_note": LANGUAGE_NOTE,
        "confidence": sd.get("confidence") or "Medium",
    }


def _public_hero_package(raw: Any) -> Optional[Dict[str, Any]]:
    if not isinstance(raw, dict):
        return None
    receipts = []
    for row in list(raw.get("causal_receipts") or [])[:4]:
        if not isinstance(row, dict):
            continue
        receipts.append(
            {
                "year": row.get("year"),
                "label": row.get("label"),
                "text": row.get("text"),
                "tier": row.get("tier"),
                # Keep source ids for inspectability; export sanitization strips URLs.
                "source_ids": list(row.get("source_ids") or [])[:6],
            }
        )
    rabbit_holes = []
    for row in list(raw.get("rabbit_holes") or [])[:3]:
        if not isinstance(row, dict):
            continue
        rabbit_holes.append(
            {
                "title": row.get("title"),
                "summary": row.get("summary"),
                "years": list(row.get("years") or [])[:4],
                "teams": list(row.get("teams") or [])[:4],
                "players": list(row.get("players") or [])[:4],
                "certainty": row.get("certainty"),
                "impact_domain": row.get("impact_domain"),
                "candidate_id": row.get("candidate_id"),
            }
        )
    time_span = raw.get("time_span") if isinstance(raw.get("time_span"), dict) else {}
    terminal = raw.get("terminal_claim_tier") or raw.get("declaration_claim_tier")
    return {
        "kicker": raw.get("kicker"),
        "declaration": raw.get("declaration"),
        "impact_summary": raw.get("impact_summary"),
        "closing_bow": raw.get("closing_bow"),
        "time_span": {
            "start_year": time_span.get("start_year"),
            "end_year": time_span.get("end_year"),
            "label": time_span.get("label"),
        },
        "impact_domains": list(raw.get("impact_domains") or [])[:8],
        "causal_receipts": receipts,
        "rabbit_holes": rabbit_holes,
        "confidence": raw.get("confidence"),
        "terminal_claim_tier": terminal,
        "declaration_claim_tier": terminal,
    }


def _public_lead_story(lead_story: Dict[str, Any]) -> Dict[str, Any]:
    """Trim candidate payloads for the report while keeping ranking inspectable."""
    lead = dict((lead_story or {}).get("lead") or {})
    candidates = []
    for raw in (lead_story or {}).get("candidates") or []:
        candidates.append(
            {
                "candidate_id": raw.get("candidate_id"),
                "headline": raw.get("headline"),
                "summary": raw.get("summary"),
                "category": raw.get("category"),
                "candidate_class": raw.get("candidate_class"),
                "scope": raw.get("scope"),
                "certainty": raw.get("certainty"),
                "total_score": raw.get("total_score"),
                "lead_eligible": raw.get("lead_eligible", True),
                "causal_path": raw.get("causal_path"),
                "dimensions": raw.get("dimensions") or {},
                "bonuses": raw.get("bonuses") or [],
                "penalties": raw.get("penalties") or [],
                "cluster_key": raw.get("cluster_key"),
                "multi_team": bool(raw.get("multi_team")),
                "franchise_defining": bool(raw.get("franchise_defining")),
                "named_event": bool(raw.get("named_event")),
                "source": raw.get("source"),
                "significance": raw.get("significance"),
            }
        )
    hero = _public_hero_package(lead.get("hero_package"))
    return {
        "model": (lead_story or {}).get("model"),
        "editorial_consequence_horizon": dict(
            (lead_story or {}).get("editorial_consequence_horizon") or {}
        ),
        "lead": {
            "candidate_id": lead.get("candidate_id"),
            "headline": lead.get("headline"),
            "summary": lead.get("summary"),
            "causal_path": lead.get("causal_path"),
            "category": lead.get("category"),
            "candidate_class": lead.get("candidate_class"),
            "scope": lead.get("scope"),
            "certainty": lead.get("certainty"),
            "total_score": lead.get("total_score"),
            "dimensions": lead.get("dimensions") or {},
            "bonuses": lead.get("bonuses") or [],
            "penalties": lead.get("penalties") or [],
            "selection_notes": lead.get("selection_notes") or [],
            "why_selected": lead.get("why_selected"),
            "invariant_applied": bool(lead.get("invariant_applied")),
            "multi_team": bool(lead.get("multi_team")),
            "franchise_defining": bool(lead.get("franchise_defining")),
            "named_event": bool(lead.get("named_event")),
            "teams": list(lead.get("teams") or []),
            "players": list(lead.get("players") or []),
            "hero_package": hero,
        },
        "candidates": candidates,
        "selection_notes": list((lead_story or {}).get("selection_notes") or []),
        "invariant_applied": bool((lead_story or {}).get("invariant_applied")),
        "representation_gaps": list((lead_story or {}).get("representation_gaps") or []),
    }


def _build_spotlights(
    cards: List[Dict[str, Any]], pack: DataPack
) -> Dict[str, Optional[Dict[str, Any]]]:
    ranked = sorted(
        cards, key=lambda c: int(c.get("impact_score") or 0), reverse=True
    )
    winners = sorted(
        (c for c in cards if int(c.get("peak_win_delta") or 0) > 0),
        key=lambda c: (int(c.get("peak_win_delta") or 0), int(c.get("impact_score") or 0)),
        reverse=True,
    )
    losers = sorted(
        (c for c in cards if int(c.get("peak_win_delta") or 0) < 0),
        key=lambda c: (-int(c.get("peak_win_delta") or 0), int(c.get("impact_score") or 0)),
        reverse=True,
    )

    winner = _spotlight(winners[0], "winner", pack) if winners else None
    loser = _spotlight(losers[0], "loser", pack) if losers else None

    identity_pool = sorted(
        cards,
        key=lambda c: (
            int(c.get("identity_shift") or 0),
            abs(int(c.get("skill_swing_delta") or 0)),
        ),
        reverse=True,
    )
    claimed = {c["team_id"] for c in (winner, loser) if c}
    identity_card = next(
        (c for c in identity_pool if c.get("team_id") not in claimed), None
    )
    if identity_card is None and identity_pool:
        # Only re-use a spotlighted team when the change really is identity-only.
        sole = identity_pool[0]
        if int(sole.get("peak_win_delta") or 0) == 0:
            identity_card = sole
    identity = _spotlight(identity_card, "identity", pack) if identity_card else None

    lead_card = ranked[0] if ranked else None
    lead = _spotlight(lead_card, "lead", pack) if lead_card else None
    return {"winner": winner, "loser": loser, "identity": identity, "lead": lead}


def _spotlight(card: Dict[str, Any], kind: str, pack: DataPack) -> Dict[str, Any]:
    team_name = card.get("team_name") or card.get("team_id")
    peak = int(card.get("peak_win_delta") or 0)
    total = int(card.get("total_win_delta") or 0)
    alt = card.get("alt_player_name") or "the alternate pick"
    real = card.get("real_player_name") or "the real pick"
    return {
        "kind": kind,
        "team_id": card.get("team_id"),
        "team_name": team_name,
        "short_name": short_team_name(team_name),
        "conference": card.get("conference"),
        "pick_number": card.get("pick_number"),
        "player_line": f"{alt} instead of {real}",
        "alt_player_name": alt,
        "real_player_name": real,
        "peak_win_delta": peak,
        "peak_season": card.get("peak_season"),
        "total_win_delta": total,
        "final_actual_seed": card.get("final_actual_seed"),
        "final_seed": card.get("final_seed"),
        "row_note": card.get("final_row_note") or "",
        "band_from": card.get("final_actual_band"),
        "band_to": card.get("final_band"),
        "band_changed": bool(card.get("final_band_changed")),
        "headline": card.get("headline") or "",
        "why": _why_line(card, kind),
        "identity_shift": int(card.get("identity_shift") or 0),
        "skill_swing_axis": card.get("skill_swing_axis"),
        "skill_swing_delta": int(card.get("skill_swing_delta") or 0),
        "window_2020": card.get("window_2020"),
        "window_2025": card.get("window_2025"),
        "primary_factor": card.get("primary_factor"),
        "confidence": card.get("confidence") or "Low",
    }


def _why_line(card: Dict[str, Any], kind: str) -> str:
    alt = card.get("alt_player_name") or "the alternate pick"
    real = card.get("real_player_name") or "the real pick"
    axis = card.get("skill_swing_axis") or "fit"
    swing = int(card.get("skill_swing_delta") or 0)
    peak = int(card.get("peak_win_delta") or 0)
    band_from = card.get("final_actual_band")
    band_to = card.get("final_band")
    band_bit = ""
    if card.get("final_band_changed") and band_from and band_to:
        direction = "up into" if knowledge.BAND_ORDER[band_to] < knowledge.BAND_ORDER[band_from] else "down into"
        band_bit = f" They finish 2024-25 {direction} {BAND_PHRASE.get(band_to, band_to)}."

    if kind == "identity" and peak == 0:
        return (
            f"{alt} instead of {real} moves {axis} by {swing:+d} on our scale without "
            f"moving the win column. The franchise looks different; the record does not."
            f"{band_bit}"
        )
    if kind == "loser":
        return (
            f"Trading {real} for {alt} costs {_count_wins(peak)} at peak and {axis} drops "
            f"{swing:+d}. The playoff path gets harder.{band_bit}"
        )
    if kind == "winner":
        return (
            f"{alt} instead of {real} is worth {_signed_wins(peak)} at peak and {swing:+d} in "
            f"{axis}. The title window gets cleaner, which is not the same as a title."
            f"{band_bit}"
        )
    return (
        f"{alt} instead of {real}: {_signed_wins(peak)} at peak, "
        f"{axis} {swing:+d}.{band_bit}"
    )


def _build_conference_fallout(
    sd: Dict[str, Any], cards: List[Dict[str, Any]]
) -> Dict[str, Any]:
    horizon = sd.get("final_horizon_standings") or {}
    thresholds = (sd.get("thresholds") or {}).get(FINAL_HORIZON_SEASON) or {}
    out: Dict[str, Any] = {}

    for conf in ("east", "west"):
        rows = horizon.get(conf) or []
        movers = [
            {
                "team_id": r.get("team_id"),
                "team_name": r.get("team_name"),
                "short_name": short_team_name(r.get("team_name")),
                "actual_seed": r.get("actual_seed"),
                "seed": r.get("seed"),
                "win_delta": r.get("win_delta", 0),
                "row_note": r.get("row_note") or "",
                "direction": "up"
                if r.get("seed") is not None
                and r.get("actual_seed") is not None
                and int(r["seed"]) < int(r["actual_seed"])
                else "down",
                "directly_affected": bool(r.get("directly_affected")),
                "band_changed": bool(r.get("band_changed")),
            }
            for r in rows
            if r.get("note_kind") in {"direct", "relative"}
        ]
        movers.sort(key=lambda m: (0 if m["directly_affected"] else 1, -abs(int(m["actual_seed"] or 0) - int(m["seed"] or 0))))

        band_changes = [
            _band_change_line(r) for r in rows if r.get("band_changed")
        ]
        direct = [
            short_team_name(r.get("team_name"))
            for r in rows
            if r.get("directly_affected")
        ]
        conf_thresholds = thresholds.get(conf) or {}
        out[conf] = {
            "conference": conf,
            "label": CONFERENCE_LABELS[conf],
            "summary": _conference_summary(conf, movers, band_changes, direct),
            "direct_teams": direct,
            "movers": movers[:6],
            "mover_count": len(movers),
            "band_changes": band_changes[:4],
            "home_court_line": conf_thresholds.get("home_court_line"),
            "playoff_line": conf_thresholds.get("playoff_line"),
            "play_in_line": conf_thresholds.get("play_in_line"),
            "has_movement": bool(movers or band_changes),
        }

    out["balance_note"] = _balance_note(out["east"], out["west"])
    return out


def _empty_conference_fallout(sd: Dict[str, Any]) -> Dict[str, Any]:
    thresholds = (sd.get("thresholds") or {}).get(FINAL_HORIZON_SEASON) or {}
    out: Dict[str, Any] = {}
    for conf in ("east", "west"):
        conf_thresholds = thresholds.get(conf) or {}
        out[conf] = {
            "conference": conf,
            "label": CONFERENCE_LABELS[conf],
            "summary": "Unchanged from real life.",
            "direct_teams": [],
            "movers": [],
            "mover_count": 0,
            "band_changes": [],
            "home_court_line": conf_thresholds.get("home_court_line"),
            "playoff_line": conf_thresholds.get("playoff_line"),
            "play_in_line": conf_thresholds.get("play_in_line"),
            "has_movement": False,
        }
    out["balance_note"] = "Both conferences finish exactly as they really did."
    return out


def _band_change_line(row: Dict[str, Any]) -> str:
    name = short_team_name(row.get("team_name"))
    src = BAND_PHRASE.get(row.get("actual_band"), row.get("actual_band"))
    dst = BAND_PHRASE.get(row.get("band"), row.get("band"))
    verb = "climb from" if row.get("band_direction") == "up" else "slide from"
    return f"{name} {verb} {src} into {dst} ({row.get('actual_seed')}→{row.get('seed')})."


def _conference_summary(
    conf: str,
    movers: List[Dict[str, Any]],
    band_changes: List[str],
    direct: List[str],
) -> str:
    if not movers and not band_changes:
        return "Shape holds. No seed moves worth reporting."
    ups = sum(1 for m in movers if m["direction"] == "up")
    downs = sum(1 for m in movers if m["direction"] == "down")
    parts = []
    if band_changes:
        parts.append(
            f"{len(band_changes)} team{'s' if len(band_changes) != 1 else ''} cross a real line"
        )
    parts.append(f"{ups} up, {downs} down")
    if direct:
        parts.append(f"driven by {', '.join(direct)}")
    return "; ".join(parts) + "."


def _balance_note(east: Dict[str, Any], west: Dict[str, Any]) -> str:
    """Scope standings language to the Top-3-team overlay — not full-league history."""
    e, w = east["mover_count"], west["mover_count"]
    if not e and not w:
        return "On this Top-3-team standings board, neither conference reshuffles."
    if e and not w:
        return (
            "On this Top-3-team standings board, modeled seed movement stays in the East."
        )
    if w and not e:
        return (
            "On this Top-3-team standings board, modeled seed movement stays in the West."
        )
    if abs(e - w) <= 1:
        return (
            "On this Top-3-team standings board, both conferences absorb the rewrite "
            "about evenly."
        )
    heavier = "West" if w > e else "East"
    return (
        f"On this Top-3-team standings board, the {heavier} absorbs most of the reshuffle."
    )


def _build_key_metrics(
    sd: Dict[str, Any],
    cards: List[Dict[str, Any]],
    conference: Dict[str, Any],
    disp: Dict[str, Any],
) -> List[Dict[str, str]]:
    peaks = [int(c.get("peak_win_delta") or 0) for c in cards]
    biggest = max(peaks, key=abs) if peaks else 0
    biggest_card = next(
        (c for c in cards if int(c.get("peak_win_delta") or 0) == biggest), {}
    )
    movers = conference["east"]["mover_count"] + conference["west"]["mover_count"]
    bands = len(conference["east"]["band_changes"]) + len(
        conference["west"]["band_changes"]
    )
    entries = list(disp.get("entries") or [])
    high = [e for e in entries if e.get("value_lost_tier") == "high"]
    swing = sum(abs(int(c.get("total_win_delta") or 0)) for c in cards)

    if high:
        removed_value = f"{len(high)} major"
        removed_note = f"{high[0]['player_name']} leaves his real path"
    elif entries:
        removed_value = f"{len(entries)} minor"
        removed_note = "No franchise-defining path removed"
    else:
        removed_value = "None"
        removed_note = "Every alternate pick was already a real Top 3 selection"

    return [
        {
            "label": "Franchises changed",
            "value": str(len(cards)),
            "note": "Only picks 1-3 are rewritten",
        },
        {
            "label": "Biggest single-season swing",
            "value": f"{biggest:+d} W",
            "note": f"{short_team_name(biggest_card.get('team_name'))}, {biggest_card.get('peak_season', '')}".strip(
                ", "
            ),
        },
        {
            "label": "Five-year win swing",
            "value": f"{swing} W",
            "note": "Total movement across all affected teams",
        },
        {
            "label": "2024-25 seed movers",
            "value": str(movers),
            "note": "Direct impacts plus relative reshuffle",
        },
        {
            "label": "Real lines crossed",
            "value": str(bands),
            "note": "Home court, playoff, or play-in band changes",
        },
        {
            "label": "Value removed elsewhere",
            "value": removed_value,
            "note": removed_note,
        },
    ]


def _subhead(
    cards: List[Dict[str, Any]],
    conference: Dict[str, Any],
    disp: Dict[str, Any],
    lead_story: Optional[Dict[str, Any]] = None,
) -> str:
    movers = conference["east"]["mover_count"] + conference["west"]["mover_count"]
    bands = len(conference["east"]["band_changes"]) + len(
        conference["west"]["band_changes"]
    )
    count = len(cards)
    bits = [
        f"{count} franchise changes direction"
        if count == 1
        else f"{count} franchises change direction"
    ]
    bits.append(f"{movers} seed mover{'s' if movers != 1 else ''} in 2024-25")
    if bands:
        bits.append(f"{bands} real line{'s' if bands != 1 else ''} crossed")
    if disp.get("conference_landscape_changes"):
        bits.append("value removed from a real-world destination")
    lead = (lead_story or {}).get("lead") or {}
    if lead.get("named_event") and lead.get("certainty") in {
        "certain",
        "strong_inference",
    }:
        bits.append("lead story tracks a grounded historical consequence")
    bits.append(LANGUAGE_NOTE.lower())
    return " · ".join(bits)


def _first_summary_sentence(summary: str) -> str:
    """First sentence of a lead summary, preserving pick-slot abbreviations."""
    text = (summary or "").strip()
    if not text:
        return ""
    first = _FIRST_SENTENCE_SPLIT.split(text, maxsplit=1)[0].rstrip(".")
    return f"{first}."


def _result_line(
    spotlights: Dict[str, Optional[Dict[str, Any]]],
    conference: Dict[str, Any],
    lead_story: Optional[Dict[str, Any]] = None,
) -> str:
    winner = spotlights.get("winner")
    loser = spotlights.get("loser")
    identity = spotlights.get("identity")
    parts: List[str] = []

    lead = (lead_story or {}).get("lead") or {}
    hero = lead.get("hero_package") if isinstance(lead.get("hero_package"), dict) else {}
    surface_lead = (
        lead.get("candidate_class") == "whole_board_cascade"
        or lead.get("board_role") == "whole_board_cascade"
        or lead.get("candidate_class")
        in {
            "organizational_identity_chain",
            "dated_editorial_projection",
            "league_incentive_shift",
        }
        or bool(hero.get("declaration"))
        or str(lead.get("headline") or "").startswith(
            ("Three picks erase", "This Top 3 erases")
        )
    )
    if lead.get("summary") or lead.get("headline"):
        summary = (lead.get("summary") or "").strip()
        if summary:
            parts.append(_first_summary_sentence(summary))
        certainty = lead.get("certainty")
        if certainty in {"certain", "strong_inference"}:
            # Distinguish historical-dependency strength from modeled fallout confidence.
            parts.append(f"Historical dependency: {certainty.replace('_', ' ')}.")

    # Editorial/cascade Quick verdict stays on the consequence surface.
    # Drafting-team win spikes remain in biggest_winner / biggest_loser.
    if not surface_lead:
        if winner:
            seed_bit = (
                f" and finish {winner['final_actual_seed']}→{winner['final_seed']} "
                f"in 2024-25"
                if winner.get("final_seed") != winner.get("final_actual_seed")
                else ""
            )
            parts.append(
                f"{winner['short_name']} gain {_signed_wins(winner['peak_win_delta'])} "
                f"at peak{seed_bit}."
            )
        if loser:
            parts.append(
                f"{loser['short_name']} pay {_count_wins(loser['peak_win_delta'])} for it."
            )
        if identity and identity.get("peak_win_delta") == 0:
            parts.append(
                f"{identity['short_name']} change what they look like without "
                "changing what they win."
            )
    if not parts:
        parts.append("Win totals move, but the 2024-25 seeds mostly hold.")

    balance = conference.get("balance_note")
    if balance:
        parts.append(balance)
    return " ".join(parts)
