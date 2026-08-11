"""
Results Brain v2 helpers — dated editorial chains, hero packages, claim guardrails.

Ledger facts stay in historical ripples / standings. This module assembles newsroom
candidates and front-page hero packages without inventing replacement trades or
exact alternate championships.
"""

from __future__ import annotations

import re
from typing import Any, Dict, List, Optional, Sequence, Tuple

from .data_pack import DataPack
from .win_delta import short_team_name

CLAIM_TIERS = (
    "fact",
    "sourced_characterization",
    "strong_inference",
    "editorial_projection",
)

# Generic hubs may remain as fallback citations but cannot be the only evidence
# beneath a lead-eligible editorial projection.
GENERIC_SOURCE_HUBS = frozenset(
    {
        "nba-com-coverage",
        "team-beat-coverage",
        "espn-retrospectives",
        "the-ringer-retrospectives",
        "yahoo-sports-coverage",
        "wikipedia-2020-draft",
        "nba-teams",
        "nba-2020-draft",
    }
)

# Board-specific drafting-team openers for Maxey spine (no invented trades/titles).
MAXEY_DRAFTING_TEAM_OPENERS = {
    "minnesota-timberwolves": (
        "Minnesota gains Maxey's creation engine while the historical Edwards path "
        "never begins in Minnesota. "
    ),
    "charlotte-hornets": (
        "Charlotte builds around Maxey's scoring-creation identity instead of the "
        "historical LaMelo-centered path. "
    ),
}

# Exact alternate outcome language that must not lead as fact.
HYPOTHETICAL_OUTCOME_BANS = (
    r"\bdefinitely win(?:s|ning)?\b",
    r"\bwin(?:s|ning)? the 20\d{2} championship\b",
    r"\bwin(?:s|ning)? the (?:nba )?finals\b",
    r"\bwin(?:s|ning)? (?:the )?title\b",
    r"\bclinches? (?:the )?championship\b",
    r"\bguaranteed (?:a )?(?:ring|title|championship)\b",
    r"\bawarded (?:mvp|dpoy|roy)\b",
)

# Insignificance / belittling phrases banned from hero leads.
INSIGNIFICANCE_BANS = (
    r"\bbarely (?:matters|notices|changes)\b",
    r"\broles more than nba history\b",
    r"\broles change more than league history\b",
    r"\bno meaningful downstream ripple\b",
    r"\bone disappointing outcome for another\b",
    r"\bneither path is a major historical hinge\b",
    r"\bstandings barely do\b",
    r"\bthe league barely notices\b",
    r"\binsignificant\b",
    r"\bhindsight\b",
)

OUTCOME_FIRST_BANS = (
    r"^\s*what if\b",
    r"^\s*imagine\b",
    r"^\s*could\b",
    r"^\s*how\b",
    r"^\s*this top 3\b",
    r"^\s*three picks erase\b",
)

COMPLEMENTARY_PLAYER_IDS = frozenset(
    {"onyeka-okongwu", "devin-vassell", "deni-avdija"}
)

PRIMARY_ENGINE_IDS = frozenset(
    {
        "anthony-edwards",
        "lamelo-ball",
        "tyrese-haliburton",
        "tyrese-maxey",
        "desmond-bane",
    }
)


def editorial_horizon(pack: DataPack) -> Dict[str, Any]:
    horizon = dict(pack.editorial_consequence_horizon or {})
    if horizon:
        return horizon
    return {
        "label": "2020 draft through 2026 offseason",
        "start_year": 2020,
        "end_year": 2026,
        "note": (
            "Editorial / historical consequence context only. "
            "Numerical standings fallout remains locked through 2024-25."
        ),
    }


def _lead_team_label(team_name: str) -> str:
    label = short_team_name(team_name or "") or (team_name or "")
    aliases = {
        "Warriors": "Golden State",
        "Timberwolves": "Minnesota",
        "Wolves": "Minnesota",
        "Hornets": "Charlotte",
        "Sixers": "Philadelphia",
        "76ers": "Philadelphia",
        "Grizzlies": "Memphis",
        "Kings": "Sacramento",
        "Pacers": "Indiana",
    }
    return aliases.get(label, label)


def _named_entities(
    *,
    players: Sequence[Any],
    teams: Sequence[Any],
    pack: DataPack,
    extra: Optional[Sequence[str]] = None,
) -> List[str]:
    out: List[str] = []
    seen = set()
    for pid in players or []:
        if not pid:
            continue
        name = pack.player_name(str(pid))
        key = name.lower()
        if key not in seen:
            seen.add(key)
            out.append(name)
    for tid in teams or []:
        if not tid:
            continue
        name = _lead_team_label(pack.team_name_for(str(tid)))
        key = name.lower()
        if key not in seen:
            seen.add(key)
            out.append(name)
    for item in extra or []:
        text = str(item or "").strip()
        if text and text.lower() not in seen:
            seen.add(text.lower())
            out.append(text)
    return out


