"""
Lead Story Selector — two-stage consequence ranking for Redraft Lab: 2020.

Stage 1 generates grounded candidate consequences from historical ripples,
displacement paths, and drafting-team impact cards.

Stage 2 scores those candidates on historical divergence, causal reach, fan
relevance, specificity, surprise, franchise identity, confidence, and novelty.

Governing question: what is the most important and compelling piece of
recognizable NBA reality that changes in this scenario?

Categories compete; none is an automatic winner. Multi-team reach is a scoring
signal, not a hard preference. A highly significant local franchise consequence
may correctly beat a weaker multi-team ripple.

Locked constraints preserved:
- deterministic, no LLM
- stay-with-drafter (we report erased history; we do not invent replacement trades)
- never promote speculative title / drought claims as the lead
"""

from __future__ import annotations

import re
from typing import Any, Dict, List, Optional, Sequence, Tuple

from .data_pack import DataPack
from .win_delta import short_team_name

LEAD_STORY_MODEL = "lead_story_v1"

CATEGORIES = (
    "downstream_trade",
    "traded_pick_cascade",
    "franchise_turning_point",
    "championship_playoff",
    "multi_team_ripple",
    "player_career",
    "awards_legacy",
    "roster_construction",
    "avoided_contract",
    "cap_flexibility",
    "negative_outcome_avoided",
    "draft_cascade",
    "contender_window",
    "immediate_fit",
)

CERTAINTY_RANK = {"certain": 3, "strong_inference": 2, "speculative": 1}

# Neutral category multipliers — categories must compete on scored dimensions.
# Kept as an explicit map so future editorial tuning is inspectable and opt-in.
CATEGORY_PRIORITY = {category: 1.0 for category in CATEGORIES}

# Consequence classes the selector should be able to represent or flag as gaps.
CANDIDATE_CLASSES = (
    "franchise_loses_drafted_star",
    "franchise_gains_different_star",
    "downstream_trade_erased",
    "bad_draft_or_extension_avoided",
    "cap_flexibility_from_avoided_contract",
    "franchise_era_or_identity_disappears",
    "contender_window_changes",
    "displaced_player_lands_elsewhere",
    "draft_night_routing_changes",
    "local_roster_fit_is_biggest_story",
    "negative_outcome_avoided",
    "no_meaningful_downstream_ripple",
)

GENERIC_LOCAL_PATTERNS = (
    r"\bcleanest\b",
    r"\bcleaner\b.{0,20}\brunway\b",
    r"\bfive-year runway\b",
    r"\blate-steph\b",
    r"\bcontention window\b",
    r"\btitle window\b",
    r"\bsupporting cast\b",
    r"\bextended window\b",
    r"\bnext contention\b",
)

WARRIORS_NOVELTY_PATTERNS = (
    r"\blate-steph\b",
    r"\blate-window\b",
    r"\bcurry\b",
    r"\bwarriors\b.{0,40}\brunway\b",
    r"\brunway\b.{0,40}\bwarriors\b",
)

SPECULATIVE_LEAD_BANS = (
    r"\bdrought\b",
    r"\bchampionship\b",
    r"\btitle\b",
    r"\bring\b",
    r"\bfinals\b",
)


def build_lead_story(
    diff: Dict[str, Any],
    pack: DataPack,
    standings_delta: Optional[Dict[str, Any]],
    displacement: Optional[Dict[str, Any]],
) -> Dict[str, Any]:
    """Generate, score, and select the lead consequence for a rewrite."""
    cards = list((standings_delta or {}).get("impact_cards") or [])
    disp_entries = list((displacement or {}).get("entries") or [])
    material = bool((standings_delta or {}).get("material_standings_shift")) and bool(cards)

    if not material:
        return _baseline_lead_story()

    drafting_team_ids = {
        str(c.get("team_id")) for c in cards if c.get("team_id")
    }
    candidates = generate_candidates(diff, pack, cards, disp_entries)
    scored = [score_candidate(c, drafting_team_ids, candidates) for c in candidates]
    scored.sort(
        key=lambda c: (
            float(c["total_score"]),
            float(c["dimensions"]["historical_divergence"]),
            float(c["dimensions"]["causal_reach"]),
            c["candidate_id"],
        ),
        reverse=True,
    )
    scored = _apply_cluster_novelty(scored)

    lead = _select_lead(scored, drafting_team_ids)
    gaps = _representation_gaps(diff, pack, cards, disp_entries, scored)
    return {
        "model": LEAD_STORY_MODEL,
        "lead": lead,
        "candidates": scored,
        "selection_notes": list(lead.get("selection_notes") or []),
        "invariant_applied": bool(lead.get("invariant_applied")),
        "representation_gaps": gaps,
    }


