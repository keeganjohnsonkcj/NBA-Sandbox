"""
Lead Story Selector — two-stage consequence ranking for Redraft Lab: 2020.

Stage 1 generates grounded candidate consequences from historical ripples,
displacement paths, drafting-team impact cards, and Results Brain v2 editorial
event chains.

Stage 2 scores those candidates on historical divergence, causal reach, fan
relevance, specificity, surprise, franchise identity, confidence, novelty, plus
inspectable v2 signals (temporal distance, causal depth, organizational
identity, editorial boldness, obviousness, and support).

Governing question: what is the most important and compelling piece of
recognizable NBA reality that changes in this scenario?

Categories compete; none is an automatic winner. Multi-team reach is a scoring
signal, not a hard preference. A highly significant local franchise consequence
may correctly beat a weaker multi-team ripple. A deeper dated organizational
spine may correctly beat a broader selection-restatement cascade.

Locked constraints preserved:
- deterministic, no LLM
- stay-with-drafter (we report erased history; we do not invent replacement trades)
- never promote exact alternate championship/series/award winners as fact
"""

from __future__ import annotations

import re
from typing import Any, Dict, List, Optional, Sequence, Tuple

from . import editorial_brain, knowledge
from .data_pack import DataPack
from .win_delta import short_team_name

LEAD_STORY_MODEL = "lead_story_v2"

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
# `explicit_top3_reassignment` is a narrow synthesis class for user-specified
# Top 3 destination changes (both sides known). It does not invent picks 4–14
# destinations and does not reopen stay-with-drafter.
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
    "localized_roster_consequence",
    "explicit_top3_reassignment",
    # Synthesis across distinct board + erased-path clusters (not a score retune).
    "whole_board_cascade",
    # Results Brain v2 — dated organizational / incentive spines.
    "organizational_identity_chain",
    "dated_editorial_projection",
    "league_incentive_shift",
)

# Consequence classes that can count toward cascade breadth.
_CASCADE_ATOM_CLASSES = frozenset(
    {
        "franchise_loses_drafted_star",
        "downstream_trade_erased",
        "draft_night_routing_changes",
        "franchise_era_or_identity_disappears",
        "explicit_top3_reassignment",
    }
)

# Cascade soft-select margin: may win when within this of the top standalone score.
_CASCADE_SCORE_MARGIN = 1.5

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