def candidates_from_editorial_chains(
    diff: Dict[str, Any],
    pack: DataPack,
    pulled_ids: Dict[str, Dict[str, Any]],
) -> List[Dict[str, Any]]:
    """Build dated organizational / rivalry chain candidates for pulled players."""
    out: List[Dict[str, Any]] = []
    gsw_upgrade = _gsw_material_upgrade(diff, pack)

    for player_id, drafting in pulled_ids.items():
        for chain in pack.editorial_event_chains_by_player.get(player_id) or []:
            if chain.get("requires_gsw_material_upgrade") and not gsw_upgrade:
                continue
            out.append(_candidate_from_chain(chain, drafting, pack))
    return out


def _gsw_material_upgrade(diff: Dict[str, Any], pack: DataPack) -> bool:
    for row in (diff.get("what_changed") or {}).get("changes") or []:
        if not row.get("changed"):
            continue
        if row.get("team_id") != "golden-state-warriors":
            continue
        alt_id = row.get("alt_player_id")
        real_id = row.get("real_player_id")
        if alt_id and alt_id != real_id and alt_id != "james-wiseman":
            return True
    return False


def _candidate_from_chain(
    chain: Dict[str, Any],
    drafting: Dict[str, Any],
    pack: DataPack,
) -> Dict[str, Any]:
    drafting_team_id = (
        drafting.get("to_team_id")
        or drafting.get("team_id")
        or drafting.get("drafting_team_id")
    )
    drafting_team_name = (
        drafting.get("to_team_name")
        or drafting.get("team_name")
        or pack.team_name_for(drafting_team_id or "")
    )
    drafting_label = _lead_team_label(drafting_team_name)
    declaration = str(chain.get("declaration_template") or "").format(
        drafting_team=drafting_label
    )
    impact = str(chain.get("impact_summary_template") or "")
    if "{drafting_team}" in impact:
        impact = impact.format(drafting_team=drafting_label)
    opener = MAXEY_DRAFTING_TEAM_OPENERS.get(str(drafting_team_id or ""))
    if opener and chain.get("chain_id") == "maxey-philadelphia-lebron-2026":
        # Keep the Philly/LeBron spine; prepend drafting-team stake for MIN/CHA.
        if not impact.lower().startswith(opener[:24].lower()):
            impact = f"{opener}{impact}"
    nodes = list(chain.get("nodes") or [])
    claim_tiers = [str(n.get("claim_tier") or "") for n in nodes]
    has_projection = "editorial_projection" in claim_tiers
    candidate_class = chain.get("candidate_class") or "organizational_identity_chain"
    if has_projection and candidate_class == "organizational_identity_chain":
        # Dual-mark: organizational spine that culminates in dated projection.
        public_class = "dated_editorial_projection"
    else:
        public_class = candidate_class

    # Lead certainty stays strong_inference for humility even when the bow projects.
    certainty = "strong_inference"

    teams = list(chain.get("teams") or [])
    if drafting_team_id and drafting_team_id not in teams:
        teams = [drafting_team_id, *teams]
    players = [chain.get("trigger_player_id"), *(chain.get("related_players") or [])]
    for node in nodes:
        for pid in node.get("players") or []:
            if pid and pid not in players:
                players.append(pid)
        for tid in node.get("teams") or []:
            if tid and tid not in teams:
                teams.append(tid)
    players = [p for p in players if p]

    start_year = int(chain.get("start_year") or 2020)
    end_year = int(chain.get("end_year") or start_year)
    receipts = _receipts_from_nodes(nodes)
    causal_path = " → ".join(
        f"{n.get('year')}: {n.get('claim')}" for n in nodes if n.get("claim")
    )
    terminal_claim_tier = str(
        chain.get("terminal_claim_tier")
        or (
            "editorial_projection"
            if has_projection
            else (claim_tiers[-1] if claim_tiers else "strong_inference")
        )
    )
    if terminal_claim_tier not in CLAIM_TIERS:
        terminal_claim_tier = (
            "editorial_projection" if has_projection else "strong_inference"
        )
    named_entities = _named_entities_for_chain(
        chain=chain,
        nodes=nodes,
        drafting_team_id=drafting_team_id,
        declaration=declaration,
        pack=pack,
    )

    return {
        "candidate_id": f"editorial-chain:{chain.get('chain_id')}",
        "source": "editorial_event_chain",
        "category": chain.get("category") or "franchise_turning_point",
        "candidate_class": public_class,
        "board_role": "editorial_spine",
        "scope": "league",
        "headline": declaration,
        "summary": impact,
        "causal_path": causal_path,
        "certainty": certainty,
        "confidence": chain.get("confidence") or "Medium",
        "significance": int(chain.get("significance") or 8),
        "fan_relevance_rating": int(chain.get("fan_relevance") or 8),
        "teams": teams,
        "players": players,
        "multi_team": len({t for t in teams if t}) > 1,
        "franchise_defining": bool(chain.get("franchise_defining")),
        "named_event": bool(chain.get("named_event", True)),
        "named_entities": named_entities,
        "drafting_team_id": drafting_team_id,
        "trigger_player_id": chain.get("trigger_player_id"),
        "lead_eligible": bool(chain.get("may_lead", True)),
        "cluster_key": f"editorial-chain:{chain.get('chain_id')}",
        "chain_id": chain.get("chain_id"),
        "impact_domains": list(chain.get("impact_domains") or []),
        "start_year": start_year,
        "end_year": end_year,
        "time_span_label": chain.get("time_span_label")
        or f"{start_year} → {end_year}",
        "closing_bow": chain.get("closing_bow"),
        "causal_receipts": receipts,
        "chain_nodes": nodes,
        "rabbit_hole_hints": list(chain.get("rabbit_hole_hints") or []),
        "causal_step_count": len(nodes),
        "supported_temporal_distance": max(0, end_year - start_year),
        "terminal_claim_tier": terminal_claim_tier,
        "declaration_claim_tier": terminal_claim_tier,
        "editorial_projection_terminal": has_projection,
        "allows_editorial_projection_lead": has_projection
        and _projection_evidence_gate(nodes, pack),
    }