def generate_candidates(
    diff: Dict[str, Any],
    pack: DataPack,
    cards: Sequence[Dict[str, Any]],
    disp_entries: Sequence[Dict[str, Any]],
) -> List[Dict[str, Any]]:
    """Stage 1: build grounded consequence candidates across categories."""
    out: List[Dict[str, Any]] = []
    pulled_ids = _pulled_player_ids(diff, pack)

    for event in pack.historical_ripples:
        player_id = event.get("player_id")
        if player_id not in pulled_ids:
            continue
        drafting = pulled_ids[player_id]
        out.append(_candidate_from_ripple(event, drafting, pack))
        for inference in event.get("downstream_inferences") or []:
            if inference.get("certainty") == "speculative":
                # Keep for inspectability but mark non-lead-eligible.
                out.append(
                    _candidate_from_inference(event, inference, drafting, pack, lead_eligible=False)
                )
            elif inference.get("certainty") == "strong_inference":
                out.append(
                    _candidate_from_inference(event, inference, drafting, pack, lead_eligible=True)
                )

    for entry in disp_entries:
        out.append(_candidate_from_displacement(entry, pack))

    for card in cards:
        out.append(_candidate_from_impact_card(card, pack))

    # Deduplicate exact candidate ids while preserving first rich version.
    seen = set()
    unique: List[Dict[str, Any]] = []
    for cand in out:
        cid = cand["candidate_id"]
        if cid in seen:
            continue
        seen.add(cid)
        unique.append(cand)
    return unique


def score_candidate(
    candidate: Dict[str, Any],
    drafting_team_ids: set,
    all_candidates: Sequence[Dict[str, Any]],
) -> Dict[str, Any]:
    """Stage 2: explainable multi-dimension score with penalties."""
    dims = {
        "historical_divergence": _score_historical_divergence(candidate),
        "causal_reach": _score_causal_reach(candidate),
        "fan_relevance": _score_fan_relevance(candidate),
        "specificity": _score_specificity(candidate),
        "surprise": _score_surprise(candidate, drafting_team_ids),
        "franchise_identity": _score_franchise_identity(candidate),
        "confidence": _score_confidence(candidate),
        "novelty": _score_novelty(candidate),
    }

    weighted = (
        dims["historical_divergence"] * 1.35
        + dims["causal_reach"] * 1.15
        + dims["fan_relevance"] * 1.10
        + dims["specificity"] * 1.05
        + dims["surprise"] * 1.00
        + dims["franchise_identity"] * 1.10
        + dims["confidence"] * 0.90
        + dims["novelty"] * 0.85
    )
    priority = CATEGORY_PRIORITY.get(candidate.get("category") or "", 1.0)
    total = weighted * priority

    penalties: List[Dict[str, Any]] = []
    bonuses: List[Dict[str, Any]] = []
    text = _text_blob(candidate)

    if _matches_any(text, GENERIC_LOCAL_PATTERNS) and candidate.get("scope") == "drafting_team":
        pen = 12.0
        total -= pen
        penalties.append({"code": "generic_local_window", "amount": pen})

    if _matches_any(text, WARRIORS_NOVELTY_PATTERNS):
        pen = 8.0
        total -= pen
        penalties.append({"code": "repeated_dynasty_window_framing", "amount": pen})

    # Drafting-team consequences are not auto-penalized merely because a
    # non-local candidate exists; they compete on scored dimensions.

    if not candidate.get("named_entities"):
        pen = 6.0
        total -= pen
        penalties.append({"code": "vague_unspecific", "amount": pen})

    if not (candidate.get("causal_path") or "").strip():
        pen = 8.0
        total -= pen
        penalties.append({"code": "missing_causal_path", "amount": pen})

    certainty = candidate.get("certainty") or "strong_inference"
    if certainty == "speculative":
        pen = 20.0
        total -= pen
        penalties.append({"code": "speculative_overreach", "amount": pen})
        candidate = dict(candidate)
        candidate["lead_eligible"] = False
    elif certainty == "strong_inference" and dims["confidence"] < 4:
        pen = 4.0
        total -= pen
        penalties.append({"code": "thin_evidence", "amount": pen})

    # Only the headline is disqualified for speculative drama language. Summaries
    # may mention titles while refusing them ("not a title claim").
    headline = (candidate.get("headline") or "").lower()
    if _matches_any(headline, SPECULATIVE_LEAD_BANS) and certainty != "certain":
        pen = 15.0
        total -= pen
        penalties.append({"code": "banned_speculative_lead_language", "amount": pen})
        candidate = dict(candidate)
        candidate["lead_eligible"] = False

    # Specificity bonus for a rooted named historical event (not a category boost).
    if (
        candidate.get("source") == "historical_ripple"
        and candidate.get("certainty") == "certain"
        and candidate.get("named_event")
    ):
        bonus = 8.0
        total += bonus
        bonuses.append({"code": "named_certain_historical_event", "amount": bonus})

    scored = dict(candidate)
    scored["dimensions"] = dims
    scored["bonuses"] = bonuses
    scored["penalties"] = penalties
    scored["category_priority"] = priority
    scored["total_score"] = round(total, 3)
    scored.setdefault("lead_eligible", True)
    return scored


