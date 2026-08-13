"""Helpers for authoring Team Intelligence Pack JSON records."""

from __future__ import annotations

from typing import Any, Dict, List, Optional, Sequence


CLAIM = {
    "fact": "fact",
    "char": "sourced_characterization",
    "inf": "strong_inference",
    "proj": "editorial_projection",
}


def identity(
    *,
    team_id: str,
    team_name: str,
    conference: str,
    division: str,
    research_depth: str,
    coverage_status: str,
    competitive_phase_2020: str,
    organizational_direction_2020: str,
    core_players_2020: Sequence[str],
    coach_2020: str,
    decision_makers_2020: Sequence[str],
    public_roster_priorities: Sequence[Dict[str, Any]],
    draft_assets_and_constraints: str,
    immediate_basketball_needs: Sequence[str],
    team_identity_style: Dict[str, Any],
    locker_room_foundation: Dict[str, Any],
    starting_state_confidence: str = "Medium",
    major_gaps: Optional[Sequence[str]] = None,
) -> Dict[str, Any]:
    return {
        "team_id": team_id,
        "team_name": team_name,
        "conference": conference,
        "division": division,
        "research_depth": research_depth,
        "coverage_status": coverage_status,
        "coverage_start": "2020-draft",
        "coverage_end": "2026-offseason",
        "competitive_phase_2020": competitive_phase_2020,
        "organizational_direction_2020": organizational_direction_2020,
        "core_players_2020": list(core_players_2020),
        "coach_2020": coach_2020,
        "decision_makers_2020": list(decision_makers_2020),
        "public_roster_priorities": list(public_roster_priorities),
        "draft_assets_and_constraints": draft_assets_and_constraints,
        "immediate_basketball_needs": list(immediate_basketball_needs),
        "team_identity_style": team_identity_style,
        "locker_room_foundation": locker_room_foundation,
        "starting_state_confidence": starting_state_confidence,
        "major_gaps": list(major_gaps or []),
    }


def priority(
    claim: str,
    text: str,
    source_ids: Sequence[str],
    confidence: str = "Medium",
) -> Dict[str, Any]:
    return {
        "text": text,
        "claim_tier": claim,
        "confidence": confidence,
        "source_ids": list(source_ids),
    }


def event(
    *,
    event_id: str,
    date: str,
    year: int,
    season_id: str,
    event_type: str,
    teams: Sequence[str],
    players: Sequence[str],
    description: str,
    source_ids: Sequence[str],
    claim_tier: str,
    certainty: str,
    impact_domains: Sequence[str],
    required_prior_event_id: Optional[str] = None,
    downstream_event_ids: Optional[Sequence[str]] = None,
    counterfactual_candidate: bool = False,
    lead_eligibility: str = "inactive_support_only",
    dependency_claim_tier: str = "none",
    dependency_confidence: str = "Medium",
    dependency_source_ids: Optional[Sequence[str]] = None,
    dependency_note: str = "",
) -> Dict[str, Any]:
    out: Dict[str, Any] = {
        "event_id": event_id,
        "date": date,
        "year": year,
        "season_id": season_id,
        "event_type": event_type,
        "teams": list(teams),
        "players": list(players),
        "description": description,
        "source_ids": list(source_ids),
        "claim_tier": claim_tier,
        "certainty": certainty,
        "required_prior_event_id": required_prior_event_id,
        "downstream_event_ids": list(downstream_event_ids or []),
        "impact_domains": list(impact_domains),
        "counterfactual_candidate": counterfactual_candidate,
        "lead_eligibility": lead_eligibility,
        "may_lead": False,
    }
    if claim_tier == CLAIM["fact"]:
        out["dependency_claim_tier"] = dependency_claim_tier
        out["dependency_confidence"] = dependency_confidence
        out["dependency_source_ids"] = list(dependency_source_ids or [])
        out["dependency_note"] = dependency_note
    return out


def human(
    *,
    context_id: str,
    subject: str,
    start_season: str,
    end_season: str,
    domains: Sequence[str],
    source_said: str,
    multi_source_agreement: str,
    brain_inference: str,
    editorial_projection: str,
    cannot_safely_conclude: str,
    source_ids: Sequence[str],
    claim_tier: str = "sourced_characterization",
    confidence: str = "Medium",
) -> Dict[str, Any]:
    return {
        "context_id": context_id,
        "subject": subject,
        "start_season": start_season,
        "end_season": end_season,
        "impact_domains": list(domains),
        "source_said": source_said,
        "multi_source_agreement": multi_source_agreement,
        "brain_inference": brain_inference,
        "editorial_projection": editorial_projection,
        "cannot_safely_conclude": cannot_safely_conclude,
        "source_ids": list(source_ids),
        "claim_tier": claim_tier,
        "confidence": confidence,
        "universal_trait": False,
    }