def _named_entities_for_chain(
    *,
    chain: Dict[str, Any],
    nodes: Sequence[Dict[str, Any]],
    drafting_team_id: Optional[str],
    declaration: str,
    pack: DataPack,
) -> List[str]:
    """Derive named entities from chain content only — never hardcode unrelated stars."""
    players: List[str] = []
    teams: List[str] = []
    if chain.get("trigger_player_id"):
        players.append(str(chain["trigger_player_id"]))
    for pid in chain.get("related_players") or []:
        if pid:
            players.append(str(pid))
    for tid in chain.get("teams") or []:
        if tid:
            teams.append(str(tid))
    if drafting_team_id:
        teams.insert(0, str(drafting_team_id))
    for node in nodes:
        for pid in node.get("players") or []:
            if pid:
                players.append(str(pid))
        for tid in node.get("teams") or []:
            if tid:
                teams.append(str(tid))
    years: List[str] = []
    for year in (chain.get("start_year"), chain.get("end_year")):
        if year is not None:
            years.append(str(int(year)))
    for node in nodes:
        if node.get("year") is not None:
            years.append(str(int(node["year"])))
    for match in re.findall(r"\b20\d{2}\b", declaration or ""):
        years.append(match)
    # Dated kicker metadata only when it belongs to this chain.
    label = str(chain.get("time_span_label") or "")
    for match in re.findall(r"\b20\d{2}\b", label):
        years.append(match)
    return _named_entities(
        players=players,
        teams=teams,
        pack=pack,
        extra=years,
    )


def _registry_source_ids(pack: Optional[DataPack]) -> Optional[set]:
    if pack is None:
        return None
    return {
        str(row.get("id"))
        for row in (pack.source_status or {}).get("factual_sources") or []
        if isinstance(row, dict) and row.get("id")
    }


def _projection_evidence_gate(
    nodes: Sequence[Dict[str, Any]],
    pack: Optional[DataPack] = None,
) -> bool:
    """Bold projection may lead only when the spine was earned, not merely labeled."""
    if not nodes:
        return False

    terminal_nodes = [
        n for n in nodes if n.get("claim_tier") == "editorial_projection"
    ]
    if not terminal_nodes:
        return False
    terminal_marked = any(
        n.get("may_lead") for n in terminal_nodes
    ) or str(nodes[-1].get("claim_tier") or "") == "editorial_projection"
    if not terminal_marked:
        return False

    fact_nodes = [
        n
        for n in nodes
        if n.get("claim_tier") == "fact" or n.get("certainty_tier") == "certain"
    ]
    if not fact_nodes:
        return False

    # Required-prior sequence must be a valid forward chain.
    seen_ids: set = set()
    by_id: Dict[str, Dict[str, Any]] = {}
    for node in nodes:
        claim = str(node.get("claim") or "").strip()
        if not claim:
            return False
        prior = node.get("required_prior")
        if prior is not None and prior not in seen_ids:
            return False
        node_id = node.get("node_id")
        if node_id:
            seen_ids.add(node_id)
            by_id[str(node_id)] = node

    # Adjacent support must stay semantically connected (shared player or team).
    for node in nodes:
        prior_id = node.get("required_prior")
        if not prior_id:
            continue
        prior = by_id.get(str(prior_id))
        if not prior:
            return False
        shared_players = set(node.get("players") or []) & set(prior.get("players") or [])
        shared_teams = set(node.get("teams") or []) & set(prior.get("teams") or [])
        if not shared_players and not shared_teams:
            return False

    registry = _registry_source_ids(pack)
    all_source_ids = [
        str(sid)
        for node in nodes
        for sid in (node.get("source_ids") or [])
        if sid
    ]
    if registry is not None and any(sid not in registry for sid in all_source_ids):
        return False

    # At least one specific (non-generic-hub) source-backed fact or characterization.
    specific_backed = False
    for node in nodes:
        if node.get("claim_tier") not in {"fact", "sourced_characterization"}:
            continue
        sids = [str(s) for s in (node.get("source_ids") or []) if s]
        if not sids:
            continue
        if any(sid not in GENERIC_SOURCE_HUBS for sid in sids):
            specific_backed = True
            break
    if not specific_backed:
        return False

    # Generic hubs alone cannot qualify — already enforced by specific_backed.
    support_count = sum(
        1
        for n in nodes
        if n.get("claim_tier")
        in {"sourced_characterization", "strong_inference", "fact"}
    )
    return support_count >= 2