def _select_lead(
    scored: Sequence[Dict[str, Any]], drafting_team_ids: set
) -> Dict[str, Any]:
    eligible = [c for c in scored if c.get("lead_eligible", True)]
    if not eligible:
        eligible = list(scored)
    if not eligible:
        return {
            "candidate_id": "none",
            "headline": "The board changes, the standings barely do",
            "summary": "",
            "causal_path": "",
            "category": "immediate_fit",
            "certainty": "strong_inference",
            "total_score": 0.0,
            "dimensions": {},
            "penalties": [],
            "selection_notes": ["No candidates generated."],
            "invariant_applied": False,
            "scope": "drafting_team",
            "why_selected": "Fallback empty lead.",
        }

    invariant_applied = False
    selection_notes: List[str] = []

    generic_local = [c for c in eligible if _is_generic_local(c)]
    strong_supported = [
        c
        for c in eligible
        if not _is_generic_local(c)
        and float(c["dimensions"].get("historical_divergence") or 0) >= 6.0
        and (c.get("certainty") in {"certain", "strong_inference"})
        and int(c.get("significance") or 0) >= 6
        and (
            c.get("franchise_defining")
            or c.get("named_event")
            or c.get("multi_team")
            or float(c["dimensions"].get("fan_relevance") or 0) >= 6.0
            or float(c["dimensions"].get("causal_reach") or 0) >= 6.0
        )
    ]

    # Invariant meaning (only): a generic local improvement cannot beat a
    # clearly stronger, well-supported consequence. It does NOT mean every
    # non-local / multi-team candidate beats every local candidate.
    if strong_supported and generic_local:
        pool = [c for c in eligible if c not in generic_local]
        invariant_applied = True
        selection_notes.append(
            "Lead-result invariant: generic local improvement cannot outrank a "
            "clearly stronger, well-supported consequence."
        )
    else:
        pool = list(eligible)

    lead = max(
        pool,
        key=lambda c: (
            float(c["total_score"]),
            CERTAINTY_RANK.get(c.get("certainty") or "", 0),
            1 if c.get("named_event") else 0,
            float(c["dimensions"].get("historical_divergence") or 0),
            float(c["dimensions"].get("fan_relevance") or 0),
            float(c["dimensions"].get("causal_reach") or 0),
            c.get("candidate_id") or "",
        ),
    )
    if lead.get("scope") == "drafting_team" and not invariant_applied:
        selection_notes.append(
            "Drafting-team consequence leads because it outscored other grounded "
            "candidates (or no stronger alternative was available)."
        )

    lead = dict(lead)
    lead["invariant_applied"] = invariant_applied
    lead["selection_notes"] = selection_notes
    lead["why_selected"] = _why_selected(lead, invariant_applied)
    lead["drafting_team_ids"] = sorted(drafting_team_ids)
    return lead


def _is_generic_local(candidate: Dict[str, Any]) -> bool:
    if candidate.get("scope") != "drafting_team":
        return False
    if candidate.get("franchise_defining") and not _matches_any(
        _text_blob(candidate), GENERIC_LOCAL_PATTERNS
    ):
        # Specific franchise-identity local consequences are not "generic runway."
        return False
    return candidate.get("category") in {
        "contender_window",
        "immediate_fit",
    } or _matches_any(_text_blob(candidate), GENERIC_LOCAL_PATTERNS)


def _why_selected(lead: Dict[str, Any], invariant_applied: bool) -> str:
    dims = lead.get("dimensions") or {}
    bits = [
        f"category={lead.get('category')}",
        f"certainty={lead.get('certainty')}",
        f"score={lead.get('total_score')}",
        f"divergence={dims.get('historical_divergence')}",
        f"reach={dims.get('causal_reach')}",
        f"fan={dims.get('fan_relevance')}",
    ]
    if invariant_applied:
        bits.append("invariant=generic_local_cannot_beat_stronger")
    return "; ".join(bits)