def hinge(
    *,
    hinge_id: str,
    required_prior_facts: Sequence[str],
    causal_nodes: Sequence[Dict[str, Any]],
    broken_path: str,
    teams_reached: Sequence[str],
    players_reached: Sequence[str],
    immediate_team_impact: str,
    league_impact: str,
    long_range_consequence: str,
    human_organizational_consequence: str,
    source_ids: Sequence[str],
    terminal_claim_tier: str,
    confidence: str,
    cannot_safely_conclude: str,
    lead_eligibility: str = "inactive_future_lead",
) -> Dict[str, Any]:
    return {
        "hinge_id": hinge_id,
        "required_prior_facts": list(required_prior_facts),
        "causal_nodes": list(causal_nodes),
        "broken_path": broken_path,
        "teams_reached": list(teams_reached),
        "players_reached": list(players_reached),
        "immediate_team_impact": immediate_team_impact,
        "league_impact": league_impact,
        "long_range_consequence": long_range_consequence,
        "human_organizational_consequence": human_organizational_consequence,
        "source_ids": list(source_ids),
        "terminal_claim_tier": terminal_claim_tier,
        "confidence": confidence,
        "cannot_safely_conclude": cannot_safely_conclude,
        "lead_eligibility": lead_eligibility,
        "may_lead": False,
    }


def reaction(
    *,
    reaction_id: str,
    source_ids: Sequence[str],
    author_or_person: str,
    outlet: str,
    publication_date: str,
    access_date: str = "2026-08-10",
    teams: Sequence[str],
    players: Sequence[str],
    event_ids: Sequence[str],
    audience_lane: str,
    reaction_timing: str,
    position: str,
    sentiment: str,
    confidence: str,
    content_modes: Sequence[str],
    consensus_label: str,
    paraphrase: str,
    why_it_matters: str,
    usage_limitations: str,
) -> Dict[str, Any]:
    return {
        "reaction_id": reaction_id,
        "source_ids": list(source_ids),
        "author_or_person": author_or_person,
        "outlet_or_platform": outlet,
        "publication_date": publication_date,
        "access_date": access_date,
        "teams": list(teams),
        "players": list(players),
        "event_ids": list(event_ids),
        "audience_lane": audience_lane,
        "reaction_timing": reaction_timing,
        "position_or_interpretation": position,
        "sentiment_direction": sentiment,
        "confidence": confidence,
        "content_modes": list(content_modes),
        "consensus_label": consensus_label,
        "paraphrase": paraphrase,
        "why_it_matters": why_it_matters,
        "usage_limitations": usage_limitations,
    }


def seed(
    *,
    seed_id: str,
    pattern_id: str,
    summary: str,
    teams: Sequence[str],
    players: Sequence[str],
    hinge_ids: Sequence[str],
    claim_tier: str,
    recommended_status: str,
    evidence_readiness: str,
    cover_worthiness: str,
) -> Dict[str, Any]:
    return {
        "seed_id": seed_id,
        "pattern_id": pattern_id,
        "summary": summary,
        "teams": list(teams),
        "players": list(players),
        "hinge_ids": list(hinge_ids),
        "claim_tier": claim_tier,
        "status": "inactive",
        "may_lead": False,
        "recommended_status": recommended_status,
        "evidence_readiness": evidence_readiness,
        "cover_worthiness": cover_worthiness,
    }


def pack(
    *,
    identity_doc: Dict[str, Any],
    timeline_events: Sequence[Dict[str, Any]],
    human_context: Sequence[Dict[str, Any]],
    hinges: Sequence[Dict[str, Any]],
    reactions: Sequence[Dict[str, Any]],
    story_seeds: Sequence[Dict[str, Any]],
    major_gaps: Optional[Sequence[str]] = None,
    coverage_dimensions: Optional[Dict[str, Any]] = None,
    notes: str = "",
) -> Dict[str, Any]:
    gaps = list(major_gaps or identity_doc.get("major_gaps") or [])
    out: Dict[str, Any] = {
        "model_version": "team_intelligence_v1",
        "identity": identity_doc,
        "timeline_events": list(timeline_events),
        "human_context": list(human_context),
        "hinges": list(hinges),
        "reactions": list(reactions),
        "story_seeds": list(story_seeds),
        "major_gaps": gaps,
        "activation_note": (
            "Research corpus only. Story seeds and hinges remain inactive / "
            "may_lead=false until human calibration."
        ),
        "notes": notes,
    }
    if coverage_dimensions is not None:
        out["coverage_dimensions"] = dict(coverage_dimensions)
    return out