def _receipts_from_nodes(nodes: Sequence[Dict[str, Any]]) -> List[Dict[str, Any]]:
    receipts: List[Dict[str, Any]] = []
    for node in nodes[:4]:
        tier = str(node.get("claim_tier") or "strong_inference")
        if tier not in CLAIM_TIERS:
            tier = "strong_inference"
        receipts.append(
            {
                "year": int(node.get("year") or 2020),
                "label": str(node.get("impact_domain") or "consequence").replace(
                    "_", " "
                ),
                "text": str(node.get("claim") or "").strip(),
                "tier": tier,
                "source_ids": list(node.get("source_ids") or [])[:6],
            }
        )
    return receipts


def complementary_board_candidate(
    diff: Dict[str, Any],
    pack: DataPack,
) -> Optional[Dict[str, Any]]:
    """Structural league-incentive candidate for complementary-player Top 3 boards."""
    changes = [
        row
        for row in (diff.get("what_changed") or {}).get("changes") or []
        if row.get("changed")
    ]
    if len(changes) < 3:
        return None
    alt_ids = {row.get("alt_player_id") for row in changes}
    if not COMPLEMENTARY_PLAYER_IDS.issubset(alt_ids):
        return None
    if alt_ids & PRIMARY_ENGINE_IDS:
        return None

    context_rows = [
        row
        for row in pack.editorial_context
        if row.get("context_id") == "complementary-lottery-archetype-pressure"
    ]
    characterization = (
        context_rows[0].get("characterization")
        if context_rows
        else (
            "Three lottery teams choose defense, shooting, and complementary value "
            "without securing a primary offensive engine."
        )
    )
    teams = [row.get("team_id") for row in changes if row.get("team_id")]
    players = [row.get("alt_player_id") for row in changes if row.get("alt_player_id")]
    headline = (
        "From the 2020 draft through 2025, a complementary Top 3 extends the search "
        "for primary creation — and sharpens skepticism about tanking for role archetypes"
    )
    summary = (
        f"{characterization} Minnesota, Golden State, and Charlotte still need a "
        f"creation engine later, so rebuild pressure lengthens and the draft-value "
        f"of pure complement pieces looks scarcer inside this model."
    )
    return {
        "candidate_id": "editorial:league-incentive-shift:complementary-top3",
        "source": "editorial_context",
        "category": "roster_construction",
        "candidate_class": "league_incentive_shift",
        "board_role": "editorial_spine",
        "scope": "league",
        "headline": headline,
        "summary": summary,
        "causal_path": (
            "Okongwu, Vassell, and Avdija occupy picks 1–3 → none of the three "
            "lottery slots secures a primary offensive engine → later roster "
            "construction still hunts creation → rebuild duration and archetype "
            "valuation incentives shift."
        ),
        "certainty": "speculative",
        "confidence": "Low",
        "significance": 9,
        "fan_relevance_rating": 8,
        "teams": teams,
        "players": players,
        "multi_team": True,
        "franchise_defining": False,
        "named_event": False,
        "named_entities": _named_entities(
            players=players, teams=teams, pack=pack, extra=["primary creation"]
        ),
        "drafting_team_id": teams[0] if teams else None,
        "trigger_player_id": None,
        "lead_eligible": True,
        "cluster_key": "editorial:league-incentive-shift",
        "impact_domains": [
            "draft_incentives",
            "tanking_perception",
            "archetype_valuation",
            "rebuild_duration",
        ],
        "start_year": 2020,
        "end_year": 2025,
        "time_span_label": "2020 DRAFT → 2025 REBUILD PRESSURE",
        "closing_bow": (
            "The board still matters — it changes how long these franchises hunt "
            "for a creation engine."
        ),
        "causal_receipts": [
            {
                "year": 2020,
                "label": "archetype stack",
                "text": (
                    "Picks 1–3 take Okongwu, Vassell, and Avdija — defense, shooting, "
                    "and complementary two-way value without a primary creator."
                ),
                "tier": "fact",
                "source_ids": ["nba-2020-draft-results", "basketball-reference-2020-draft"],
            },
            {
                "year": 2020,
                "label": "team environments",
                "text": (
                    "Minnesota, Golden State, and Charlotte each still need creation "
                    "or timeline resolution after the rewrite."
                ),
                "tier": "strong_inference",
                "source_ids": ["nba-2020-draft-results"],
            },
            {
                "year": 2025,
                "label": "incentive shift",
                "text": (
                    "Editorial projection: executives read complementary lottery "
                    "stacks as extending rebuild pressure rather than ending it."
                ),
                "tier": "editorial_projection",
                "source_ids": [],
            },
        ],
        "causal_step_count": 3,
        "supported_temporal_distance": 5,
        "terminal_claim_tier": "editorial_projection",
        "declaration_claim_tier": "editorial_projection",
        "editorial_projection_terminal": True,
        "allows_editorial_projection_lead": True,
        "honest_structural_consequence": True,
    }


