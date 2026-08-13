"""
Results Brain v2 helpers — dated editorial chains, hero packages, claim guardrails.

Ledger facts stay in historical ripples / standings. This module assembles newsroom
candidates and front-page hero packages without inventing replacement trades or
exact alternate championships.
"""

from __future__ import annotations

import re
from typing import Any, Dict, List, Optional, Sequence, Set, Tuple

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

# Internal editorial/process vocabulary must not appear in public NBA copy.
PUBLIC_COPY_FORBIDDEN_PATTERNS = (
    re.compile(r"\bcover threshold\b", re.I),
    re.compile(r"\bowns? the cover\b", re.I),
    re.compile(r"\bco-equal heroes?\b", re.I),
    re.compile(r"\bnot co-equal\b", re.I),
    re.compile(r"\bpileup\b", re.I),
    re.compile(r"\brabbit holes?\b", re.I),
    re.compile(r"\bresearch candidate\b", re.I),
    re.compile(r"\bresearch-only\b", re.I),
    re.compile(r"\bevidence gate\b", re.I),
    re.compile(r"\bcalibration\b", re.I),
    re.compile(r"\bdeclaration selection\b", re.I),
    re.compile(r"\bshare(?:s|ing)? the declaration\b", re.I),
    re.compile(r"\bSupporting rabbit\b"),
    re.compile(r"\bmeaningful Supporting\b"),
    re.compile(r"\bclears the cover\b", re.I),
    re.compile(r"\bforce the cover\b", re.I),
    re.compile(r"\bdeserves the cover\b", re.I),
    re.compile(r"\bHero\b"),
    re.compile(r"\bSupporting\b"),
    re.compile(r"\bresearch this\b", re.I),
    re.compile(r"\bconditional research\b", re.I),
)

# Affirmative overclaims of the exact historical package as total impossibility.
HALIBURTON_OVERCLAIM_PATTERNS = (
    re.compile(r"\bSabonis trade never happens\b", re.I),
    re.compile(r"\bcould never acquire Sabonis\b", re.I),
    re.compile(r"\bnever acquire Sabonis through\b", re.I),
)


def public_copy_lint_errors(*texts: str) -> List[str]:
    """Return forbidden internal editorial/process phrases found in public copy."""
    errors: List[str] = []
    for text in texts:
        blob = str(text or "")
        if not blob.strip():
            continue
        for pat in PUBLIC_COPY_FORBIDDEN_PATTERNS:
            if pat.search(blob):
                errors.append(f"public copy contains internal vocabulary: {pat.pattern}")
        for pat in HALIBURTON_OVERCLAIM_PATTERNS:
            if pat.search(blob):
                errors.append(f"Haliburton overclaim: {pat.pattern}")
    # Deduplicate while preserving order.
    seen: Set[str] = set()
    out: List[str] = []
    for err in errors:
        if err not in seen:
            seen.add(err)
            out.append(err)
    return out


def hint_is_public_eligible(hint: Dict[str, Any]) -> bool:
    """Research-only / unfinished hints stay internal."""
    if hint.get("public_eligible") is False:
        return False
    if str(hint.get("status") or "") == "research_only":
        return False
    if hint.get("research_only"):
        return False
    blob = f"{hint.get('title') or ''} {hint.get('summary') or ''}".lower()
    if any(
        token in blob
        for token in (
            "research candidate",
            "conditional research",
            "research the later",
            "research this",
            "not an automatic fact",
            "not automatic hero",
            "research-only",
        )
    ):
        return False
    if not str(hint.get("title") or "").strip():
        return False
    if not str(hint.get("summary") or "").strip():
        return False
    if public_copy_lint_errors(str(hint.get("title") or ""), str(hint.get("summary") or "")):
        return False
    sources = list(hint.get("source_ids") or [])
    certainty = str(hint.get("certainty") or "")
    if certainty == "speculative" and not sources:
        return False
    return True