# Penalize stock dynasty/runway phrasing only — not every Warriors or Curry mention.
WARRIORS_NOVELTY_PATTERNS = (
    r"\blate-steph\b",
    r"\blate-window\b",
    r"\bcleanest\b.{0,40}\brunway\b",
    r"\brunway\b.{0,40}\b(warriors|steph|curry)\b",
    r"\b(warriors|steph|curry)\b.{0,40}\brunway\b",
    r"\btwo-timeline\b",
    r"\bextended contention\b",
    r"\bextended window\b",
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
    horizon = editorial_brain.editorial_horizon(pack)

    if not material:
        return _baseline_lead_story(horizon)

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
    lead = dict(lead)
    lead["hero_package"] = editorial_brain.build_hero_package(
        lead, scored, pack, diff
    )
    # Compatibility: headline/summary mirror the declarative hero.
    hero = lead["hero_package"]
    if hero.get("declaration"):
        lead["headline"] = hero["declaration"]
    if hero.get("impact_summary"):
        lead["summary"] = hero["impact_summary"]
    gaps = _representation_gaps(diff, pack, cards, disp_entries, scored)
    return {
        "model": LEAD_STORY_MODEL,
        "editorial_consequence_horizon": horizon,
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

    # Explicit Top 3 assignment synthesis first so impact-card stock copy can
    # share a cluster and lose to the more direct board-assignment wording.
    out.extend(_candidates_from_board_assignments(diff, pack, cards))
    out.extend(
        editorial_brain.candidates_from_editorial_chains(diff, pack, pulled_ids)
    )
    complementary = editorial_brain.complementary_board_candidate(diff, pack)
    if complementary:
        out.append(complementary)
    out.extend(_candidates_cross_franchise_synthesis(diff, pack, out))
    out.extend(_candidates_gain_plus_ripple_synthesis(diff, pack, out))
    out.extend(_candidates_whole_board_cascade(diff, pack, out))

    for card in cards:
        out.append(_candidate_from_impact_card(card, pack))

    out.extend(_candidates_localized_roster_framing(diff, pack, cards, disp_entries, out))

    # Deduplicate exact candidate ids while preserving first rich version.
    seen = set()
    unique: List[Dict[str, Any]] = []
    for cand in out:
        enriched = editorial_brain.enrich_localized_roster_structural(cand)
        cid = enriched["candidate_id"]
        if cid in seen:
            continue
        seen.add(cid)
        unique.append(enriched)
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
    v2 = editorial_brain.score_v2_dimensions(candidate)
    dims.update(v2)

    weighted = (
        dims["historical_divergence"] * 1.35
        + dims["causal_reach"] * 1.15
        + dims["fan_relevance"] * 1.10
        + dims["specificity"] * 1.05
        + dims["surprise"] * 1.00
        + dims["franchise_identity"] * 1.10
        + dims["confidence"] * 0.90
        + dims["novelty"] * 0.85
        + dims["temporal_distance"] * 0.55
        + dims["causal_depth"] * 0.65
        + dims["organizational_identity"] * 0.70
        + dims["historical_specificity"] * 0.45
        + dims["editorial_boldness"] * 0.50
        + dims["causal_support"] * 0.55
        + dims["league_reach"] * 0.25
        - dims["obviousness"] * 0.90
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
    if certainty == "speculative" and not candidate.get(
        "allows_editorial_projection_lead"
    ):
        pen = 20.0
        total -= pen
        penalties.append({"code": "speculative_overreach", "amount": pen})
        candidate = dict(candidate)
        candidate["lead_eligible"] = False
    elif certainty == "speculative" and candidate.get("allows_editorial_projection_lead"):
        # Evidence-gated editorial projections remain lead-eligible at Medium/Low.
        pen = 4.0
        total -= pen
        penalties.append({"code": "labeled_editorial_projection", "amount": pen})
    elif certainty == "strong_inference" and dims["confidence"] < 4:
        pen = 4.0
        total -= pen
        penalties.append({"code": "thin_evidence", "amount": pen})

    total, penalties, candidate = editorial_brain.apply_claim_aware_guardrails(
        candidate, total, penalties
    )

    # Named certain events already score via divergence/confidence/specificity.
    # Only material hinges get a small extra nudge — never a flat +8 for every
    # certain named path (Hayes dead-end, Toppin bench path, etc.).
    if (
        candidate.get("source") == "historical_ripple"
        and candidate.get("certainty") == "certain"
        and candidate.get("named_event")
    ):
        sig = int(candidate.get("significance") or 0)
        fan = int(candidate.get("fan_relevance_rating") or 0)
        if sig >= 9 and fan >= 8:
            bonus = 5.0
        elif sig >= 8 and fan >= 7:
            bonus = 2.5
        elif sig >= 7 and fan >= 6:
            bonus = 1.0
        else:
            bonus = 0.0
        if bonus:
            total += bonus
            bonuses.append({"code": "named_certain_historical_event", "amount": bonus})

    if candidate.get("source") == "editorial_event_chain":
        bonus = 6.0
        # Supported multi-year spines earn the temporal nudge from year 4 onward
        # (do not invent a later endpoint solely to clear a 5-year gate).
        if int(candidate.get("supported_temporal_distance") or 0) >= 4:
            bonus += 3.0
        if candidate.get("allows_editorial_projection_lead"):
            bonus += 2.0
        total += bonus
        bonuses.append({"code": "dated_organizational_spine", "amount": bonus})

        # Light, inspectable package-signal influence (all six fields).
        signals = candidate.get("package_signals") or {}
        coherence = float(signals.get("causal_coherence") or 0)
        hinge = float(signals.get("shared_hinge_strength") or 0)
        downstream = float(signals.get("downstream_connectivity") or 0)
        complexity = float(signals.get("bundle_complexity") or 0)
        collision = float(signals.get("independent_hero_collision") or 0)
        load = float(signals.get("reader_cognitive_load") or 0)
        arch = str(candidate.get("package_architecture") or "")
        signal_delta = 0.0
        if coherence >= 8:
            signal_delta += 1.5
        if hinge >= 8 and arch == "causal_braid":
            signal_delta += 1.0
        if downstream >= 8:
            signal_delta += 0.8
        if complexity >= 7 and coherence < 8:
            signal_delta -= 1.5
        if collision >= 6:
            signal_delta -= 1.2
        if load >= 7:
            signal_delta -= 1.0
        if signal_delta:
            total += signal_delta
            bonuses.append(
                {
                    "code": "package_selection_signals",
                    "amount": round(signal_delta, 3),
                }
            )

    # Calibration: a singular franchise-face identity may lead when that player
    # is visibly reassigned inside the Top 3 (not merely omitted). Transparent,
    # architecture-gated rule — not a player-ID override.
    arch = str(candidate.get("package_architecture") or "")
    if (
        arch.startswith("singular_")
        and candidate.get("trigger_reassigned_in_top3")
        and int(candidate.get("fan_relevance_rating") or candidate.get("fan_relevance") or 0)
        >= 10
        and int(candidate.get("significance") or 0) >= 10
    ):
        bonus = 14.0
        total += bonus
        bonuses.append({"code": "singular_franchise_face_dominance", "amount": bonus})

    if candidate.get("candidate_class") == "league_incentive_shift":
        bonus = 11.0 if candidate.get("allows_editorial_projection_lead") else 5.0
        total += bonus
        bonuses.append({"code": "structural_incentive_consequence", "amount": bonus})

    # Minor avoided-dead-end / low-sig named paths must not outrank star losses.
    if (
        candidate.get("category") == "negative_outcome_avoided"
        and int(candidate.get("significance") or 0) <= 4
    ):
        pen = 14.0
        total -= pen
        penalties.append({"code": "minor_negative_outcome", "amount": pen})

    if candidate.get("localized_roster_framing"):
        bonus = 10.0
        total += bonus
        bonuses.append({"code": "localized_roster_consequence_framing", "amount": bonus})

    if candidate.get("board_role") == "loss_plus_ripple":
        # Cornerstone displacement (e.g. peak franchise-identity stars) can join
        # a major erased path; lesser star losses get a lighter synthesis bump.
        if float(candidate.get("primary_star_significance") or 0) >= 10:
            bonus = 5.0
        else:
            bonus = 3.0
        total += bonus
        bonuses.append({"code": "cross_franchise_synthesis", "amount": bonus})

    if candidate.get("board_role") == "gain_plus_ripple":
        bonus = 1.5
        total += bonus
        bonuses.append({"code": "cross_franchise_synthesis", "amount": bonus})

    if candidate.get("board_role") == "whole_board_cascade":
        # Breadth bonus for this class only — does not retune other candidate classes.
        n_clusters = int(candidate.get("cascade_cluster_count") or 0)
        n_types = int(candidate.get("cascade_type_count") or 0)
        n_paths = int(candidate.get("cascade_path_count") or 0)
        bonus = 4.0
        if n_clusters >= 4:
            bonus += 2.0
        if n_types >= 3:
            bonus += 1.5
        if n_paths >= 3:
            bonus += 1.0
        bonus = min(8.0, bonus)
        total += bonus
        bonuses.append({"code": "whole_board_cascade", "amount": bonus})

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
            "headline": "The rewrite reshapes roster incentives more than the title board",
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

    def _lead_key(c: Dict[str, Any]) -> tuple:
        return (
            float(c["total_score"]),
            float(c.get("primary_star_significance") or 0),
            CERTAINTY_RANK.get(c.get("certainty") or "", 0),
            float(c["dimensions"].get("fan_relevance") or 0),
            float(c["dimensions"].get("historical_divergence") or 0),
            1 if c.get("candidate_class") == "explicit_top3_reassignment" else 0,
            float(c["dimensions"].get("causal_reach") or 0),
            c.get("candidate_id") or "",
        )

    lead = max(pool, key=_lead_key)

    # Soft cascade preference: only when a qualifying whole-board cascade is
    # already competitive with the best standalone consequence (not a free win
    # for mentioning more teams). Yields to a deeper dated organizational spine
    # that already outscores the cascade on transparent dimensions.
    cascades = [
        c
        for c in pool
        if c.get("board_role") == "whole_board_cascade"
        and c.get("lead_eligible", True)
        and int(c.get("cascade_cluster_count") or 0) >= 3
    ]
    if cascades:
        best_cascade = max(cascades, key=_lead_key)
        others = [c for c in pool if c.get("candidate_id") != best_cascade.get("candidate_id")]
        best_other = max(others, key=_lead_key) if others else None
        cascade_score = float(best_cascade.get("total_score") or 0)
        other_score = float(best_other.get("total_score") or 0) if best_other else 0.0
        deeper_spine = bool(
            best_other
            and best_other.get("candidate_class")
            in {
                "organizational_identity_chain",
                "dated_editorial_projection",
                "league_incentive_shift",
            }
            and other_score + 1e-9 > cascade_score
            and float((best_other.get("dimensions") or {}).get("temporal_distance") or 0)
            >= 6.0
            and float((best_other.get("dimensions") or {}).get("obviousness") or 10)
            <= 4.0
        )
        if deeper_spine:
            selection_notes.append(
                "Dated organizational spine retained over whole-board cascade: "
                "higher score with stronger temporal distance and lower obviousness."
            )
            lead = best_other
        elif best_other is None or cascade_score + 1e-9 >= other_score - _CASCADE_SCORE_MARGIN:
            if lead.get("candidate_id") != best_cascade.get("candidate_id"):
                selection_notes.append(
                    "Whole-board cascade preferred: ≥3 distinct franchise-path "
                    "consequences remain competitive with the strongest single hinge."
                )
            lead = best_cascade

    if lead.get("scope") == "drafting_team" and not invariant_applied:
        selection_notes.append(
            "Drafting-team consequence leads because it outscored other grounded "
            "candidates (or no stronger alternative was available)."
        )

    lead = dict(lead)
    lead["invariant_applied"] = invariant_applied
    lead["selection_notes"] = selection_notes
    # Human pairwise preferences: reorder named collisions without changing scores.
    from .pairwise_calibration import apply_pairwise_preferences

    lead, pairwise_notes = apply_pairwise_preferences(lead, pool)
    for note in pairwise_notes:
        if note not in lead["selection_notes"]:
            lead["selection_notes"].append(note)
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


def _baseline_lead_story(
    horizon: Optional[Dict[str, Any]] = None,
) -> Dict[str, Any]:
    hero = editorial_brain.baseline_hero_package()
    lead = {
        "candidate_id": "baseline-reality",
        "headline": hero["declaration"],
        "summary": hero["impact_summary"],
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
        "hero_package": hero,
        "start_year": 2020,
        "end_year": 2020,
        "time_span_label": hero["kicker"],
        "confidence": "Medium",
    }
    return {
        "model": LEAD_STORY_MODEL,
        "editorial_consequence_horizon": horizon
        or {
            "label": "2020 draft through 2026 offseason",
            "start_year": 2020,
            "end_year": 2026,
            "note": (
                "Editorial / historical consequence context only. "
                "Numerical standings fallout remains locked through 2024-25."
            ),
        },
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


def _original_pick(pack: DataPack, player_id: Optional[str]) -> Optional[int]:
    if not player_id:
        return None
    curated = pack.curated_players.get(player_id) or {}
    raw = curated.get("original_pick")
    if raw is None:
        return None
    try:
        return int(raw)
    except (TypeError, ValueError):
        return None


def _is_real_top3(pack: DataPack, player_id: Optional[str]) -> bool:
    pick = _original_pick(pack, player_id)
    return pick is not None and pick <= 3


def _is_franchise_star(pack: DataPack, player_id: Optional[str]) -> bool:
    """Star importance from impact-model structure — not player-name hardcoding."""
    if not player_id:
        return False
    model = knowledge.player_model(pack, player_id)
    tier = model.get("impact_tier") or "C"
    identity = int(model.get("franchise_identity_value") or 0)
    peak = int(model.get("peak_win_impact") or 0)
    outcome = str(model.get("five_year_outcome_tier") or "")
    if tier == "A":
        return True
    if identity >= 7:
        return True
    if tier == "B" and (identity >= 6 or peak >= 4):
        return True
    if "franchise" in outcome or "all-star" in outcome:
        return identity >= 6 or peak >= 4
    return False


def _star_significance(pack: DataPack, player_id: str) -> int:
    model = knowledge.player_model(pack, player_id)
    tier = model.get("impact_tier") or "C"
    identity = int(model.get("franchise_identity_value") or 0)
    peak = int(model.get("peak_win_impact") or 0)
    tier_bump = {"A": 2, "B": 1, "C": 0, "D": 0}.get(str(tier), 0)
    return max(1, min(10, max(identity, peak + 2) + tier_bump))


def _star_fan_relevance(pack: DataPack, player_id: str) -> int:
    model = knowledge.player_model(pack, player_id)
    identity = int(model.get("franchise_identity_value") or 0)
    status = str(model.get("current_league_value_status") or "")
    bump = 0
    if any(
        token in status
        for token in ("top-tier", "franchise", "all-star", "max", "premium")
    ):
        bump = 1
    return max(1, min(10, identity + bump))


def _lead_team_label(team_name: str) -> str:
    """City/region label for fan-facing headlines (avoids 'Hornets passes')."""
    name = str(team_name or "").strip()
    for prefix in (
        "Golden State",
        "Minnesota",
        "San Antonio",
        "New York",
        "Oklahoma City",
        "Los Angeles",
        "New Orleans",
    ):
        if name.startswith(prefix):
            return prefix
    parts = name.split()
    if len(parts) >= 2:
        return " ".join(parts[:-1])
    return name or short_team_name(name)


def _clause_from_headline(headline: str, fallback: str = "a historical path") -> str:
    """Normalize a ripple headline for mid-sentence use (no trailing period; demote The)."""
    clause = (headline or "").strip().rstrip(".")
    if not clause:
        clause = fallback
    if clause.startswith("The "):
        clause = "the " + clause[4:]
    return clause


def _changed_picks(diff: Dict[str, Any]) -> List[Dict[str, Any]]:
    return [
        row
        for row in (diff.get("what_changed") or {}).get("changes") or []
        if row.get("changed") and row.get("alt_player_id") and row.get("real_player_id")
    ]


def _alt_top3_player_ids(diff: Dict[str, Any]) -> set:
    ids = set()
    for row in (diff.get("what_changed") or {}).get("changes") or []:
        if row.get("alt_player_id"):
            ids.add(row["alt_player_id"])
    # what_changed usually lists all three picks; also check board if present.
    for row in (diff.get("alternate_board") or {}).get("picks") or []:
        if row.get("player_id"):
            ids.add(row["player_id"])
    for row in (diff.get("alt_picks") or []) if isinstance(diff.get("alt_picks"), list) else []:
        if isinstance(row, dict) and row.get("player_id"):
            ids.add(row["player_id"])
    return ids


def _card_by_team(cards: Sequence[Dict[str, Any]]) -> Dict[str, Dict[str, Any]]:
    out: Dict[str, Dict[str, Any]] = {}
    for card in cards:
        tid = card.get("team_id")
        if tid:
            out[str(tid)] = card
    return out


def _candidates_from_board_assignments(
    diff: Dict[str, Any],
    pack: DataPack,
    cards: Sequence[Dict[str, Any]],
) -> List[Dict[str, Any]]:
    """Synthesize explicit Top 3 reassignment consequences from the draft diff.

    Stay-with-drafter allows naming destinations that the user already chose in
    picks 1–3. This does not invent picks 4–14 landings or later trades.
    """
    changes = _changed_picks(diff)
    if not changes:
        return []

    out: List[Dict[str, Any]] = []
    cards_by_team = _card_by_team(cards)
    alt_dest: Dict[str, Dict[str, Any]] = {}
    for row in changes:
        alt_dest[row["alt_player_id"]] = row

    star_losses: List[Dict[str, Any]] = []
    star_gains: List[Dict[str, Any]] = []

    for row in changes:
        real_id = row["real_player_id"]
        alt_id = row["alt_player_id"]
        team_id = row.get("team_id") or ""
        team_name = row.get("team_name") or pack.team_name_for(team_id)
        label = _lead_team_label(team_name)
        pick = row.get("pick_number")
        real_name = row.get("real_player_name") or pack.player_name(real_id)
        alt_name = row.get("alt_player_name") or pack.player_name(alt_id)
        card = cards_by_team.get(str(team_id)) or {}
        peak = int(card.get("peak_win_delta") or 0)
        identity_shift = int(card.get("identity_shift") or 0)

        # Franchise loses the star it actually drafted at this slot.
        if _is_franchise_star(pack, real_id) and (
            _is_real_top3(pack, real_id) or knowledge.franchise_identity_value(pack, real_id) >= 7
        ):
            sig = _star_significance(pack, real_id)
            fan = _star_fan_relevance(pack, real_id)
            headline = f"{label} takes {alt_name} over {real_name}"
            if _is_real_top3(pack, real_id) and not _is_franchise_star(pack, alt_id):
                headline = f"{label} passes on {real_name} for {alt_name}"
            summary = (
                f"{label} never drafts {real_name}, erasing the franchise path built "
                f"around that selection, and takes {alt_name} instead."
            )
            cand = {
                "candidate_id": f"board-loss:{team_id}:{real_id}",
                "source": "board_assignment",
                "event_id": None,
                "category": "franchise_turning_point",
                "candidate_class": "franchise_loses_drafted_star",
                "scope": "drafting_team",
                "headline": headline,
                "summary": summary,
                "causal_path": (
                    f"Pick {pick}: {label} selects {alt_name} instead of {real_name}. "
                    f"{real_name} never becomes that franchise's drafted centerpiece "
                    f"in this rewrite (explicit Top 3 assignment)."
                ),
                "certainty": "certain",
                "confidence": "Medium",
                "significance": sig,
                "fan_relevance_rating": fan,
                "teams": [team_id],
                "players": [real_id, alt_id],
                "multi_team": False,
                "franchise_defining": True,
                "named_event": False,
                "named_entities": _named_entities(
                    players=[real_id, alt_id], teams=[team_id], pack=pack, extra=[headline]
                ),
                "drafting_team_id": team_id,
                "trigger_player_id": alt_id,
                "peak_win_delta": peak,
                "identity_shift": max(identity_shift, knowledge.franchise_identity_value(pack, real_id)),
                "lead_eligible": True,
                "cluster_key": f"pick-change:{pick}:{team_id}",
                "board_role": "star_loss",
                "primary_star_significance": sig,
            }
            out.append(cand)
            star_losses.append(cand)

        # Franchise gains a different star via an explicit Top 3 assignment.
        if _is_franchise_star(pack, alt_id) and alt_id != real_id:
            sig = _star_significance(pack, alt_id)
            fan = _star_fan_relevance(pack, alt_id)
            # Prefer direct acquisition language over stock runway copy.
            if _is_real_top3(pack, alt_id) and _original_pick(pack, alt_id) != pick:
                headline = f"{alt_name} lands with {label}"
            else:
                headline = f"{label} drafts {alt_name} instead of {real_name}"
            summary = (
                f"The alternate Top 3 explicitly sends {alt_name} to {team_name} "
                f"in place of {real_name}."
            )
            cand = {
                "candidate_id": f"board-gain:{team_id}:{alt_id}",
                "source": "board_assignment",
                "event_id": None,
                "category": "franchise_turning_point",
                "candidate_class": "franchise_gains_different_star",
                "scope": "drafting_team",
                "headline": headline,
                "summary": summary,
                "causal_path": (
                    f"Pick {pick}: {label} drafts {alt_name} instead of {real_name}. "
                    f"This destination is user-specified inside the alternate Top 3 — "
                    f"not an invented later landing spot."
                ),
                "certainty": "certain",
                "confidence": "Medium",
                "significance": sig,
                "fan_relevance_rating": max(fan, sig - 1),
                "teams": [team_id],
                "players": [alt_id, real_id],
                "multi_team": False,
                "franchise_defining": True,
                "named_event": False,
                "named_entities": _named_entities(
                    players=[alt_id, real_id], teams=[team_id], pack=pack, extra=[headline]
                ),
                "drafting_team_id": team_id,
                "trigger_player_id": alt_id,
                "peak_win_delta": peak,
                "identity_shift": max(
                    identity_shift, knowledge.franchise_identity_value(pack, alt_id)
                ),
                "lead_eligible": True,
                "cluster_key": f"pick-change:{pick}:{team_id}",
                "board_role": "star_gain",
                "primary_star_significance": sig,
            }
            out.append(cand)
            star_gains.append(cand)

    # Two-sided synthesis: one candidate per unordered team-pair, framed by the
    # higher-significance moving star (avoids inverse duplicate headlines).
    swap_by_pair: Dict[Tuple[str, str], Dict[str, Any]] = {}
    for gain in star_gains:
        gained_id = (gain.get("players") or [None])[0]
        gain_team = gain.get("drafting_team_id")
        if not gained_id or not gain_team:
            continue
        loss = next(
            (
                c
                for c in star_losses
                if gained_id in (c.get("players") or [])
                and c.get("drafting_team_id") != gain_team
            ),
            None,
        )
        if not loss:
            origin_pick = _original_pick(pack, gained_id)
            origin_row = next(
                (
                    r
                    for r in changes
                    if r.get("pick_number") == origin_pick
                    and r.get("real_player_id") == gained_id
                ),
                None,
            )
            if origin_row:
                loss = next(
                    (
                        c
                        for c in star_losses
                        if c.get("drafting_team_id") == origin_row.get("team_id")
                    ),
                    None,
                )
        if not loss:
            continue

        gain_team_name = pack.team_name_for(gain_team)
        loss_team = loss.get("drafting_team_id")
        loss_team_name = pack.team_name_for(loss_team or "")
        gained_name = pack.player_name(gained_id)
        loss_row = next((r for r in changes if r.get("team_id") == loss_team), None)
        replacement_id = (loss_row or {}).get("alt_player_id")
        replacement_name = (
            pack.player_name(replacement_id) if replacement_id else "a different pick"
        )
        pair_key = tuple(sorted([str(gain_team), str(loss_team)]))
        primary_sig = _star_significance(pack, gained_id)
        headline = (
            f"{gained_name} lands with {_lead_team_label(gain_team_name)}; "
            f"{_lead_team_label(loss_team_name)} builds around {replacement_name}"
        )
        sig = min(
            10,
            max(
                int(gain.get("significance") or 0),
                int(loss.get("significance") or 0),
            )
            + 1,
        )
        fan = min(
            10,
            max(
                int(gain.get("fan_relevance_rating") or 0),
                int(loss.get("fan_relevance_rating") or 0),
            )
            + 1,
        )
        # Slight fan bump for higher-identity movers so Edwards-framed swaps
        # outrank inverse LaMelo-framed duplicates of the same board.
        fan = min(10, fan + (1 if primary_sig >= 10 else 0))
        candidate = {
            "candidate_id": f"board-swap:{pair_key[0]}:{pair_key[1]}:{gained_id}",
            "source": "board_assignment",
            "event_id": None,
            "category": "multi_team_ripple",
            "candidate_class": "explicit_top3_reassignment",
            "scope": "league",
            "headline": headline,
            "summary": (
                f"The alternate Top 3 explicitly reassigns {gained_name} to "
                f"{gain_team_name} while {loss_team_name} takes {replacement_name}."
            ),
            "causal_path": (
                f"{gain_team_name} drafts {gained_name} at pick "
                f"{(alt_dest.get(gained_id) or {}).get('pick_number')}. "
                f"{loss_team_name} simultaneously selects {replacement_name} "
                f"instead of {gained_name}. Both destinations are inside the "
                f"user-specified Top 3."
            ),
            "certainty": "certain",
            "confidence": "Medium",
            "significance": sig,
            "fan_relevance_rating": fan,
            "teams": [t for t in (gain_team, loss_team) if t],
            "players": [
                p
                for p in (gained_id, replacement_id, (loss_row or {}).get("real_player_id"))
                if p
            ],
            "multi_team": True,
            "franchise_defining": True,
            "named_event": False,
            "named_entities": _named_entities(
                players=[gained_id, replacement_id],
                teams=[gain_team, loss_team],
                pack=pack,
                extra=[headline],
            ),
            "drafting_team_id": gain_team,
            "trigger_player_id": gained_id,
            "lead_eligible": True,
            "cluster_key": f"board-swap:{pair_key[0]}:{pair_key[1]}",
            "board_role": "swap_synthesis",
            "primary_star_significance": primary_sig,
        }
        prior = swap_by_pair.get(pair_key)
        if prior is None or primary_sig > int(prior.get("primary_star_significance") or 0):
            swap_by_pair[pair_key] = candidate
    out.extend(swap_by_pair.values())

    # Board-level consequence when two or more franchise-star paths disappear.
    lost_stars = []
    seen_lost = set()
    for cand in star_losses:
        real_id = (cand.get("players") or [None])[0]
        if not real_id or real_id in seen_lost:
            continue
        if not _is_franchise_star(pack, real_id):
            continue
        # Only count if that star is no longer on their original franchise.
        origin_team = None
        origin_pick = _original_pick(pack, real_id)
        for row in (diff.get("what_changed") or {}).get("changes") or []:
            if row.get("pick_number") == origin_pick:
                origin_team = row.get("team_id")
                break
        still_there = any(
            r.get("team_id") == origin_team and r.get("alt_player_id") == real_id
            for r in (diff.get("what_changed") or {}).get("changes") or []
        )
        if still_there:
            continue
        seen_lost.add(real_id)
        lost_stars.append(real_id)

    if len(lost_stars) >= 2:
        names = [pack.player_name(pid) for pid in lost_stars[:3]]
        if len(names) == 2:
            era_phrase = f"both the {names[0]} and {names[1]} eras"
        else:
            era_phrase = ", ".join(names[:-1]) + f", and {names[-1]} eras"
        teams = []
        for pid in lost_stars:
            for cand in star_losses:
                if pid in (cand.get("players") or []):
                    tid = cand.get("drafting_team_id")
                    if tid and tid not in teams:
                        teams.append(tid)
        sig = min(10, max(_star_significance(pack, pid) for pid in lost_stars) + 1)
        fan = min(10, max(_star_fan_relevance(pack, pid) for pid in lost_stars) + 1)
        headline = f"The new Top 3 erases {era_phrase}"
        out.append(
            {
                "candidate_id": f"board-multi-era:{'-'.join(sorted(lost_stars))}",
                "source": "board_assignment",
                "event_id": None,
                "category": "franchise_turning_point",
                "candidate_class": "franchise_era_or_identity_disappears",
                "scope": "league",
                "headline": headline,
                "summary": (
                    "Multiple real Top 3 franchise-star paths are displaced by the "
                    "explicit alternate board."
                ),
                "causal_path": (
                    "The alternate Top 3 removes "
                    + " and ".join(names)
                    + " from the franchises that actually drafted them, replacing "
                    "those centerpiece paths in one board."
                ),
                "certainty": "certain",
                "confidence": "Medium",
                "significance": sig,
                "fan_relevance_rating": fan,
                "teams": teams,
                "players": list(lost_stars),
                "multi_team": len(teams) > 1,
                "franchise_defining": True,
                "named_event": False,
                "named_entities": _named_entities(
                    players=lost_stars, teams=teams, pack=pack, extra=[headline]
                ),
                "drafting_team_id": teams[0] if teams else None,
                "trigger_player_id": lost_stars[0],
                "lead_eligible": True,
                "cluster_key": f"board-multi-era:{'-'.join(sorted(lost_stars))}",
                "board_role": "multi_era",
            }
        )

    return out


def _candidates_localized_roster_framing(
    diff: Dict[str, Any],
    pack: DataPack,
    cards: Sequence[Dict[str, Any]],
    disp_entries: Sequence[Dict[str, Any]],
    existing: Sequence[Dict[str, Any]],
) -> List[Dict[str, Any]]:
    """Localized roster / continued team-building candidates when no star hinge dominates."""
    changes = _changed_picks(diff)
    if not changes:
        return []

    major_existing = [
        c
        for c in existing
        if int(c.get("significance") or 0) >= 7
        and c.get("candidate_class")
        in {
            "franchise_loses_drafted_star",
            "franchise_gains_different_star",
            "explicit_top3_reassignment",
            "franchise_era_or_identity_disappears",
            "downstream_trade_erased",
            "draft_night_routing_changes",
        }
    ]
    if major_existing:
        return []

    # Equivalent C/D-tier swap on a drafting team (e.g. Wiseman ↔ Hayes).
    out: List[Dict[str, Any]] = []
    for row in changes:
        alt_id = row["alt_player_id"]
        real_id = row["real_player_id"]
        alt_model = knowledge.player_model(pack, alt_id)
        real_model = knowledge.player_model(pack, real_id)
        alt_tier = alt_model.get("impact_tier") or "C"
        real_tier = real_model.get("impact_tier") or "C"
        alt_peak = int(alt_model.get("peak_win_impact") or 0)
        real_peak = int(real_model.get("peak_win_impact") or 0)
        if alt_tier in {"C", "D"} and real_tier in {"C", "D"} and max(alt_peak, real_peak) <= 2:
            label = _lead_team_label(
                row.get("team_name") or pack.team_name_for(row.get("team_id") or "")
            )
            alt_name = row.get("alt_player_name") or pack.player_name(alt_id)
            real_name = row.get("real_player_name") or pack.player_name(real_id)
            headline = (
                f"{label} trades one low-upside path for another — and keeps hunting "
                f"a higher-ceiling identity"
            )
            out.append(
                {
                    "candidate_id": f"localized-roster-swap:{row.get('team_id')}:{alt_id}",
                    "source": "board_assignment",
                    "category": "roster_construction",
                    "candidate_class": "localized_roster_consequence",
                    "scope": "drafting_team",
                    "headline": headline,
                    "summary": (
                        f"{label} replaces {real_name} with {alt_name} and still lacks "
                        f"a transformative creation engine, so the meaningful consequence "
                        f"is continued team-building pressure rather than a finished "
                        f"contention turn."
                    ),
                    "causal_path": (
                        f"Pick {row.get('pick_number')}: {alt_name} instead of "
                        f"{real_name} on {label}. Impact tiers {real_tier}→{alt_tier} "
                        f"with modest peak-win values — localized roster and succession "
                        f"pressure shift inside the franchise."
                    ),
                    "certainty": "strong_inference",
                    "confidence": "Low",
                    "significance": 5,
                    "fan_relevance_rating": 4,
                    "localized_roster_framing": True,
                    "teams": [row.get("team_id")],
                    "players": [alt_id, real_id],
                    "multi_team": False,
                    "franchise_defining": False,
                    "named_event": False,
                    "named_entities": _named_entities(
                        players=[alt_id, real_id],
                        teams=[row.get("team_id")],
                        pack=pack,
                        extra=[headline],
                    ),
                    "drafting_team_id": row.get("team_id"),
                    "trigger_player_id": alt_id,
                    "lead_eligible": True,
                    "cluster_key": f"pick-change:{row.get('pick_number')}:{row.get('team_id')}",
                    "board_role": "localized_roster",
                }
            )

    if out:
        return out

    # Generic structural framing when only weak displacement/ripples exist.
    max_sig = 0
    for c in existing:
        max_sig = max(max_sig, int(c.get("significance") or 0))
    if max_sig <= 5:
        out.append(
            {
                "candidate_id": "localized-roster:structural-pressure",
                "source": "board_assignment",
                "category": "roster_construction",
                "candidate_class": "localized_roster_consequence",
                "scope": "league",
                "headline": (
                    "The rewrite reshapes roster incentives more than the title board"
                ),
                "summary": (
                    "No major franchise-star displacement or famous historical hinge "
                    "dominates this board, so the lead stays on structural roles and "
                    "draft-value incentives."
                ),
                "causal_path": (
                    "Changed Top 3 picks alter roster roles and minor paths; the "
                    "available historical dependencies support a structural incentive "
                    "claim rather than a louder franchise-star hinge."
                ),
                "certainty": "strong_inference",
                "confidence": "Low",
                "significance": 4,
                "fan_relevance_rating": 3,
                "localized_roster_framing": True,
                "teams": [r.get("team_id") for r in changes if r.get("team_id")],
                "players": [],
                "multi_team": len(changes) > 1,
                "franchise_defining": False,
                "named_event": False,
                "named_entities": ["Top 3 rewrite"],
                "drafting_team_id": (changes[0].get("team_id") if changes else None),
                "trigger_player_id": None,
                "lead_eligible": True,
                "cluster_key": "localized-roster:board",
                "board_role": "localized_roster",
            }
        )
    return out


def _candidates_cross_franchise_synthesis(
    diff: Dict[str, Any],
    pack: DataPack,
    existing: Sequence[Dict[str, Any]],
) -> List[Dict[str, Any]]:
    """Join drafting-team star loss with a strong erased path for the replacement."""
    losses = [
        c
        for c in existing
        if c.get("candidate_class") == "franchise_loses_drafted_star"
        and c.get("source") == "board_assignment"
        and int(c.get("significance") or 0) >= 7
    ]
    ripples = [
        c
        for c in existing
        if c.get("source") == "historical_ripple"
        and c.get("certainty") == "certain"
        and int(c.get("significance") or 0) >= 7
    ]
    out: List[Dict[str, Any]] = []
    for loss in losses:
        replacement_id = None
        players = list(loss.get("players") or [])
        if len(players) >= 2:
            replacement_id = players[1]
        if not replacement_id:
            continue
        matched = [
            r
            for r in ripples
            if replacement_id == r.get("trigger_player_id")
            or replacement_id in (r.get("players") or [])
        ]
        if not matched:
            continue
        ripple = max(matched, key=lambda r: int(r.get("significance") or 0))
        lost_id = players[0]
        lost_name = pack.player_name(lost_id)
        rep_name = pack.player_name(replacement_id)
        team_id = loss.get("drafting_team_id")
        team_label = _lead_team_label(pack.team_name_for(team_id or ""))
        ripple_headline = (ripple.get("headline") or "").strip().rstrip(".")
        ripple_clause = _clause_from_headline(
            ripple_headline, fallback="a historical path"
        )
        # Lead with whichever half is more fan-relevant; keep both stakes explicit.
        if int(ripple.get("fan_relevance_rating") or 0) >= int(
            loss.get("fan_relevance_rating") or 0
        ):
            headline = (
                f"{ripple_headline} — and {team_label} chooses {rep_name} over {lost_name}"
            )
        else:
            # Mid-sentence after an em dash: demote leading "The", keep proper nouns.
            headline = (
                f"{team_label} replaces {lost_name} with {rep_name} — {ripple_clause}"
            )
        loss_sig = int(loss.get("significance") or 0)
        ripple_sig = int(ripple.get("significance") or 0)
        sig = min(10, max(loss_sig, ripple_sig) + 1)
        fan = min(
            10,
            max(
                int(loss.get("fan_relevance_rating") or 0),
                int(ripple.get("fan_relevance_rating") or 0),
            )
            + 1,
        )
        # Two strong halves together are more than either alone.
        if loss_sig >= 8 and ripple_sig >= 7:
            fan = min(10, fan + 1)
        out.append(
            {
                "candidate_id": f"board-ripple:{team_id}:{replacement_id}",
                "source": "board_assignment",
                "category": "multi_team_ripple",
                "candidate_class": "explicit_top3_reassignment",
                "scope": "league",
                "headline": headline,
                "summary": (
                    f"{team_label} loses {lost_name} while pulling {rep_name} into the "
                    f"Top 3, which also means {ripple_clause}."
                ),
                "causal_path": (
                    f"{loss.get('causal_path') or ''} Simultaneously: "
                    f"{ripple.get('causal_path') or ''}"
                ).strip(),
                "certainty": "certain",
                "confidence": "Medium",
                "significance": sig,
                "fan_relevance_rating": fan,
                "teams": list(
                    dict.fromkeys(
                        [t for t in ([team_id] + list(ripple.get("teams") or [])) if t]
                    )
                ),
                "players": [lost_id, replacement_id],
                "multi_team": True,
                "franchise_defining": True,
                "named_event": bool(ripple.get("named_event")),
                "named_entities": _named_entities(
                    players=[lost_id, replacement_id],
                    teams=[team_id] + list(ripple.get("teams") or []),
                    pack=pack,
                    extra=[headline],
                ),
                "drafting_team_id": team_id,
                "trigger_player_id": replacement_id,
                "lead_eligible": True,
                "cluster_key": f"board-ripple:{replacement_id}",
                "board_role": "loss_plus_ripple",
                "primary_star_significance": max(
                    int(loss.get("primary_star_significance") or 0),
                    int(ripple.get("significance") or 0),
                ),
            }
        )
    return out


def _candidates_gain_plus_ripple_synthesis(
    diff: Dict[str, Any],
    pack: DataPack,
    existing: Sequence[Dict[str, Any]],
) -> List[Dict[str, Any]]:
    """Join an explicit Top 3 acquisition with the erased historical path left behind."""
    changes = _changed_picks(diff)
    ripples = [
        c
        for c in existing
        if c.get("source") == "historical_ripple"
        and c.get("certainty") == "certain"
        and int(c.get("significance") or 0) >= 6
    ]
    out: List[Dict[str, Any]] = []
    for row in changes:
        alt_id = row.get("alt_player_id")
        real_id = row.get("real_player_id")
        if not alt_id:
            continue
        matched = [
            r
            for r in ripples
            if alt_id == r.get("trigger_player_id") or alt_id in (r.get("players") or [])
        ]
        if not matched:
            continue
        ripple = max(matched, key=lambda r: int(r.get("significance") or 0))
        # Do not wrap weak acquisitions around contract/dead-end ripples — those
        # should compete on their own. Require a franchise-star acquisition or a
        # major hinge (sig >= 8) replacing a non-star.
        ripple_sig = int(ripple.get("significance") or 0)
        alt_star = _is_franchise_star(pack, alt_id)
        if ripple.get("category") in {
            "avoided_contract",
            "cap_flexibility",
            "negative_outcome_avoided",
        } and not alt_star:
            continue
        if not alt_star and ripple_sig < 8:
            continue
        team_id = row.get("team_id")
        team_label = _lead_team_label(row.get("team_name") or pack.team_name_for(team_id or ""))
        alt_name = row.get("alt_player_name") or pack.player_name(alt_id)
        real_name = row.get("real_player_name") or pack.player_name(real_id or "")
        ripple_headline = (ripple.get("headline") or "").strip().rstrip(".")
        ripple_clause = _clause_from_headline(ripple_headline)
        headline = f"{team_label} drafts {alt_name}; {ripple_clause}"
        # Avoid awkward duplication when the ripple already names the drafting team.
        if team_label.lower() in ripple_headline.lower():
            headline = ripple_headline
        # Replacing a franchise star elsewhere is handled by loss_plus_ripple;
        # a gain over a non-star should not outrank that class of story.
        replaced_star = _is_franchise_star(pack, real_id)
        sig = min(10, ripple_sig + (1 if alt_star else 0))
        fan = min(10, int(ripple.get("fan_relevance_rating") or 0) + (1 if alt_star else 0))
        if replaced_star:
            # Keep available as supporting synthesis, but do not inflate over
            # the displaced franchise-star loss on another card.
            fan = max(1, fan - 1)
        out.append(
            {
                "candidate_id": f"board-gain-ripple:{team_id}:{alt_id}",
                "source": "board_assignment",
                "category": ripple.get("category") or "multi_team_ripple",
                "candidate_class": "explicit_top3_reassignment",
                "scope": "league",
                "headline": headline,
                "summary": (
                    f"{team_label} explicitly drafts {alt_name} instead of {real_name}, "
                    f"which also means {ripple_clause}."
                ),
                "causal_path": (
                    f"Pick {row.get('pick_number')}: {team_label} takes {alt_name}. "
                    f"{ripple.get('causal_path') or ''}"
                ).strip(),
                "certainty": "certain",
                "confidence": "Medium",
                "significance": sig,
                "fan_relevance_rating": fan,
                "teams": list(
                    dict.fromkeys(
                        [t for t in ([team_id] + list(ripple.get("teams") or [])) if t]
                    )
                ),
                "players": [alt_id, row.get("real_player_id")],
                "multi_team": True,
                "franchise_defining": bool(ripple.get("franchise_defining"))
                or _is_franchise_star(pack, alt_id),
                "named_event": bool(ripple.get("named_event")),
                "named_entities": _named_entities(
                    players=[alt_id, row.get("real_player_id")],
                    teams=[team_id] + list(ripple.get("teams") or []),
                    pack=pack,
                    extra=[headline],
                ),
                "drafting_team_id": team_id,
                "trigger_player_id": alt_id,
                "lead_eligible": True,
                "cluster_key": f"board-gain-ripple:{alt_id}",
                "board_role": "gain_plus_ripple",
                "primary_star_significance": max(
                    _star_significance(pack, alt_id) if _is_franchise_star(pack, alt_id) else 0,
                    int(ripple.get("significance") or 0),
                ),
            }
        )
    return out


def _event_id_by_player(pack: DataPack) -> Dict[str, str]:
    """Map trigger player → primary historical-ripple event_id for cluster joining."""
    out: Dict[str, str] = {}
    for event in pack.historical_ripples or []:
        pid = event.get("player_id")
        eid = event.get("event_id")
        if pid and eid and pid not in out:
            out[str(pid)] = str(eid)
    return out


def _causal_cluster_root(
    candidate: Dict[str, Any], event_by_player: Dict[str, str]
) -> Optional[str]:
    """
    Collapse duplicate phrasings of the same underlying consequence.

    board-ripple / gain-ripple / displacement / historical ripple for the same
    trigger player share one root. Distinct Top 3 star losses stay distinct.
    """
    ck = str(candidate.get("cluster_key") or "")
    source = str(candidate.get("source") or "")
    role = str(candidate.get("board_role") or "")
    cls = str(candidate.get("candidate_class") or "")

    if ck.startswith("event:"):
        return ck

    trigger = candidate.get("trigger_player_id")
    players = list(candidate.get("players") or [])

    if source == "displacement" or ck.startswith("player-path:"):
        pid = str(trigger or (players[0] if players else ck.split(":")[-1] or ""))
        if not pid:
            return None
        if pid in event_by_player:
            return f"event:{event_by_player[pid]}"
        return f"path:{pid}"

    if ck.startswith("board-ripple:") or ck.startswith("board-gain-ripple:"):
        pid = str(trigger or ck.split(":")[-1] or "")
        if not pid:
            return None
        if pid in event_by_player:
            return f"event:{event_by_player[pid]}"
        return f"path:{pid}"

    if role == "star_loss" and cls == "franchise_loses_drafted_star":
        lost = str(players[0]) if players else ""
        if lost:
            return f"star-loss:{lost}"
        return None

    # Composites / gains / locals / contracts are not independent cascade atoms.
    return None


def _is_cascade_path_atom(candidate: Dict[str, Any], root: str) -> bool:
    """Erased real-world destination / named hinge — the expanding rings."""
    if root.startswith("event:") or root.startswith("path:"):
        return True
    role = candidate.get("board_role")
    return role in {"loss_plus_ripple", "gain_plus_ripple"}


def _team_labels_named_in_text(
    team_ids: Sequence[str], pack: DataPack, text: str
) -> List[Tuple[str, str]]:
    """Return (team_id, short_label) for teams whose label appears in text."""
    blob = (text or "").lower()
    out: List[Tuple[str, str]] = []
    for tid in team_ids:
        if not tid:
            continue
        label = _lead_team_label(pack.team_name_for(str(tid)))
        if label and label.lower() in blob:
            out.append((str(tid), label))
    return out


def _cascade_path_team_ids(atom: Dict[str, Any], pack: DataPack) -> List[str]:
    """
    Historical franchises tied to an erased path — not the counterfactual drafter.

    Prefer teams named in the headline so secondary trade-chip asides in the
    summary (e.g. Boston on the Bane routing event) do not become anchors.
    """
    drafting = atom.get("drafting_team_id")
    teams = [str(t) for t in (atom.get("teams") or []) if t]
    headline = atom.get("headline") or ""
    named_headline = [
        tid for tid, _ in _team_labels_named_in_text(teams, pack, headline)
    ]
    if named_headline:
        return named_headline
    # Multi-team hinges (e.g. Haliburton–Sabonis) often name partners in summary.
    named_summary = [
        tid
        for tid, _ in _team_labels_named_in_text(
            teams, pack, atom.get("summary") or ""
        )
    ]
    if named_summary:
        return named_summary
    return [t for t in teams if t != drafting] or teams


def _cascade_anchor_phrase(atom: Dict[str, Any], pack: DataPack) -> str:
    """Compact, recognizable headline fragment for one causal cluster."""
    root = str(atom.get("_cluster_root") or "")
    headline = (atom.get("headline") or "").strip().rstrip(".")

    if root.startswith("star-loss:"):
        pid = root.split(":", 1)[1]
        name = pack.player_name(pid)
        short = name.split()[-1] if name else pid
        team_id = atom.get("drafting_team_id")
        team = _lead_team_label(pack.team_name_for(team_id or ""))
        if team:
            return f"{short} in {team}"
        return short

    if root.startswith("event:") or root.startswith("path:"):
        compact = headline
        for suffix in (
            " disappears",
            " cannot occur",
            " never occur",
        ):
            if compact.endswith(suffix):
                compact = compact[: -len(suffix)]
        # Named trade / event titles stay as the recognizable hinge.
        if "trade" in compact.lower() or "for-" in compact.lower() or "for " in compact.lower():
            clause = _clause_from_headline(compact)
            if clause:
                return clause
        # Synthesis wrappers and "never …" path copy → player + historical home.
        if (
            "—" in compact
            or "which also" in compact.lower()
            or "replaces" in compact.lower()
            or "never" in compact.lower()
        ):
            trigger = atom.get("trigger_player_id") or (
                (atom.get("players") or [None])[0]
            )
            path_teams = _cascade_path_team_ids(atom, pack)
            if trigger and path_teams:
                pname = pack.player_name(trigger)
                short = pname.split()[-1] if pname else str(trigger)
                tlabel = _lead_team_label(pack.team_name_for(path_teams[0]))
                if tlabel:
                    return f"{short} in {tlabel}"
        return _clause_from_headline(compact)

    return _clause_from_headline(headline)


def _join_phrases(phrases: Sequence[str], *, max_items: Optional[int] = None) -> str:
    items = [p for p in phrases if p]
    if max_items is not None:
        items = items[:max_items]
    if not items:
        return "multiple franchise paths"
    if len(items) == 1:
        return items[0]
    if len(items) == 2:
        return f"{items[0]} and {items[1]}"
    return f"{', '.join(items[:-1])}, and {items[-1]}"


def _pick_ordinal(pick_number: int) -> str:
    return {1: "No. 1", 2: "No. 2", 3: "No. 3"}.get(
        int(pick_number), f"pick {pick_number}"
    )


def _cascade_order_bit(diff: Dict[str, Any], pack: DataPack) -> str:
    """
    Concise opener naming who moved, from structured draft-diff rows only.

    Full three-pick rewrites keep the existing first/second/third cadence.
    Partial boards name each changed player and their new pick slot.
    """
    changes = sorted(
        _changed_picks(diff),
        key=lambda row: (
            int(row.get("pick_number") or 0),
            str(row.get("alt_player_id") or ""),
        ),
    )
    if len(changes) >= 3:
        pick_bits = []
        for row in changes[:3]:
            alt = row.get("alt_player_name") or pack.player_name(
                row.get("alt_player_id") or ""
            )
            pick_bits.append(alt.split()[-1] if alt else "a new pick")
        return (
            f"{pick_bits[0]} goes first, {pick_bits[1]} second, and {pick_bits[2]} third"
        )

    named: List[str] = []
    for row in changes:
        alt = row.get("alt_player_name") or pack.player_name(
            row.get("alt_player_id") or ""
        )
        short = alt.split()[-1] if alt else "a new pick"
        named.append(f"{short} at {_pick_ordinal(int(row.get('pick_number') or 0))}")
    if len(named) == 1:
        return f"{named[0]} lands in the Top 3"
    if len(named) == 2:
        return f"{named[0]} and {named[1]} land in the Top 3"
    if named:
        return f"{_join_phrases(named)} land in the Top 3"
    return "The rewritten Top 3 lands together"


def _candidates_whole_board_cascade(
    diff: Dict[str, Any],
    pack: DataPack,
    existing: Sequence[Dict[str, Any]],
) -> List[Dict[str, Any]]:
    """
    Synthesize a whole-board cascade when one rewrite erases multiple distinct
    franchise-path consequences — the rock and its expanding rings.

    Guardrails (all required):
    - ≥3 distinct causal clusters after dedupe
    - ≥2 distinct consequence types
    - ≥2 erased real-world path clusters (historical ripple / displacement)
    - Headline anchors are certain and ≤3
    - No invented destinations; stay-with-drafter unchanged
    """
    event_by_player = _event_id_by_player(pack)
    atoms: List[Dict[str, Any]] = []
    for raw in existing:
        if not raw.get("lead_eligible", True):
            continue
        if raw.get("localized_roster_framing") or raw.get("board_role") == "localized_roster":
            continue
        if raw.get("certainty") != "certain":
            # Strong inferences may inform explanation later; they cannot anchor.
            continue
        if int(raw.get("significance") or 0) < 7:
            continue
        cls = str(raw.get("candidate_class") or "")
        if cls not in _CASCADE_ATOM_CLASSES:
            continue
        # Board reassignment atoms must wrap an erased path, not mere splash.
        role = str(raw.get("board_role") or "")
        if cls == "explicit_top3_reassignment" and role not in {
            "loss_plus_ripple",
            "gain_plus_ripple",
        }:
            continue
        if cls == "franchise_era_or_identity_disappears" and raw.get("source") not in {
            "historical_ripple",
            "displacement",
        }:
            continue
        root = _causal_cluster_root(raw, event_by_player)
        if not root:
            continue
        atom = dict(raw)
        atom["_cluster_root"] = root
        atoms.append(atom)

    def _atom_rank(atom: Dict[str, Any]) -> tuple:
        source = str(atom.get("source") or "")
        source_rank = {
            "historical_ripple": 3,
            "displacement": 2,
            "board_assignment": 1,
        }.get(source, 0)
        return (
            source_rank,
            int(atom.get("significance") or 0),
            int(atom.get("fan_relevance_rating") or 0),
            1 if atom.get("named_event") else 0,
            atom.get("candidate_id") or "",
        )

    # Dedupe by causal cluster — prefer authored ripple copy over synthesis wraps.
    best_by_root: Dict[str, Dict[str, Any]] = {}
    for atom in atoms:
        root = atom["_cluster_root"]
        prev = best_by_root.get(root)
        if prev is None or _atom_rank(atom) > _atom_rank(prev):
            best_by_root[root] = atom

    clusters = list(best_by_root.values())
    if len(clusters) < 3:
        return []

    types = {str(c.get("candidate_class") or "") for c in clusters}
    if len(types) < 2:
        return []

    path_clusters = [c for c in clusters if _is_cascade_path_atom(c, c["_cluster_root"])]
    if len(path_clusters) < 2:
        return []

    # Rank clusters for headline anchors (≤3) and explanation coverage.
    ranked = sorted(
        clusters,
        key=lambda c: (
            1 if _is_cascade_path_atom(c, c["_cluster_root"]) else 0,
            int(c.get("fan_relevance_rating") or 0),
            int(c.get("significance") or 0),
            1 if c.get("named_event") else 0,
            c.get("candidate_id") or "",
        ),
        reverse=True,
    )
    # Prefer a mix: at least one star-loss splash and the strongest path rings.
    anchors: List[Dict[str, Any]] = []
    star_losses = [c for c in ranked if str(c.get("_cluster_root")).startswith("star-loss:")]
    paths = [c for c in ranked if _is_cascade_path_atom(c, c["_cluster_root"])]
    if star_losses:
        anchors.append(star_losses[0])
    for c in paths:
        if c in anchors:
            continue
        anchors.append(c)
        if len(anchors) >= 3:
            break
    if len(anchors) < 2:
        anchors = ranked[:3]
    anchors = anchors[:3]

    anchor_phrases = [_cascade_anchor_phrase(a, pack) for a in anchors]
    # Normalize first phrase capitalization after the opener ("… erase …").
    if anchor_phrases:
        first = anchor_phrases[0]
        if first.startswith("the "):
            anchor_phrases[0] = first  # keep mid-sentence style after "erase"
        elif first and first[0].islower():
            anchor_phrases[0] = first[0].upper() + first[1:]

    changed_pick_count = len(_changed_picks(diff))
    opener = (
        "Three picks erase"
        if changed_pick_count >= 3
        else "This Top 3 erases"
    )
    headline = f"{opener} {_join_phrases(anchor_phrases, max_items=3)}"

    # Broader surface: historical franchises whose paths were erased — not the
    # counterfactual Top 3 splash homes and not unnamed secondary trade chips.
    team_ids: List[str] = []
    player_ids: List[str] = []
    for c in clusters:
        root = str(c.get("_cluster_root") or "")
        if root.startswith("star-loss:"):
            drafting = c.get("drafting_team_id")
            if drafting and drafting not in team_ids:
                team_ids.append(str(drafting))
        else:
            for tid in _cascade_path_team_ids(c, pack):
                if tid not in team_ids:
                    team_ids.append(tid)
        for pid in c.get("players") or []:
            if pid and pid not in player_ids:
                player_ids.append(str(pid))
        trigger = c.get("trigger_player_id")
        if trigger and trigger not in player_ids:
            player_ids.append(str(trigger))

    franchise_labels = []
    for tid in team_ids:
        label = _lead_team_label(pack.team_name_for(tid))
        if label and label not in franchise_labels:
            franchise_labels.append(label)

    order_bit = _cascade_order_bit(diff, pack)

    if len(franchise_labels) >= 2:
        franchise_bit = (
            "removing franchise paths "
            + _join_phrases(franchise_labels, max_items=8)
            + " actually built"
        )
    else:
        franchise_bit = "removing multiple franchise paths those teams actually built"

    summary = f"{order_bit}—{franchise_bit}."

    causal_parts = []
    for c in ranked:
        path = (c.get("causal_path") or "").strip()
        if path and path not in causal_parts:
            causal_parts.append(path)
        if len(causal_parts) >= 6:
            break
    causal_path = " ".join(causal_parts)

    sig = min(10, max(int(c.get("significance") or 0) for c in clusters) + 1)
    fan = min(10, max(int(c.get("fan_relevance_rating") or 0) for c in clusters) + 1)
    primary_star = max(
        int(c.get("primary_star_significance") or c.get("significance") or 0)
        for c in clusters
    )

    trigger_ids = sorted(
        {
            str(c.get("trigger_player_id") or "")
            for c in path_clusters
            if c.get("trigger_player_id")
        }
        | {
            str((c.get("players") or [None])[0] or "")
            for c in clusters
            if str(c.get("_cluster_root", "")).startswith("star-loss:")
        }
    )
    trigger_ids = [t for t in trigger_ids if t]
    candidate_id = "board-cascade:" + "-".join(trigger_ids[:6] or ["board"])

    return [
        {
            "candidate_id": candidate_id,
            "source": "board_assignment",
            "category": "multi_team_ripple",
            "candidate_class": "whole_board_cascade",
            "scope": "league",
            "headline": headline,
            "summary": summary,
            "causal_path": causal_path,
            "certainty": "certain",
            "confidence": "Medium",
            "significance": sig,
            "fan_relevance_rating": fan,
            "teams": team_ids,
            "players": player_ids,
            "multi_team": True,
            "franchise_defining": True,
            "named_event": any(bool(c.get("named_event")) for c in path_clusters),
            "named_entities": _named_entities(
                players=player_ids,
                teams=team_ids,
                pack=pack,
                extra=[headline, summary],
            ),
            "drafting_team_id": None,
            "trigger_player_id": trigger_ids[0] if trigger_ids else None,
            "lead_eligible": True,
            "cluster_key": "whole-board-cascade",
            "board_role": "whole_board_cascade",
            "primary_star_significance": primary_star,
            "cascade_cluster_count": len(clusters),
            "cascade_type_count": len(types),
            "cascade_path_count": len(path_clusters),
            "cascade_anchor_count": len(anchors),
        }
    ]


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
    headline = _render_ripple_headline(event, pack)
    return {
        "candidate_id": f"ripple:{event.get('event_id')}",
        "source": "historical_ripple",
        "event_id": event.get("event_id"),
        "category": category,
        "candidate_class": candidate_class,
        "scope": "league",
        "headline": headline,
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
        "claim_tier": event.get("claim_tier")
        or (
            "fact"
            if (event.get("erasure_certainty") or "") == "certain"
            else "strong_inference"
        ),
        "source_ids": list(event.get("source_ids") or []),
        "verified_path_fact": bool(event.get("verified_path_fact")),
        "research_gated": bool(event.get("research_gated")),
        "public_eligible": event.get("public_eligible"),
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
        "claim_tier": inference.get("claim_tier")
        or (
            "strong_inference"
            if certainty == "strong_inference"
            else "editorial_projection"
            if certainty == "speculative"
            else "sourced_characterization"
        ),
        "source_ids": list(
            inference.get("source_ids") or event.get("source_ids") or []
        ),
        "research_gated": bool(
            inference.get("research_gated") or event.get("research_gated")
        ),
        "public_eligible": inference.get("public_eligible", event.get("public_eligible")),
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
    avoided_contract_language = (
        "extension" in value_summary
        or "contract it later regretted" in value_summary
        or "bad contract" in value_summary
        or "unfavorable contract" in value_summary
    )
    if "helps" in why and tier == "low":
        category = "negative_outcome_avoided"
    elif avoided_contract_language:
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
            "roster_construction": "localized_roster_consequence"
            if tier == "low"
            else "franchise_era_or_identity_disappears",
        }.get(category, "localized_roster_consequence"),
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


def _render_ripple_headline(event: Dict[str, Any], pack: DataPack) -> str:
    """Prefer direct player/team stakes over procedural path language."""
    raw = event.get("headline") or event.get("title") or "A historical hinge disappears"
    player_id = event.get("player_id")
    player_name = pack.player_name(player_id) if player_id else ""
    text = str(raw)
    lower = text.lower()
    if "draft-night path" in lower and player_name:
        teams = list(event.get("teams") or [])
        # Prefer the franchise named in the authored headline (e.g. Memphis), not
        # a secondary trade-chip team mentioned later in the summary.
        focus = None
        for tid in teams:
            city = _lead_team_label(pack.team_name_for(tid))
            if city.lower() in lower:
                focus = city
                break
        if not focus and teams:
            focus = _lead_team_label(pack.team_name_for(teams[-1]))
        if focus:
            # Name the era anchor when the franchise is unambiguous.
            anchor = {
                "memphis": "Ja Morant",
            }.get(str(focus).lower())
            if anchor:
                return f"{focus} never gets {player_name} beside {anchor}"
            return f"{focus} never gets {player_name} beside its young core"
    if "extension" in lower and player_name:
        # Keep concrete avoided-contract wording without stock "identity" templates.
        teams = list(event.get("teams") or [])
        city = _lead_team_label(pack.team_name_for(teams[0])) if teams else "The team"
        return f"{city} escapes the {player_name} extension"
    if "homegrown star path" in lower and player_name:
        teams = list(event.get("teams") or [])
        city = _lead_team_label(pack.team_name_for(teams[0])) if teams else "The team"
        return f"{city} never develops {player_name}"
    return text


def _render_impact_headline(card: Dict[str, Any], pack: DataPack) -> str:
    """Direct pick language for lead-story presentation (fact selection unchanged)."""
    team_name = card.get("team_name") or pack.team_name_for(card.get("team_id") or "")
    label = _lead_team_label(team_name)
    alt_name = card.get("alt_player_name") or pack.player_name(card.get("alt_player_id") or "")
    real_name = card.get("real_player_name") or pack.player_name(card.get("real_player_id") or "")
    alt_id = card.get("alt_player_id")
    real_id = card.get("real_player_id")
    peak = int(card.get("peak_win_delta") or 0)

    if _is_franchise_star(pack, real_id) and peak < 0:
        return f"{label} takes {alt_name} over {real_name}"
    if _is_franchise_star(pack, alt_id) and peak > 0:
        return f"{alt_name} lands with {label}"
    if peak > 0:
        return f"{label} drafts {alt_name} instead of {real_name}"
    if peak < 0:
        return f"{label} takes {alt_name} over {real_name}"
    return f"{label} swaps {real_name} for {alt_name}"


def _candidate_from_impact_card(
    card: Dict[str, Any], pack: DataPack
) -> Dict[str, Any]:
    team_id = card.get("team_id")
    peak = int(card.get("peak_win_delta") or 0)
    identity = int(card.get("identity_shift") or 0)
    factor = card.get("primary_factor") or ""
    alt_id = card.get("alt_player_id")
    real_id = card.get("real_player_id")
    headline = _render_impact_headline(card, pack)
    real_star = _is_franchise_star(pack, real_id)
    alt_star = _is_franchise_star(pack, alt_id)

    if real_star and peak < 0:
        category = "franchise_turning_point"
    elif alt_star and peak > 0:
        category = "franchise_turning_point"
    elif factor == "late-window contention fit" or (
        abs(peak) >= 3 and "window" in factor and not alt_star
    ):
        category = "contender_window"
    elif abs(peak) <= 1 and identity >= 2:
        category = "franchise_turning_point"
    elif peak != 0:
        category = "immediate_fit"
    else:
        category = "roster_construction"

    # Prefer impact-model star significance over raw win-delta magnitude alone.
    if real_star and peak < 0:
        significance = _star_significance(pack, real_id)
        fan = _star_fan_relevance(pack, real_id)
    elif alt_star and peak > 0:
        significance = _star_significance(pack, alt_id)
        fan = _star_fan_relevance(pack, alt_id)
    else:
        significance = min(9, abs(peak) + identity + (2 if card.get("final_band_changed") else 0))
        fan = min(8, abs(peak) + 1 + identity)

    causal = (
        f"Pick {card.get('pick_number')}: {card.get('alt_player_name')} instead of "
        f"{card.get('real_player_name')} on {card.get('team_name')} → "
        f"modeled {peak:+d} peak win delta"
        f"{' and identity shift ' + str(identity) if identity else ''} "
        f"(primary factor: {factor or 'fit'})."
    )
    pick = card.get("pick_number")
    return {
        "candidate_id": f"local:{team_id}:{card.get('alt_player_id')}",
        "source": "impact_card",
        "event_id": None,
        "category": category,
        "scope": "drafting_team",
        "headline": headline,
        "summary": (
            f"{card.get('alt_player_name')} instead of {card.get('real_player_name')} "
            f"on {short_team_name(card.get('team_name') or '')}."
        ),
        "causal_path": causal,
        "certainty": "strong_inference",
        "confidence": card.get("confidence") or "Low",
        "significance": significance,
        "fan_relevance_rating": fan,
        "teams": [team_id] if team_id else [],
        "players": [
            p
            for p in (card.get("alt_player_id"), card.get("real_player_id"))
            if p
        ],
        "multi_team": False,
        "franchise_defining": bool(
            real_star or alt_star or identity >= 3 or category == "franchise_turning_point"
        ),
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
        "cluster_key": f"pick-change:{pick}:{team_id}",
        "candidate_class": (
            "franchise_loses_drafted_star"
            if category == "franchise_turning_point" and peak < 0 and real_star
            else "franchise_gains_different_star"
            if category == "franchise_turning_point" and peak > 0 and alt_star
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
    # Named-event bump only for material hinges (avoid double-counting trivia).
    if c.get("named_event") and int(c.get("significance") or 0) >= 7:
        base += 1.5
    elif c.get("named_event"):
        base += 0.25
    if c.get("certainty") == "certain":
        base += 1.0
    if c.get("source") in {"historical_ripple", "historical_ripple_inference"}:
        base += 1.0
    if c.get("source") == "board_assignment" and c.get("franchise_defining"):
        base += 1.0
    if c.get("scope") == "drafting_team" and c.get("category") in {
        "contender_window",
        "immediate_fit",
    } and not c.get("franchise_defining"):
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
    if c.get("named_event") and int(c.get("significance") or 0) >= 7:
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
    # Explicit franchise-star reassignment is surprising relative to real history
    # even when it is local to a drafting team.
    if c.get("franchise_defining") and int(c.get("significance") or 0) >= 7:
        if c.get("candidate_class") in {
            "franchise_loses_drafted_star",
            "franchise_gains_different_star",
            "explicit_top3_reassignment",
            "franchise_era_or_identity_disappears",
        }:
            return 7.5 if c.get("scope") == "drafting_team" else 8.5
    if c.get("scope") == "drafting_team":
        # Generic local improvement is the obvious read.
        peak = abs(int(c.get("peak_win_delta") or 0))
        return max(1.0, 4.0 - peak * 0.35)
    # Low-significance named paths should not earn max surprise merely for leaving town.
    sig = int(c.get("significance") or 0)
    teams = set(c.get("teams") or [])
    if teams and teams.isdisjoint(drafting_team_ids):
        return 9.0 if sig >= 7 else (6.0 if sig >= 5 else 4.0)
    if c.get("multi_team"):
        return 7.5 if sig >= 7 else (5.5 if sig >= 5 else 3.5)
    return 6.0 if sig >= 6 else 4.5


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
    if c.get("source") == "board_assignment" and c.get("certainty") == "certain":
        score += 1.0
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

    # Stay-with-drafter gap only when a real Top 3 player is absent from the entire
    # alternate Top 3 (destination would have to be invented outside picks 1–3).
    # Players who merely move within the explicit Top 3 are representable.
    alt_ids = _alt_top3_player_ids(diff)
    # Ensure alt_ids includes unchanged picks: reconstruct from changes list.
    for row in (diff.get("what_changed") or {}).get("changes") or []:
        if row.get("alt_player_id"):
            alt_ids.add(row["alt_player_id"])
    missing_outside_top3 = []
    for row in (diff.get("what_changed") or {}).get("changes") or []:
        if not row.get("changed"):
            continue
        real_id = row.get("real_player_id")
        if not real_id or not _is_real_top3(pack, real_id):
            continue
        if real_id not in alt_ids:
            missing_outside_top3.append(real_id)
    # Also cover real Top 3 players omitted entirely from the alternate board.
    for pid, curated in pack.curated_players.items():
        try:
            orig = int(curated.get("original_pick"))
        except (TypeError, ValueError):
            continue
        if orig <= 3 and pid not in alt_ids and pid not in missing_outside_top3:
            # Only flag if this board actually changed something (else baseline).
            if any(r.get("changed") for r in (diff.get("what_changed") or {}).get("changes") or []):
                missing_outside_top3.append(pid)

    if missing_outside_top3:
        gaps.append(
            {
                "class": "displaced_player_lands_elsewhere",
                "status": "cannot_represent",
                "note": (
                    "Stay-with-drafter does not invent destinations outside picks 1–3 "
                    "for real Top 3 players absent from the alternate Top 3 "
                    f"({', '.join(missing_outside_top3)}). Moves that remain inside "
                    "the explicit Top 3 are represented as board-assignment candidates."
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