def _baseline_lead_story() -> Dict[str, Any]:
    lead = {
        "candidate_id": "baseline-reality",
        "headline": "Reality holds",
        "summary": "The Top 3 matches the real 2020 board, so there is no fallout to score.",
        "causal_path": "No pick changed, so no historical dependency is broken.",
        "category": "immediate_fit",
        "certainty": "certain",
        "scope": "league",
        "total_score": 0.0,
        "dimensions": {},
        "bonuses": [],
        "penalties": [],
        "selection_notes": ["Baseline board."],
        "invariant_applied": False,
        "why_selected": "No material rewrite.",
        "lead_eligible": True,
        "named_entities": [],
        "teams": [],
        "multi_team": False,
        "franchise_defining": False,
        "named_event": False,
    }
    return {
        "model": LEAD_STORY_MODEL,
        "lead": lead,
        "candidates": [lead],
        "selection_notes": ["Baseline board."],
        "invariant_applied": False,
        "representation_gaps": [],
    }


def _pulled_player_ids(diff: Dict[str, Any], pack: DataPack) -> Dict[str, Dict[str, Any]]:
    """Map outside-Top-3 players pulled into the rewrite → drafting context."""
    out: Dict[str, Dict[str, Any]] = {}
    for row in (diff.get("what_changed") or {}).get("changes") or []:
        if not row.get("changed"):
            continue
        alt_id = row.get("alt_player_id")
        if not alt_id:
            continue
        curated = pack.curated_players.get(alt_id) or {}
        original = curated.get("original_pick")
        if original is None or int(original) <= 3:
            continue
        out[alt_id] = {
            "player_id": alt_id,
            "player_name": pack.player_name(alt_id),
            "to_pick": row.get("pick_number"),
            "to_team_id": row.get("team_id"),
            "to_team_name": row.get("team_name") or pack.team_name_for(row.get("team_id") or ""),
            "real_player_id": row.get("real_player_id"),
            "real_player_name": row.get("real_player_name"),
        }
    return out


def _candidate_from_ripple(
    event: Dict[str, Any], drafting: Dict[str, Any], pack: DataPack
) -> Dict[str, Any]:
    teams = list(event.get("teams") or [])
    entities = _named_entities(
        players=[event.get("player_id")] + list(event.get("related_players") or []),
        teams=teams,
        pack=pack,
        extra=[event.get("title") or ""],
    )
    category = event.get("category") or "downstream_trade"
    candidate_class = event.get("candidate_class") or {
        "downstream_trade": "downstream_trade_erased",
        "traded_pick_cascade": "draft_night_routing_changes",
        "avoided_contract": "bad_draft_or_extension_avoided",
        "cap_flexibility": "cap_flexibility_from_avoided_contract",
        "negative_outcome_avoided": "negative_outcome_avoided",
        "player_career": "franchise_era_or_identity_disappears",
        "franchise_turning_point": "franchise_era_or_identity_disappears",
    }.get(category, category)
    return {
        "candidate_id": f"ripple:{event.get('event_id')}",
        "source": "historical_ripple",
        "event_id": event.get("event_id"),
        "category": category,
        "candidate_class": candidate_class,
        "scope": "league",
        "headline": event.get("headline") or event.get("title") or "A historical hinge disappears",
        "summary": event.get("summary") or "",
        "causal_path": _fill_causal(event.get("causal_path") or "", drafting),
        "certainty": event.get("erasure_certainty") or "certain",
        "confidence": event.get("confidence") or "Low",
        "significance": int(event.get("significance") or 0),
        "fan_relevance_rating": int(event.get("fan_relevance") or 0),
        "teams": teams,
        "players": [event.get("player_id")]
        + [p for p in (event.get("related_players") or []) if p],
        "multi_team": bool(event.get("multi_team")),
        "franchise_defining": bool(event.get("franchise_defining")),
        "named_event": bool(event.get("named_event")),
        "named_entities": entities,
        "drafting_team_id": drafting.get("to_team_id"),
        "trigger_player_id": event.get("player_id"),
        "lead_eligible": True,
        "cluster_key": f"event:{event.get('event_id')}",
    }