def validate_editorial_event_chains(chains: Sequence[Dict[str, Any]]) -> List[str]:
    """Generic chronology / span validation for authored editorial chains."""
    errors: List[str] = []
    for chain in chains:
        cid = str(chain.get("chain_id") or "?")
        nodes = list(chain.get("nodes") or [])
        years = [int(n["year"]) for n in nodes if n.get("year") is not None]
        if years != sorted(years):
            errors.append(f"{cid}: node years must be nondecreasing; got {years}")
        by_id = {
            str(n.get("node_id")): n for n in nodes if n.get("node_id") is not None
        }
        for node in nodes:
            prior_id = node.get("required_prior")
            if not prior_id:
                continue
            prior = by_id.get(str(prior_id))
            if not prior:
                errors.append(
                    f"{cid}: node {node.get('node_id')} required_prior "
                    f"{prior_id!r} not found"
                )
                continue
            if int(prior.get("year") or 0) > int(node.get("year") or 0):
                errors.append(
                    f"{cid}: required_prior {prior_id} year "
                    f"{prior.get('year')} is later than dependent "
                    f"{node.get('node_id')} year {node.get('year')}"
                )
        if years:
            start = int(chain.get("start_year") or years[0])
            end = int(chain.get("end_year") or years[-1])
            if start > min(years):
                errors.append(
                    f"{cid}: start_year {start} must be <= earliest node {min(years)}"
                )
            if end < max(years):
                errors.append(
                    f"{cid}: end_year {end} must be >= latest node {max(years)}"
                )
        for field in (
            "declaration_template",
            "impact_summary_template",
            "closing_bow",
        ):
            errors.extend(
                f"{cid}.{field}: {err}"
                for err in public_copy_lint_errors(str(chain.get(field) or ""))
            )
        for hint in chain.get("rabbit_hole_hints") or []:
            if not hint_is_public_eligible(hint):
                continue
            errors.extend(
                f"{cid}.hint:{hint.get('hint_id')}: {err}"
                for err in public_copy_lint_errors(
                    str(hint.get("title") or ""), str(hint.get("summary") or "")
                )
            )
    return errors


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
    """Build dated organizational / rivalry chain candidates.

    Supports:
    - pulled outside-Top-3 players (legacy)
    - historical_path_erased activation for displaced historical Top 3 paths
    - requires_drafting_team_id gates (e.g. GSW must draft Bane)
    """
    out: List[Dict[str, Any]] = []
    gsw_upgrade = _gsw_material_upgrade(diff, pack)
    seen_chain_ids: Set[str] = set()

    for player_id, drafting in pulled_ids.items():
        for chain in pack.editorial_event_chains_by_player.get(player_id) or []:
            mode = str(chain.get("activation_mode") or "pulled_player")
            if mode not in {"pulled_player", ""}:
                continue
            if chain.get("requires_gsw_material_upgrade") and not gsw_upgrade:
                continue
            required_team = chain.get("requires_drafting_team_id")
            if required_team and drafting.get("to_team_id") != required_team:
                continue
            cid = str(chain.get("chain_id") or "")
            if cid in seen_chain_ids:
                continue
            seen_chain_ids.add(cid)
            out.append(_candidate_from_chain(chain, drafting, pack))

    # Historical Top 3 path-erasure chains (e.g. Edwards never Minnesota #1).
    for chain in pack.editorial_event_chains or []:
        if str(chain.get("activation_mode") or "") != "historical_path_erased":
            continue
        cid = str(chain.get("chain_id") or "")
        if cid in seen_chain_ids:
            continue
        drafting = _drafting_context_for_path_erasure(diff, pack, chain)
        if not drafting:
            continue
        if chain.get("requires_gsw_material_upgrade") and not gsw_upgrade:
            continue
        seen_chain_ids.add(cid)
        out.append(_candidate_from_chain(chain, drafting, pack))
    return out