def score_v2_dimensions(candidate: Dict[str, Any]) -> Dict[str, float]:
    """Inspectable Results Brain v2 scoring signals (0–10)."""
    text = " ".join(
        str(candidate.get(k) or "")
        for k in ("headline", "summary", "causal_path")
    ).lower()
    start = int(candidate.get("start_year") or 2020)
    end = int(candidate.get("end_year") or start)
    distance = int(
        candidate.get("supported_temporal_distance")
        if candidate.get("supported_temporal_distance") is not None
        else max(0, end - start)
    )
    steps = int(candidate.get("causal_step_count") or 0)
    if not steps:
        # Approximate depth from causal path arrows / synthesis markers.
        steps = max(1, str(candidate.get("causal_path") or "").count("→") + 1)

    temporal = 0.0
    if distance >= 5 and steps >= 3:
        temporal = 9.5
    elif distance >= 4 and steps >= 3:
        temporal = 8.5
    elif distance >= 2 and steps >= 2:
        temporal = 6.5
    elif distance >= 1:
        temporal = 4.0
    else:
        temporal = 2.0

    causal_depth = min(10.0, 2.0 + steps * 1.8)
    if candidate.get("source") == "editorial_event_chain":
        causal_depth = min(10.0, causal_depth + 1.5)

    org = 0.0
    domains = {str(d) for d in (candidate.get("impact_domains") or [])}
    org_domains = {
        "leadership",
        "locker_room",
        "organizational_identity",
        "relationship_building",
        "front_office_confidence",
        "recruitment_attractiveness",
        "team_culture",
        "legacy",
    }
    if domains & org_domains:
        org = 8.5
    if candidate.get("candidate_class") in {
        "organizational_identity_chain",
        "dated_editorial_projection",
    }:
        org = max(org, 9.5)
    if candidate.get("franchise_defining") and candidate.get("scope") == "league":
        org = max(org, 7.0)

    teams = {t for t in (candidate.get("teams") or []) if t}
    league_reach = min(10.0, len(teams) * 2.0)
    if candidate.get("candidate_class") == "whole_board_cascade":
        league_reach = min(10.0, league_reach + 1.5)

    specificity = 3.0
    if candidate.get("named_event"):
        specificity += 2.5
    if re.search(r"\b20\d{2}\b", text):
        specificity += 1.5
    if any(
        name in text
        for name in ("lebron", "sabonis", "haliburton", "maxey", "bane", "brown")
    ):
        specificity += 1.5
    if candidate.get("causal_receipts"):
        specificity += 1.0
    specificity = min(10.0, specificity)

    boldness = 2.0
    if candidate.get("allows_editorial_projection_lead"):
        boldness = 9.0
    elif candidate.get("editorial_projection_terminal"):
        boldness = 7.0
    elif candidate.get("candidate_class") == "league_incentive_shift":
        boldness = 7.5
    elif candidate.get("board_role") == "whole_board_cascade":
        boldness = 3.0

    support = 3.0
    receipts = list(candidate.get("causal_receipts") or [])
    if receipts:
        tiers = {r.get("tier") for r in receipts}
        support = 4.0 + len(receipts) * 1.2
        if "fact" in tiers:
            support += 1.5
        if "sourced_characterization" in tiers:
            support += 1.0
        if "editorial_projection" in tiers and "fact" in tiers:
            support += 0.5
    elif candidate.get("source") == "historical_ripple" and candidate.get("certainty") == "certain":
        support = 7.0
    support = min(10.0, support)

    # High obviousness = bad for hero (selection restatement / displacement-only).
    obviousness = 2.0
    if candidate.get("board_role") == "whole_board_cascade":
        obviousness = 8.5
    if re.search(r"^\s*three picks erase\b|^\s*this top 3 erases\b", text):
        obviousness = max(obviousness, 9.0)
    if candidate.get("candidate_class") in {
        "franchise_loses_drafted_star",
        "draft_night_routing_changes",
    } and candidate.get("source") != "editorial_event_chain":
        # Direct single-path displacement restatements are useful receipts, weak heroes.
        if "never" in text or "path" in text:
            obviousness = max(obviousness, 6.5)
    # Multi-era synthesis across two franchise centerpieces is not mere restatement.
    if candidate.get("candidate_class") == "franchise_era_or_identity_disappears":
        obviousness = min(obviousness, 3.5)
    if candidate.get("localized_roster_framing") and not candidate.get(
        "honest_structural_consequence"
    ):
        obviousness = max(obviousness, 7.0)
    if candidate.get("source") == "editorial_event_chain":
        obviousness = min(obviousness, 2.0)
    if candidate.get("candidate_class") == "league_incentive_shift":
        obviousness = min(obviousness, 3.0)

    return {
        "temporal_distance": round(temporal, 3),
        "causal_depth": round(causal_depth, 3),
        "organizational_identity": round(org, 3),
        "league_reach": round(league_reach, 3),
        "historical_specificity": round(specificity, 3),
        "editorial_boldness": round(boldness, 3),
        "causal_support": round(support, 3),
        "obviousness": round(obviousness, 3),
    }