def _candidate_from_inference(
    event: Dict[str, Any],
    inference: Dict[str, Any],
    drafting: Dict[str, Any],
    pack: DataPack,
    lead_eligible: bool,
) -> Dict[str, Any]:
    teams = list(inference.get("teams") or event.get("teams") or [])
    claim = inference.get("claim") or ""
    certainty = inference.get("certainty") or "strong_inference"
    cid_slug = re.sub(r"[^a-z0-9]+", "-", claim.lower()).strip("-")[:48]
    inferred_category = (
        inference.get("category")
        or (
            "cap_flexibility"
            if "flexibility" in claim.lower() or "cap" in claim.lower()
            else "franchise_turning_point"
            if event.get("franchise_defining")
            else "roster_construction"
        )
    )
    return {
        "candidate_id": f"inference:{event.get('event_id')}:{cid_slug}",
        "source": "historical_ripple_inference",
        "event_id": event.get("event_id"),
        "category": inferred_category,
        "candidate_class": inference.get("candidate_class")
        or (
            "cap_flexibility_from_avoided_contract"
            if inferred_category == "cap_flexibility"
            else "franchise_era_or_identity_disappears"
        ),
        "scope": "league",
        "headline": claim,
        "summary": (
            f"{claim} (certainty: {certainty}). Root event: "
            f"{event.get('title') or event.get('event_id')}."
        ),
        "causal_path": _fill_causal(event.get("causal_path") or "", drafting),
        "certainty": certainty,
        "confidence": "Low" if certainty == "speculative" else (event.get("confidence") or "Low"),
        "significance": int(inference.get("significance") or max(0, int(event.get("significance") or 0) - 1)),
        "fan_relevance_rating": int(event.get("fan_relevance") or 0) - (0 if certainty == "strong_inference" else 2),
        "teams": teams,
        "players": [event.get("player_id")],
        "multi_team": len(set(teams)) > 1,
        "franchise_defining": bool(event.get("franchise_defining")),
        "named_event": bool(event.get("named_event")),
        "named_entities": _named_entities(
            players=[event.get("player_id")], teams=teams, pack=pack, extra=[claim]
        ),
        "drafting_team_id": drafting.get("to_team_id"),
        "trigger_player_id": event.get("player_id"),
        "lead_eligible": lead_eligible,
        "cluster_key": f"event:{event.get('event_id')}",
    }


def _candidate_from_displacement(
    entry: Dict[str, Any], pack: DataPack
) -> Dict[str, Any]:
    player_id = entry.get("player_id")
    teams = []
    for key in (
        "original_team_id",
        "eventual_team_id",
        "real_world_team_id",
        "to_team_id",
    ):
        tid = entry.get(key)
        if tid and tid not in teams:
            teams.append(tid)
    # Destination that lost him is the historical hinge; drafting team is secondary.
    affected = [
        tid
        for tid in (
            entry.get("real_world_team_id"),
            entry.get("eventual_team_id"),
            entry.get("original_team_id"),
        )
        if tid
    ]
    multi = len({t for t in affected if t}) > 1 or (
        entry.get("original_team_id")
        and entry.get("eventual_team_id")
        and entry.get("original_team_id") != entry.get("eventual_team_id")
    )
    tier = entry.get("value_lost_tier") or entry.get("lost_value_tier") or "low"
    significance = {"high": 8, "medium": 5, "low": 2}.get(tier, 2)
    if entry.get("conference_landscape_changes"):
        significance += 1
    headline = (
        entry.get("path_removed_summary")
        or entry.get("headline")
        or "A real-world path is removed"
    )
    why = (entry.get("why_it_mattered") or "").lower()
    value_summary = (entry.get("value_lost_summary") or "").lower()
    if "helps" in why and tier == "low":
        category = "negative_outcome_avoided"
    elif "contract" in value_summary or "extension" in value_summary:
        category = "avoided_contract"
    elif entry.get("direct_or_downstream") == "downstream" and multi:
        category = "downstream_trade"
    elif tier == "high":
        category = "franchise_turning_point"
    else:
        category = "roster_construction"
    causal = (
        f"{entry.get('player_name') or player_id} is drafted by "
        f"{entry.get('to_team_name') or entry.get('to_team_id')} at pick "
        f"{entry.get('to_pick')} → never reaches "
        f"{entry.get('original_team_name') or entry.get('original_team_id')}"
    )
    if entry.get("eventual_team_id") and entry.get("eventual_team_id") != entry.get(
        "original_team_id"
    ):
        causal += (
            f" → the later path to {entry.get('eventual_team_name') or entry.get('eventual_team_id')} "
            f"cannot occur in its real form"
        )
    causal += f". {entry.get('why_it_mattered') or ''}".strip()

    return {
        "candidate_id": f"displacement:{player_id}",
        "source": "displacement",
        "event_id": None,
        "category": category,
        "candidate_class": {
            "downstream_trade": "downstream_trade_erased",
            "franchise_turning_point": "franchise_era_or_identity_disappears",
            "avoided_contract": "bad_draft_or_extension_avoided",
            "negative_outcome_avoided": "negative_outcome_avoided",
            "roster_construction": "no_meaningful_downstream_ripple"
            if tier == "low"
            else "franchise_era_or_identity_disappears",
        }.get(category, "no_meaningful_downstream_ripple"),
        "scope": "league",
        "headline": headline,
        "summary": entry.get("value_lost_summary") or entry.get("why_it_mattered") or "",
        "causal_path": causal,
        "certainty": "certain"
        if entry.get("direct_or_downstream") == "downstream"
        else "strong_inference",
        "confidence": entry.get("confidence") or "Low",
        "significance": significance,
        "fan_relevance_rating": significance,
        "teams": teams,
        "players": [player_id] if player_id else [],
        "multi_team": bool(multi),
        "franchise_defining": tier == "high"
        or (entry.get("value_type") == "franchise identity reset"),
        "named_event": bool(entry.get("path_removed_summary")),
        "named_entities": _named_entities(
            players=[player_id],
            teams=teams,
            pack=pack,
            extra=[headline],
        ),
        "drafting_team_id": entry.get("to_team_id"),
        "trigger_player_id": player_id,
        "lead_eligible": True,
        "cluster_key": f"player-path:{player_id}",
    }