def _drafting_context_for_path_erasure(
    diff: Dict[str, Any],
    pack: DataPack,
    chain: Dict[str, Any],
) -> Optional[Dict[str, Any]]:
    """Return drafting context when a historical must-be-on-team path is erased."""
    prior = chain.get("required_prior") or {}
    player_id = str(prior.get("player_id") or chain.get("trigger_player_id") or "")
    must_team = str(prior.get("must_be_on_team_id") or "")
    if not player_id or not must_team:
        return None
    landing_team_id = ""
    landing_team_name = ""
    landing_pick = None
    for row in (diff.get("what_changed") or {}).get("changes") or []:
        if str(row.get("alt_player_id") or "") == player_id:
            landing_team_id = str(row.get("team_id") or "")
            landing_team_name = str(
                row.get("team_name") or pack.team_name_for(landing_team_id)
            )
            landing_pick = row.get("pick_number")
            break
    reassigned_in_top3 = bool(landing_team_id)
    # Path erased when the historical team no longer selects that player.
    for row in (diff.get("what_changed") or {}).get("changes") or []:
        if not row.get("changed"):
            continue
        if str(row.get("team_id") or "") != must_team:
            continue
        if str(row.get("real_player_id") or "") != player_id:
            continue
        return {
            "player_id": player_id,
            "player_name": pack.player_name(player_id),
            "to_pick": row.get("pick_number"),
            "to_team_id": row.get("team_id"),
            "to_team_name": row.get("team_name") or pack.team_name_for(row.get("team_id") or ""),
            "real_player_id": row.get("real_player_id"),
            "real_player_name": row.get("real_player_name"),
            "alt_player_id": row.get("alt_player_id"),
            "trigger_reassigned_in_top3": reassigned_in_top3,
            "landing_team_id": landing_team_id,
            "landing_team_name": landing_team_name,
            "landing_pick": landing_pick,
        }
    return None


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
    activation_mode = str(chain.get("activation_mode") or "pulled_player")
    is_path_erasure = activation_mode == "historical_path_erased"

    historical_path_team_id = ""
    historical_path_team_name = ""
    historical_pick = None
    landing_team_id = str(drafting.get("landing_team_id") or "")
    landing_team_name = str(drafting.get("landing_team_name") or "")
    landing_pick = drafting.get("landing_pick")
    reassigned = bool(drafting.get("trigger_reassigned_in_top3"))

    if is_path_erasure:
        historical_path_team_id = str(
            drafting.get("to_team_id")
            or drafting.get("team_id")
            or drafting.get("drafting_team_id")
            or ""
        )
        historical_path_team_name = str(
            drafting.get("to_team_name")
            or drafting.get("team_name")
            or pack.team_name_for(historical_path_team_id)
        )
        historical_pick = drafting.get("to_pick")
        # drafting_team_id = team that actually selects the trigger on the board.
        if reassigned and landing_team_id:
            drafting_team_id = landing_team_id
            drafting_team_name = landing_team_name or pack.team_name_for(landing_team_id)
        else:
            drafting_team_id = historical_path_team_id
            drafting_team_name = historical_path_team_name
    else:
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

    drafting_label = _lead_team_label(str(drafting_team_name or ""))
    landing_label = _lead_team_label(landing_team_name)
    format_kwargs = {
        "drafting_team": drafting_label,
        "landing_team": landing_label or "another Top 3 team",
    }
    declaration = str(chain.get("declaration_template") or "")
    try:
        declaration = declaration.format(**format_kwargs)
    except KeyError:
        declaration = declaration.format(drafting_team=drafting_label)
    impact = str(chain.get("impact_summary_template") or "")
    if "{" in impact:
        try:
            impact = impact.format(**format_kwargs)
        except KeyError:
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
    for tid in (
        drafting_team_id,
        historical_path_team_id,
        landing_team_id,
    ):
        if tid and tid not in teams:
            teams.append(str(tid))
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
    # Omitted path-erasure (no Top 3 landing): never invent a destination.
    if is_path_erasure and not reassigned:
        trigger_name = pack.player_name(str(chain.get("trigger_player_id") or "")) or "the player"
        hist_label = _lead_team_label(historical_path_team_name) or "the historical team"
        declaration = (
            f"In {start_year} {hist_label} never drafts {trigger_name}—"
            f"and the franchise-face identity that followed never begins."
        )
        impact = (
            f"{trigger_name} is not interchangeable depth. Remove {hist_label}'s historical "
            f"No. 1 path and the franchise loses the competitive ambition, public face, and "
            f"organizational gravity that defined that era through {end_year}."
        )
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
        drafting_team_id=str(drafting_team_id or "") or None,
        declaration=declaration,
        pack=pack,
        extra_team_ids=[
            tid
            for tid in (historical_path_team_id, landing_team_id, drafting_team_id)
            if tid
        ],
    )

    all_hints = list(chain.get("rabbit_hole_hints") or [])
    public_hints = [h for h in all_hints if hint_is_public_eligible(h)]
    research_hints = [h for h in all_hints if not hint_is_public_eligible(h)]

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
        "historical_path_team_id": historical_path_team_id or None,
        "historical_path_team_name": historical_path_team_name or None,
        "historical_pick": historical_pick,
        "landing_team_id": landing_team_id or None,
        "landing_team_name": landing_team_name or None,
        "landing_pick": landing_pick,
        "trigger_player_id": chain.get("trigger_player_id"),
        "lead_eligible": bool(chain.get("may_lead", True))
        and not (is_path_erasure and not reassigned),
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
        "rabbit_hole_hints": public_hints,
        "research_only_hints": research_hints,
        "causal_step_count": len(nodes),
        "supported_temporal_distance": max(0, end_year - start_year),
        "terminal_claim_tier": terminal_claim_tier,
        "declaration_claim_tier": terminal_claim_tier,
        "editorial_projection_terminal": has_projection,
        "allows_editorial_projection_lead": has_projection
        and _projection_evidence_gate(nodes, pack),
        "package_architecture": chain.get("package_architecture"),
        "package_signals": dict(chain.get("package_signals") or {}),
        "research_gated": bool(chain.get("research_gated")),
        "trigger_reassigned_in_top3": reassigned,
        "activation_mode": activation_mode,
        "outranked_supporting_package": dict(
            chain.get("outranked_supporting_package") or {}
        )
        or None,
    }