def apply_claim_aware_guardrails(
    candidate: Dict[str, Any],
    total: float,
    penalties: List[Dict[str, Any]],
) -> Tuple[float, List[Dict[str, Any]], Dict[str, Any]]:
    """Replace blanket Finals/ring bans with claim-aware lead eligibility rules."""
    cand = dict(candidate)
    headline = str(cand.get("headline") or "")
    text = f"{headline} {cand.get('summary') or ''}".lower()

    if re.search(r"[?]\s*$", headline.strip()):
        pen = 18.0
        total -= pen
        penalties.append({"code": "question_hero", "amount": pen})
        cand["lead_eligible"] = False

    if any(re.search(p, headline, re.I) for p in OUTCOME_FIRST_BANS):
        # Soft penalty for throat-clearing / selection-restatement openers.
        pen = 10.0
        total -= pen
        penalties.append({"code": "non_outcome_first_opener", "amount": pen})

    if any(re.search(p, text, re.I) for p in INSIGNIFICANCE_BANS):
        pen = 20.0
        total -= pen
        penalties.append({"code": "insignificance_language", "amount": pen})
        cand["lead_eligible"] = False

    # Hypothetical championship/series/award as asserted fact cannot lead.
    if any(re.search(p, headline, re.I) for p in HYPOTHETICAL_OUTCOME_BANS):
        pen = 18.0
        total -= pen
        penalties.append({"code": "hypothetical_outcome_as_fact", "amount": pen})
        cand["lead_eligible"] = False

    # Real erased Finals history or chase stakes may be named when not asserted as
    # an alternate winner. Only block when certainty is speculative AND the claim
    # asserts a new title/series/award outcome as fact.
    certainty = cand.get("certainty") or "strong_inference"
    if certainty == "speculative" and re.search(
        r"\b(?:wins?|won|clinches?|captures?)\b.{0,40}\b(?:championship|title|finals|ring)\b",
        headline,
        re.I,
    ):
        pen = 16.0
        total -= pen
        penalties.append({"code": "speculative_title_assertion", "amount": pen})
        cand["lead_eligible"] = False

    # Editorial projection may lead only through the evidence gate.
    if cand.get("editorial_projection_terminal") and not cand.get(
        "allows_editorial_projection_lead"
    ):
        if cand.get("candidate_class") == "dated_editorial_projection":
            cand["lead_eligible"] = False
            pen = 12.0
            total -= pen
            penalties.append({"code": "projection_without_evidence_gate", "amount": pen})

    return total, penalties, cand


def build_hero_package(
    lead: Dict[str, Any],
    scored: Sequence[Dict[str, Any]],
    pack: DataPack,
    diff: Dict[str, Any],
) -> Dict[str, Any]:
    """Assemble the Python-owned front-page package for the selected lead."""
    start_year = int(lead.get("start_year") or 2020)
    end_year = int(lead.get("end_year") or start_year)
    label = str(
        lead.get("time_span_label")
        or (
            f"{start_year} DRAFT → {end_year}"
            if end_year > start_year
            else str(start_year)
        )
    )
    declaration = str(lead.get("headline") or "").strip()
    impact = str(lead.get("summary") or "").strip()
    bow = lead.get("closing_bow")
    if bow is not None:
        bow = str(bow).strip() or None

    receipts = list(lead.get("causal_receipts") or [])[:4]
    if not receipts:
        receipts = _fallback_receipts(lead)

    rabbit_holes = select_rabbit_holes(lead, scored, pack, diff)

    confidence = lead.get("confidence") or "Medium"
    if confidence not in {"Medium", "Low"}:
        confidence = "Medium"
    # Alternate-timeline humility: projection-led heroes stay Medium max.
    if lead.get("editorial_projection_terminal"):
        confidence = "Medium" if confidence == "Medium" else "Low"

    domains = list(lead.get("impact_domains") or [])
    if not domains and lead.get("category"):
        domains = [str(lead.get("category"))]

    terminal_claim_tier = str(
        lead.get("terminal_claim_tier")
        or lead.get("declaration_claim_tier")
        or ""
    )
    if terminal_claim_tier not in CLAIM_TIERS:
        if lead.get("editorial_projection_terminal"):
            terminal_claim_tier = "editorial_projection"
        else:
            receipt_tiers = [
                str(r.get("tier") or "")
                for r in receipts
                if str(r.get("tier") or "") in CLAIM_TIERS
            ]
            terminal_claim_tier = (
                receipt_tiers[-1] if receipt_tiers else "strong_inference"
            )

    return {
        "kicker": label,
        "declaration": declaration,
        "impact_summary": impact,
        "closing_bow": bow,
        "time_span": {
            "start_year": start_year,
            "end_year": end_year,
            "label": label,
        },
        "impact_domains": domains[:8],
        "causal_receipts": receipts,
        "rabbit_holes": rabbit_holes,
        "confidence": confidence,
        "terminal_claim_tier": terminal_claim_tier,
        "declaration_claim_tier": terminal_claim_tier,
    }