def _candidate_from_impact_card(
    card: Dict[str, Any], pack: DataPack
) -> Dict[str, Any]:
    team_id = card.get("team_id")
    peak = int(card.get("peak_win_delta") or 0)
    identity = int(card.get("identity_shift") or 0)
    factor = card.get("primary_factor") or ""
    headline = card.get("headline") or (
        f"{short_team_name(card.get('team_name'))} move via "
        f"{card.get('alt_player_name')} instead of {card.get('real_player_name')}"
    )
    headline_l = headline.lower()
    if "lose their franchise identity" in headline_l or (
        peak < 0 and identity >= 3 and card.get("real_player_id") in {
            "lamelo-ball",
            "anthony-edwards",
        }
    ):
        category = "franchise_turning_point"
    elif factor == "late-window contention fit" or (
        abs(peak) >= 3 and "window" in factor
    ):
        category = "contender_window"
    elif abs(peak) <= 1 and identity >= 2:
        category = "franchise_turning_point"
    elif peak != 0:
        category = "immediate_fit"
    else:
        category = "roster_construction"
    causal = (
        f"Pick {card.get('pick_number')}: {card.get('alt_player_name')} instead of "
        f"{card.get('real_player_name')} on {card.get('team_name')} → "
        f"modeled {peak:+d} peak win delta"
        f"{' and identity shift ' + str(identity) if identity else ''} "
        f"(primary factor: {factor or 'fit'})."
    )
    return {
        "candidate_id": f"local:{team_id}:{card.get('alt_player_id')}",
        "source": "impact_card",
        "event_id": None,
        "category": category,
        "scope": "drafting_team",
        "headline": headline,
        "summary": card.get("story_line") or "",
        "causal_path": causal,
        "certainty": "strong_inference",
        "confidence": card.get("confidence") or "Low",
        "significance": min(9, abs(peak) + identity + (2 if card.get("final_band_changed") else 0)),
        "fan_relevance_rating": min(
            8, abs(peak) + (3 if team_id == "golden-state-warriors" else 1) + identity
        ),
        "teams": [team_id] if team_id else [],
        "players": [
            p
            for p in (card.get("alt_player_id"), card.get("real_player_id"))
            if p
        ],
        "multi_team": False,
        "franchise_defining": identity >= 3 or category == "franchise_turning_point",
        "named_event": False,
        "named_entities": _named_entities(
            players=[card.get("alt_player_id"), card.get("real_player_id")],
            teams=[team_id],
            pack=pack,
            extra=[headline],
        ),
        "drafting_team_id": team_id,
        "trigger_player_id": card.get("alt_player_id"),
        "peak_win_delta": peak,
        "identity_shift": identity,
        "lead_eligible": True,
        "cluster_key": f"local:{team_id}",
        "candidate_class": (
            "franchise_loses_drafted_star"
            if category == "franchise_turning_point" and peak < 0
            else "contender_window_changes"
            if category == "contender_window"
            else "franchise_gains_different_star"
            if peak > 0 and identity >= 2
            else "local_roster_fit_is_biggest_story"
        ),
    }


def _fill_causal(template: str, drafting: Dict[str, Any]) -> str:
    text = template
    replacements = {
        "{player}": drafting.get("player_name") or drafting.get("player_id") or "the player",
        "{drafting_team}": drafting.get("to_team_name")
        or drafting.get("to_team_id")
        or "the drafting team",
        "{pick}": str(drafting.get("to_pick") or ""),
    }
    for key, value in replacements.items():
        text = text.replace(key, value)
    if drafting.get("to_team_name") and drafting.get("to_team_name") not in text:
        text = (
            f"{drafting.get('to_team_name')} draft {drafting.get('player_name')} "
            f"at pick {drafting.get('to_pick')}. {text}"
        )
    return text.strip()