def _named_entities_for_chain(
    *,
    chain: Dict[str, Any],
    nodes: Sequence[Dict[str, Any]],
    drafting_team_id: Optional[str],
    declaration: str,
    pack: DataPack,
    extra_team_ids: Optional[Sequence[str]] = None,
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
    for tid in extra_team_ids or []:
        if tid:
            teams.append(str(tid))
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


def _registry_source_ids(pack: Optional[DataPack]) -> Set[str]:
    if pack is None:
        return set()
    status = pack.source_status or {}
    out: Set[str] = set()
    for bucket in ("factual_sources", "intelligence_sources"):
        for row in status.get(bucket) or []:
            if isinstance(row, dict) and row.get("id"):
                out.add(str(row["id"]))
    return out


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
    # Chronological public receipts: year ascending, preserving authored order
    # within the same year so required-prior topology stays intact.
    ordered = [
        n
        for _, n in sorted(
            enumerate(nodes),
            key=lambda item: (int(item[1].get("year") or 0), item[0]),
        )
    ]
    receipts: List[Dict[str, Any]] = []
    for node in ordered[:4]:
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

    # Package-selection signals (inspectable; light touch). All six fields score.
    signals = candidate.get("package_signals") or {}
    coherence = float(signals.get("causal_coherence") or 0)
    hinge = float(signals.get("shared_hinge_strength") or 0)
    downstream = float(signals.get("downstream_connectivity") or 0)
    complexity = float(signals.get("bundle_complexity") or 0)
    collision = float(signals.get("independent_hero_collision") or 0)
    load = float(signals.get("reader_cognitive_load") or 0)
    if coherence >= 8:
        causal_depth = min(10.0, causal_depth + 0.8)
        org = max(org, min(10.0, org + 0.5))
    if hinge >= 8:
        causal_depth = min(10.0, causal_depth + 0.4)
    if downstream >= 8:
        league_reach = min(10.0, league_reach + 0.5)
    if complexity >= 7 and coherence < 8:
        # High volume without coherence reads as pileup.
        obviousness = max(obviousness, 6.0)
        league_reach = max(0.0, league_reach - 0.8)
    if collision >= 6 or load >= 7:
        # Forced synthesis / overpacked packages lose sharpness.
        obviousness = max(obviousness, 6.5)
        league_reach = max(0.0, league_reach - 1.0)
    arch = str(candidate.get("package_architecture") or "")
    if arch.startswith("singular") or arch in {
        "identity_hero_with_transaction_scaffolding",
        "causal_braid",
    }:
        if coherence >= 7:
            org = max(org, 9.0)
        if arch == "causal_braid" and hinge >= 8:
            causal_depth = min(10.0, causal_depth + 0.5)

    if candidate.get("board_role") == "whole_board_cascade":
        obviousness = max(obviousness, 8.5)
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
    receipts = [
        r
        for _, r in sorted(
            enumerate(receipts),
            key=lambda item: (int(item[1].get("year") or 0), item[0]),
        )
    ]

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

    package = {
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
    lint_errors = public_copy_lint_errors(
        declaration,
        impact,
        bow or "",
        *[
            f"{h.get('title') or ''} {h.get('summary') or ''}"
            for h in rabbit_holes
        ],
    )
    if lint_errors:
        # Soft-fail visibility for audits; tests assert emptiness.
        package["public_copy_lint_errors"] = lint_errors
    return package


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


BOARD_FACT_SOURCE_IDS = (
    "nba-2020-draft-results",
    "basketball-reference-2020-draft",
)


def candidate_public_rabbit_hole_eligible(
    cand: Dict[str, Any],
    pack: DataPack,
) -> bool:
    """Universal evidence gate for every public rabbit-hole origin."""
    if cand.get("research_gated"):
        return False
    if cand.get("public_eligible") is False:
        return False
    if str(cand.get("status") or "") == "research_only":
        return False
    title = str(cand.get("headline") or cand.get("title") or "").strip()
    summary = str(cand.get("summary") or "").strip()
    if not title or not summary:
        return False
    if public_copy_lint_errors(title, summary):
        return False
    if not cand.get("candidate_id"):
        return False
    certainty = str(cand.get("certainty") or "").strip()
    if not certainty:
        return False
    claim_tier = str(
        cand.get("claim_tier")
        or cand.get("terminal_claim_tier")
        or ""
    ).strip()
    source = str(cand.get("source") or "")
    board_role = str(cand.get("board_role") or "")
    source_ids = [str(s) for s in (cand.get("source_ids") or []) if s]
    board_like = source in {
        "board_assignment",
        "board_ripple",
        "board_gain",
        "board_loss",
        "board_swap",
        "board_multi_era",
    } or board_role in {
        "star_loss",
        "star_gain",
        "whole_board_cascade",
        "explicit_top3_reassignment",
    } or source == "whole_board_cascade" or str(cand.get("candidate_class") or "") in {
        "explicit_top3_reassignment",
        "franchise_gains_different_star",
        "franchise_loses_drafted_star",
    }
    if board_like and not source_ids:
        source_ids = list(BOARD_FACT_SOURCE_IDS)
        if not claim_tier:
            claim_tier = "fact"
    if not claim_tier:
        # Historical/development claims must declare a tier.
        if source in {"historical_ripple", "historical_ripple_inference", "editorial_event_chain"}:
            return False
        claim_tier = "strong_inference"
    # verified_path_fact alone is never enough without resolving sources.
    if not source_ids:
        return False
    registry = _registry_source_ids(pack)
    if any(sid not in registry for sid in source_ids):
        return False
    return True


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

    # Pairwise-demoted Edwards identity becomes the monster Supporting card under Maxey.
    if lead.get("chain_id") == "maxey-philadelphia-lebron-2026" or lead.get(
        "candidate_id"
    ) == "editorial-chain:maxey-philadelphia-lebron-2026":
        edwards = next(
            (
                c
                for c in scored
                if c.get("candidate_id")
                == "editorial-chain:edwards-minnesota-franchise-identity"
                and c.get("trigger_reassigned_in_top3")
            ),
            None,
        )
        if edwards:
            pkg = dict(edwards.get("outranked_supporting_package") or {})
            landing_name = _lead_team_label(
                str(
                    edwards.get("landing_team_name")
                    or edwards.get("drafting_team_name")
                    or "another Top 3 team"
                )
            ) or "another Top 3 team"
            landing_id = str(
                edwards.get("landing_team_id") or edwards.get("drafting_team_id") or ""
            )
            title = str(
                pkg.get("title_template")
                or pkg.get("title")
                or edwards.get("headline")
                or ""
            ).replace("{landing_team}", landing_name).strip()
            if landing_id == "golden-state-warriors" and pkg.get("gsw_summary_template"):
                summary = str(pkg.get("gsw_summary_template")).strip()
            else:
                summary = str(
                    pkg.get("summary_template")
                    or pkg.get("summary")
                    or edwards.get("summary")
                    or ""
                ).replace("{landing_team}", landing_name).strip()
            source_ids = list(pkg.get("source_ids") or edwards.get("source_ids") or [])
            probe = {
                **edwards,
                "headline": title,
                "summary": summary,
                "source_ids": source_ids,
                "claim_tier": pkg.get("claim_tier") or "sourced_characterization",
                "certainty": pkg.get("certainty") or "strong_inference",
                "research_gated": False,
                "public_eligible": True,
            }
            if candidate_public_rabbit_hole_eligible(probe, pack) and not public_copy_lint_errors(
                title, summary
            ):
                holes.append(
                    {
                        "title": title,
                        "summary": summary,
                        "years": list(pkg.get("years") or [2020, 2024]),
                        "teams": list(edwards.get("teams") or [])[:4],
                        "players": list(edwards.get("players") or [])[:4],
                        "certainty": probe["certainty"],
                        "claim_tier": probe["claim_tier"],
                        "source_ids": source_ids[:6],
                        "impact_domain": pkg.get("impact_domain")
                        or "organizational_identity",
                        "candidate_id": edwards.get("candidate_id"),
                    }
                )
                used_domains.add("organizational_identity")
                used_clusters.add(edwards.get("cluster_key"))
                used_clusters.add(edwards.get("candidate_id"))

    # Chain-authored public hints first (research-only hints are filtered upstream).
    drafting_team_id = lead.get("drafting_team_id")
    for hint in lead.get("rabbit_hole_hints") or []:
        if not hint_is_public_eligible(hint):
            continue
        req = hint.get("requires_drafting_team_id")
        if req and req != drafting_team_id:
            continue
        domain = str(hint.get("impact_domain") or "supporting")
        title = str(hint.get("title") or "").strip()
        summary = str(hint.get("summary") or "").strip()
        if public_copy_lint_errors(title, summary):
            continue
        probe = {
            "candidate_id": f"hint:{hint.get('hint_id') or domain}",
            "headline": title,
            "summary": summary,
            "certainty": hint.get("certainty") or "strong_inference",
            "claim_tier": hint.get("claim_tier") or hint.get("certainty") or "strong_inference",
            "source_ids": list(hint.get("source_ids") or []),
            "source": "editorial_event_chain",
            "research_gated": False,
            "public_eligible": True,
        }
        if not candidate_public_rabbit_hole_eligible(probe, pack):
            continue
        holes.append(
            {
                "title": title,
                "summary": summary,
                "years": list(hint.get("years") or []),
                "teams": list(hint.get("teams") or []),
                "players": list(hint.get("players") or []),
                "certainty": hint.get("certainty") or "strong_inference",
                "claim_tier": hint.get("claim_tier")
                or hint.get("certainty")
                or "strong_inference",
                "source_ids": list(hint.get("source_ids") or [])[:6],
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
        # Omission-only path-erasure stays off public rabbit-hole cards.
        and not (
            c.get("activation_mode") == "historical_path_erased"
            and not c.get("trigger_reassigned_in_top3")
        )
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
        if public_copy_lint_errors(title, summary):
            return None
        if not candidate_public_rabbit_hole_eligible(cand, pack):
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
        source_ids = list(cand.get("source_ids") or [])
        if not source_ids and candidate_public_rabbit_hole_eligible(cand, pack):
            source_ids = list(BOARD_FACT_SOURCE_IDS)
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
            "claim_tier": cand.get("claim_tier")
            or cand.get("terminal_claim_tier")
            or "strong_inference",
            "source_ids": source_ids[:6],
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