def _fallback_receipts(lead: Dict[str, Any]) -> List[Dict[str, Any]]:
    tier = {
        "certain": "fact",
        "strong_inference": "strong_inference",
        "speculative": "editorial_projection",
    }.get(str(lead.get("certainty") or ""), "strong_inference")
    text = str(lead.get("causal_path") or lead.get("summary") or "").strip()
    if not text:
        return []
    return [
        {
            "year": int(lead.get("end_year") or lead.get("start_year") or 2020),
            "label": str(lead.get("category") or "consequence").replace("_", " "),
            "text": text[:280],
            "tier": tier,
            "source_ids": [],
        }
    ]


def select_rabbit_holes(
    lead: Dict[str, Any],
    scored: Sequence[Dict[str, Any]],
    pack: DataPack,
    diff: Dict[str, Any],
) -> List[Dict[str, Any]]:
    """Pick up to three distinct supporting clusters, not headline rewrites."""
    holes: List[Dict[str, Any]] = []
    used_domains = set()
    used_clusters = {lead.get("cluster_key"), lead.get("candidate_id")}
    lead_text = f"{lead.get('headline')} {lead.get('summary')}".lower()

    # Chain-authored hints first (e.g. GSW bridge when Maxey lands there).
    drafting_team_id = lead.get("drafting_team_id")
    for hint in lead.get("rabbit_hole_hints") or []:
        req = hint.get("requires_drafting_team_id")
        if req and req != drafting_team_id:
            continue
        domain = str(hint.get("impact_domain") or "supporting")
        holes.append(
            {
                "title": hint.get("title") or "Supporting path",
                "summary": hint.get("summary") or "",
                "years": list(hint.get("years") or []),
                "teams": list(hint.get("teams") or []),
                "players": list(hint.get("players") or []),
                "certainty": hint.get("certainty") or "strong_inference",
                "impact_domain": domain,
                "candidate_id": f"hint:{hint.get('hint_id') or domain}",
            }
        )
        used_domains.add(domain)
        if len(holes) >= 3:
            return holes

    preferred_domain_order = (
        "team_building",
        "downstream_trade",
        "rivalry",
        "contender_window",
        "legacy",
        "draft_incentives",
        "roster_construction",
        "player_career",
    )

    def _domain_for(cand: Dict[str, Any]) -> str:
        domains = list(cand.get("impact_domains") or [])
        if domains:
            return str(domains[0])
        cls = str(cand.get("candidate_class") or "")
        if "trade" in cls:
            return "downstream_trade"
        if "cascade" in cls:
            return "league_landscape"
        if "routing" in cls:
            return "draft_path"
        if cand.get("scope") == "drafting_team":
            return "team_building"
        return str(cand.get("category") or "supporting")

    ranked = [
        c
        for c in scored
        if c.get("candidate_id") != lead.get("candidate_id")
        and c.get("cluster_key") not in used_clusters
        and c.get("candidate_id") not in used_clusters
    ]
    def _hole_rank(c: Dict[str, Any]) -> tuple:
        domain = _domain_for(c)
        # Prefer distinct non-hero franchises/domains over restated hero clusters.
        hero_players = {str(p) for p in (lead.get("players") or []) if p}
        cand_players = {str(p) for p in (c.get("players") or []) if p}
        overlap = len(hero_players & cand_players)
        return (
            0 if c.get("board_role") == "whole_board_cascade" else 1,
            overlap,
            0 if domain in preferred_domain_order else 1,
            -float(c.get("total_score") or 0),
            c.get("candidate_id") or "",
        )

    ranked.sort(key=_hole_rank)

    # Prefer breadth across domains; always try to keep cascade if present.
    cascade = next(
        (c for c in ranked if c.get("board_role") == "whole_board_cascade"), None
    )

    def _accept(cand: Dict[str, Any], domain: str) -> Optional[Dict[str, Any]]:
        title = str(cand.get("headline") or "").strip()
        summary = str(cand.get("summary") or "").strip()
        blob = f"{title} {summary}".lower()
        if not title:
            return None
        # Reject near-duplicate of the hero spine (keep whole-board cascade).
        if cand.get("board_role") != "whole_board_cascade":
            if lead.get("chain_id") == "maxey-philadelphia-lebron-2026":
                if "philadelphia" in blob and ("maxey" in blob or "lebron" in blob):
                    return None
                if "lebron" in blob and "2026" in blob:
                    return None
            overlap_tokens = [
                tok
                for tok in ("lebron", "philadelphia", "maxey", "2026")
                if tok in lead_text and tok in blob
            ]
            if lead.get("chain_id") and len(overlap_tokens) >= 3:
                return None
        if domain in used_domains and cand.get("board_role") != "whole_board_cascade":
            return None
        return {
            "title": title,
            "summary": summary[:320],
            "years": sorted(
                {
                    y
                    for y in (
                        cand.get("start_year"),
                        cand.get("end_year"),
                    )
                    if isinstance(y, int)
                }
            ),
            "teams": list(cand.get("teams") or [])[:4],
            "players": list(cand.get("players") or [])[:4],
            "certainty": cand.get("certainty") or "strong_inference",
            "impact_domain": domain,
            "candidate_id": cand.get("candidate_id"),
        }

    if cascade:
        item = _accept(cascade, "league_landscape")
        if item:
            holes.append(item)
            used_domains.add("league_landscape")
            used_clusters.add(cascade.get("cluster_key"))
            used_clusters.add(cascade.get("candidate_id"))

    # Domain-preferred pass.
    for domain in preferred_domain_order:
        if len(holes) >= 3:
            break
        for cand in ranked:
            if cand.get("candidate_id") in used_clusters:
                continue
            if _domain_for(cand) != domain and domain not in (
                cand.get("impact_domains") or []
            ):
                # Also match category aliases.
                if domain == "downstream_trade" and cand.get("candidate_class") != (
                    "downstream_trade_erased"
                ):
                    continue
                if domain == "team_building" and cand.get("scope") != "drafting_team":
                    continue
                if domain not in (cand.get("impact_domains") or []) and _domain_for(
                    cand
                ) != domain:
                    continue
            item = _accept(cand, domain)
            if not item:
                continue
            holes.append(item)
            used_domains.add(domain)
            used_clusters.add(cand.get("cluster_key"))
            used_clusters.add(cand.get("candidate_id"))
            break

    # Fill remaining with highest-scoring distinct leftovers.
    for cand in ranked:
        if len(holes) >= 3:
            break
        if cand.get("candidate_id") in used_clusters:
            continue
        domain = _domain_for(cand)
        item = _accept(cand, domain)
        if not item:
            continue
        holes.append(item)
        used_domains.add(domain)
        used_clusters.add(cand.get("cluster_key"))
        used_clusters.add(cand.get("candidate_id"))

    return holes[:3]