def _named_entities(
    players: Sequence[Optional[str]],
    teams: Sequence[Optional[str]],
    pack: DataPack,
    extra: Sequence[str],
) -> List[str]:
    names: List[str] = []
    for pid in players:
        if not pid:
            continue
        name = pack.player_name(pid)
        # Related players outside the curated board keep their raw id slug readable.
        if name == pid and "-" in pid:
            name = pid.replace("-", " ").title()
        names.append(name)
    for tid in teams:
        if not tid:
            continue
        names.append(pack.team_name_for(tid))
    for blob in extra:
        if blob:
            names.append(str(blob))
    # Preserve order, drop empties/dupes.
    seen = set()
    out: List[str] = []
    for n in names:
        key = n.lower().strip()
        if not key or key in seen:
            continue
        seen.add(key)
        out.append(n)
    return out


def _score_historical_divergence(c: Dict[str, Any]) -> float:
    base = float(c.get("significance") or 0)
    if c.get("named_event"):
        base += 1.5
    if c.get("certainty") == "certain":
        base += 1.0
    if c.get("source") in {"historical_ripple", "historical_ripple_inference"}:
        base += 1.0
    if c.get("scope") == "drafting_team" and c.get("category") in {
        "contender_window",
        "immediate_fit",
    }:
        base *= 0.55
    return max(0.0, min(10.0, base))


def _score_causal_reach(c: Dict[str, Any]) -> float:
    teams = {t for t in (c.get("teams") or []) if t}
    players = {p for p in (c.get("players") or []) if p}
    score = len(teams) * 2.2 + min(3, len(players)) * 1.1
    if c.get("multi_team"):
        score += 2.0
    if c.get("scope") == "drafting_team":
        score = min(score, 4.0)
    return max(0.0, min(10.0, score))


def _score_fan_relevance(c: Dict[str, Any]) -> float:
    rating = float(c.get("fan_relevance_rating") or c.get("significance") or 0)
    if c.get("named_event"):
        rating += 1.0
    if c.get("franchise_defining"):
        rating += 1.0
    return max(0.0, min(10.0, rating))


def _score_specificity(c: Dict[str, Any]) -> float:
    score = 2.0
    text = _text_blob(c)
    if c.get("named_event"):
        score += 3.0
    if re.search(r"\b20\d{2}\b", text) or re.search(r"\b20\d{2}-\d{2}\b", text):
        score += 1.0
    if len(c.get("named_entities") or []) >= 3:
        score += 2.0
    elif len(c.get("named_entities") or []) >= 2:
        score += 1.0
    if re.search(r"\btrade\b|\bdraft-night\b|\bpath\b", text, re.I):
        score += 1.0
    if c.get("scope") == "drafting_team" and _matches_any(text, GENERIC_LOCAL_PATTERNS):
        score -= 2.5
    return max(0.0, min(10.0, score))


def _score_surprise(c: Dict[str, Any], drafting_team_ids: set) -> float:
    if c.get("scope") == "drafting_team":
        # Local improvement is the obvious read.
        peak = abs(int(c.get("peak_win_delta") or 0))
        return max(1.0, 4.0 - peak * 0.35)
    teams = set(c.get("teams") or [])
    # High surprise when the story leaves the drafting teams.
    if teams and teams.isdisjoint(drafting_team_ids):
        return 9.0
    if c.get("multi_team"):
        return 7.5
    return 6.0


def _score_franchise_identity(c: Dict[str, Any]) -> float:
    if c.get("franchise_defining"):
        return 8.5 if c.get("multi_team") else 7.5
    if c.get("category") in {"franchise_turning_point", "downstream_trade", "player_career"}:
        return 6.5
    if c.get("identity_shift"):
        return min(8.0, 3.0 + float(c["identity_shift"]))
    if c.get("category") == "contender_window":
        return 3.5
    return 2.5


def _score_confidence(c: Dict[str, Any]) -> float:
    certainty = CERTAINTY_RANK.get(c.get("certainty") or "", 1)
    band = {"Medium": 2, "Low": 1}.get(c.get("confidence") or "Low", 1)
    score = certainty * 2.4 + band * 1.6
    if c.get("source") == "historical_ripple" and c.get("certainty") == "certain":
        score += 1.5
    return max(0.0, min(10.0, score))


def _score_novelty(c: Dict[str, Any]) -> float:
    text = _text_blob(c)
    score = 7.0
    if _matches_any(text, WARRIORS_NOVELTY_PATTERNS):
        score -= 4.0
    if _matches_any(text, GENERIC_LOCAL_PATTERNS):
        score -= 3.0
    if c.get("named_event") and c.get("scope") != "drafting_team":
        score += 2.0
    return max(0.0, min(10.0, score))


def _representation_gaps(
    diff: Dict[str, Any],
    pack: DataPack,
    cards: Sequence[Dict[str, Any]],
    disp_entries: Sequence[Dict[str, Any]],
    scored: Sequence[Dict[str, Any]],
) -> List[Dict[str, str]]:
    """Flag approved candidate classes the current data/model cannot yet represent."""
    gaps: List[Dict[str, str]] = []
    classes_present = {
        str(c.get("candidate_class") or c.get("category") or "") for c in scored
    }
    text = " ".join(_text_blob(c) for c in scored)

    # Stay-with-drafter: we never invent where an unselected real Top 3 player lands.
    replaced_real = []
    for row in (diff.get("what_changed") or {}).get("changes") or []:
        if row.get("changed") and row.get("real_player_id"):
            replaced_real.append(row["real_player_id"])
    if replaced_real:
        gaps.append(
            {
                "class": "displaced_player_lands_elsewhere",
                "status": "cannot_represent",
                "note": (
                    "Stay-with-drafter reports erased history for players pulled into "
                    "the Top 3; it does not invent alternate destinations for real "
                    f"Top 3 players who were not selected ({', '.join(replaced_real)})."
                ),
            }
        )

    if "cap_flexibility" not in classes_present and "cap flexibility" not in text:
        if any(e.get("player_id") == "patrick-williams" for e in disp_entries) or any(
            c.get("alt_player_id") == "patrick-williams" for c in cards
        ):
            # If Williams is in play but no cap candidate appeared, flag a data gap.
            if not any(
                c.get("category") in {"cap_flexibility", "avoided_contract"}
                for c in scored
            ):
                gaps.append(
                    {
                        "class": "cap_flexibility_from_avoided_contract",
                        "status": "missing_or_weak",
                        "note": "Need structured contract/cap ripple rows to compete.",
                    }
                )

    # Contracts / cap are ignored by locked MVP assumptions except as authored ripples.
    if not pack.historical_ripples_by_player and not any(
        c.get("category") in {"avoided_contract", "cap_flexibility"} for c in scored
    ):
        gaps.append(
            {
                "class": "bad_draft_or_extension_avoided",
                "status": "data_dependent",
                "note": "Only representable when historical-ripples.json encodes the contract hinge.",
            }
        )

    return gaps


def _cluster_champion_key(c: Dict[str, Any]) -> Tuple:
    """Within one idea-cluster, prefer rooted certain events over inference rewrites."""
    return (
        1 if c.get("lead_eligible", True) else 0,
        CERTAINTY_RANK.get(c.get("certainty") or "", 0),
        1 if c.get("source") == "historical_ripple" else 0,
        1 if c.get("named_event") else 0,
        float(c.get("total_score") or 0),
        c.get("candidate_id") or "",
    )


def _apply_cluster_novelty(scored: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
    """Penalize near-duplicate rewrites of the same underlying idea after the best one."""
    by_cluster: Dict[str, List[Dict[str, Any]]] = {}
    for c in scored:
        key = c.get("cluster_key") or c["candidate_id"]
        by_cluster.setdefault(key, []).append(c)

    adjusted: List[Dict[str, Any]] = []
    for key, members in by_cluster.items():
        ordered = sorted(members, key=_cluster_champion_key, reverse=True)
        for count, c in enumerate(ordered):
            item = dict(c)
            if count > 0:
                pen = 6.0 + 3.0 * (count - 1)
                item["total_score"] = round(float(item["total_score"]) - pen, 3)
                pens = list(item.get("penalties") or [])
                pens.append({"code": "duplicate_cluster_rewrite", "amount": pen})
                item["penalties"] = pens
                # Supporting inferences remain visible but rarely lead once clustered.
                if item.get("source") == "historical_ripple_inference":
                    item["lead_eligible"] = False
            adjusted.append(item)

    adjusted.sort(
        key=lambda c: (
            float(c["total_score"]),
            float((c.get("dimensions") or {}).get("historical_divergence") or 0),
            c["candidate_id"],
        ),
        reverse=True,
    )
    return adjusted


def _text_blob(c: Dict[str, Any]) -> str:
    return " ".join(
        str(c.get(k) or "")
        for k in ("headline", "summary", "causal_path", "category")
    ).lower()


def _matches_any(text: str, patterns: Sequence[str]) -> bool:
    return any(re.search(p, text, re.I) for p in patterns)


def lead_headline_from_story(lead_story: Dict[str, Any], fallback: str) -> str:
    lead = (lead_story or {}).get("lead") or {}
    headline = (lead.get("headline") or "").strip()
    return headline or fallback