def baseline_hero_package() -> Dict[str, Any]:
    return {
        "kicker": "2020 DRAFT · REALITY BOARD",
        "declaration": "Reality holds",
        "impact_summary": (
            "The Top 3 matches the real 2020 board. This report preserves and recaps "
            "the historical fork rather than inventing alternate fallout."
        ),
        "closing_bow": None,
        "time_span": {
            "start_year": 2020,
            "end_year": 2020,
            "label": "2020 DRAFT · REALITY BOARD",
        },
        "impact_domains": ["baseline"],
        "causal_receipts": [
            {
                "year": 2020,
                "label": "baseline",
                "text": "Edwards, Wiseman, and Ball remain in their real draft slots.",
                "tier": "fact",
                "source_ids": ["nba-2020-draft-results"],
            }
        ],
        "rabbit_holes": [],
        "confidence": "Medium",
        "terminal_claim_tier": "fact",
        "declaration_claim_tier": "fact",
    }


def enrich_localized_roster_structural(
    candidate: Dict[str, Any],
) -> Dict[str, Any]:
    """Normalize localized-roster candidates into affirmative structural framing."""
    cand = dict(candidate)
    cid = str(cand.get("candidate_id") or "")
    if cid == "localized-roster:structural-pressure":
        cand["headline"] = (
            "The rewrite reshapes roster incentives more than the title board"
        )
        cand["summary"] = (
            "No star-displacement hinge dominates, so the strongest supported meaning "
            "is structural: roles, runway, and draft-value incentives shift even when "
            "the championship picture stays quieter inside this model."
        )
        cand["causal_path"] = (
            "Changed Top 3 picks alter complementary roles and development paths; "
            "available historical dependencies do not support a louder franchise-star "
            "claim, so the lead stays on incentive and identity pressure."
        )
        cand["localized_roster_framing"] = False
        cand["honest_structural_consequence"] = True
        cand["candidate_class"] = "league_incentive_shift"
        cand["start_year"] = 2020
        cand["end_year"] = 2025
        cand["time_span_label"] = "2020 DRAFT → STRUCTURAL PRESSURE"
        cand["closing_bow"] = (
            "Quiet boards still change how franchises value creation and patience."
        )
        cand["significance"] = max(int(cand.get("significance") or 0), 6)
    elif cid.startswith("localized-roster-swap:") or cand.get(
        "localized_roster_framing"
    ):
        # Affirmative copy is authored upstream; clear framing flag for score parity
        # with the prior enrich path (no +10 framing bonus after normalization).
        if not cand.get("closing_bow"):
            cand["closing_bow"] = (
                "The pick still matters because it prolongs the search for a real engine."
            )
        cand["localized_roster_framing"] = False
        cand["honest_structural_consequence"] = True
        if cand.get("candidate_class") == "localized_roster_consequence":
            cand["candidate_class"] = "localized_roster_consequence"
    return cand
