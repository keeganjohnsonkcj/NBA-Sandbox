"""
Team Intelligence Pack — load, validate, and coverage audit helpers.

Research corpus for Results Brain expansion. Does not retune lead-story weights
and does not activate new story seeds. Runtime/export remain network-free.
"""

from __future__ import annotations

import json
import re
from pathlib import Path
from typing import Any, Dict, List, Optional, Sequence, Set, Tuple
from urllib.parse import urlparse

CLAIM_TIERS = frozenset(
    {
        "fact",
        "sourced_characterization",
        "strong_inference",
        "editorial_projection",
    }
)

RESEARCH_DEPTHS = frozenset({"deep", "researched", "scaffold", "skeleton"})
COVERAGE_STATUSES = frozenset(
    {
        "priority_a_round1",
        "priority_a_scaffold",
        "priority_b_league_context",
    }
)
LEAD_ELIGIBILITY = frozenset(
    {
        "inactive_support_only",
        "inactive_future_lead",
        "support_only",
    }
)
SEED_STATUSES = frozenset({"inactive"})
RECOMMENDED_STATUSES = frozenset(
    {
        "ready_for_calibration",
        "supporting_only",
        "research_hypothesis",
        "needs_exact_sourcing",
        "needs_research",
        "reject",
    }
)
CONSENSUS_LABELS = frozenset(
    {
        "broad_consensus",
        "multi_source_agreement",
        "meaningful_minority",
        "representative_anecdote",
        "contested",
        "unavailable",
    }
)

REQUIRED_INTEL_SOURCE_FIELDS = (
    "source_type",
    "audience_lane",
    "evidence_mode",
    "original_reporting",
    "independence_group",
    "specificity",
    "time_proximity",
    "credibility",
    "known_bias_or_perspective",
    "supports_fact",
    "supports_characterization",
    "supports_inference_only",
    "may_support_lead",
    "usage_note",
    "author",
    "publication_date",
    "accessed_date",
    "url",
    "url_verification_status",
    "url_verified_date",
    "url_verification_method",
)

URL_VERIFICATION_STATUSES = frozenset(
    {
        "verified_resolves",
        "verified_via_search",
        "verified_paywalled",
        "blocked_by_automation",
        "broken",
        "unverified",
    }
)

# Expert-side lanes that can underwrite a world-versus-nerds finding.
NERD_SIDE_EVIDENCE_LANES = frozenset(
    {
        "film_analytics_analysis",
        "draft_scouting",
        "process_fit_analysis",
    }
)
NERD_SIDE_EVIDENCE_MODES = frozenset({"film_or_data", "scouting"})
NERD_SIDE_SOURCE_TYPES = frozenset({"film_analytics", "draft_scouting"})

TIME_SHIFT_MARKERS = (
    re.compile(r"\btime[_\s-]?shift", re.I),
    re.compile(r"\bpre-?draft\b.+\bhindsight\b|\bhindsight\b.+\bpre-?draft\b", re.I),
)

LOCKED_GOLD_A_PLAYER_TOKENS = frozenset({"haliburton", "maxey", "bane"})
SOURCE_AUDIT_MAX_AGE_DAYS = 45

GENERIC_HUB_SOURCE_IDS = frozenset(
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

GENERIC_URL_PATHS = frozenset(
    {
        "",
        "/",
        "/news",
        "/news/",
        "/nba",
        "/nba/",
        "/sports",
        "/sports/",
    }
)

ANALYSIS_AUDIENCE_LANES = frozenset(
    {
        "national_analysis",
        "local_beat_reporting",
        "film_analytics_analysis",
        "draft_scouting",
        "process_fit_analysis",
        "contemporary_hot_take",
        "hindsight_retrospective",
        "fan_community_reaction",
    }
)

FACT_AUDIENCE_LANES = frozenset(
    {
        "official_league_or_team_fact",
        "transaction_reporting",
    }
)

INVENTED_OUTCOME_FACT_PATTERNS = (
    re.compile(r"\bdefinitely win(?:s|ning)?\b", re.I),
    re.compile(r"\bwin(?:s|ning)? the 20\d{2} championship\b", re.I),
    re.compile(r"\bwin(?:s|ning)? the (?:nba )?finals\b", re.I),
    re.compile(r"\bguaranteed (?:a )?(?:ring|title|championship)\b", re.I),
)

TRAP_MARKERS = (
    re.compile(r"\bbarely (?:matters|changes|notices)\b", re.I),
    re.compile(r"\bguarantees?\b", re.I),
    re.compile(r"\bintentionally\b", re.I),
    re.compile(r"\btrap\b", re.I),
    re.compile(r"\bdoctrine\b", re.I),
)

PACK_REL = Path("teams") / "intelligence"

ROUND1_TEAM_IDS = frozenset(
    {
        "minnesota-timberwolves",
        "golden-state-warriors",
        "charlotte-hornets",
        "philadelphia-76ers",
        "sacramento-kings",
        "indiana-pacers",
        "memphis-grizzlies",
    }
)


def default_data_root() -> Path:
    return Path(__file__).resolve().parents[2] / "data"


def pack_root(data_root: Optional[Path] = None) -> Path:
    return (data_root or default_data_root()) / PACK_REL


def default_audit_path(data_root: Optional[Path] = None) -> Path:
    root = data_root or default_data_root()
    return root / "generated" / "redraft2020" / "team-intelligence-coverage-audit.json"


def default_source_audit_path(data_root: Optional[Path] = None) -> Path:
    root = data_root or default_data_root()
    return root / "generated" / "redraft2020" / "team-intelligence-source-audit.json"


def default_calibration_packet_path(repo_root: Optional[Path] = None) -> Path:
    root = repo_root or Path(__file__).resolve().parents[2]
    return (
        root
        / "docs"
        / "reports"
        / "human-calibration-packet-team-intelligence-v1.1.1.md"
    )


def _read_json(path: Path) -> Any:
    with path.open(encoding="utf-8") as f:
        return json.load(f)


def _registry_sources(source_status: Dict[str, Any]) -> Dict[str, Dict[str, Any]]:
    out: Dict[str, Dict[str, Any]] = {}
    for group in ("factual_sources", "intelligence_sources"):
        for row in source_status.get(group) or []:
            if isinstance(row, dict) and row.get("id"):
                out[str(row["id"])] = row
    return out


def url_specificity(url: str) -> str:
    """Infer specificity band from URL shape."""
    raw = (url or "").strip()
    if not raw or raw.lower() in {"unknown", "n/a"}:
        return "unknown"
    parsed = urlparse(raw)
    path = (parsed.path or "").rstrip("/") or "/"
    # normalize
    path_l = path.lower()
    if path_l in GENERIC_URL_PATHS or path_l.endswith("/news"):
        # nba.com/news is a hub
        if path_l in {"/news", "/"} or path_l.endswith("/news"):
            # allow /news/<slug> as specific
            parts = [p for p in path.split("/") if p]
            if len(parts) <= 1 or (len(parts) == 1 and parts[0] == "news"):
                return "generic_homepage_hub"
            if parts == ["news"]:
                return "generic_homepage_hub"
    parts = [p for p in path.split("/") if p]
    if not parts:
        return "generic_homepage_hub"
    if parts[0] in {"news", "story", "articles", "article", "stories"} and len(parts) >= 2:
        return "specific_article"
    if len(parts) >= 2:
        return "specific_article"
    return "outlet_section"


def is_generic_specificity(spec: str) -> bool:
    return spec in {"generic_homepage_hub", "outlet_section"}


def load_pack(data_root: Optional[Path] = None) -> Dict[str, Any]:
    """Load index + all team records + meta taxonomies from disk."""
    root = pack_root(data_root)
    index = _read_json(root / "index.json")
    teams: Dict[str, Dict[str, Any]] = {}
    for row in index.get("teams") or []:
        team_id = str(row.get("team_id") or "")
        if not team_id:
            continue
        teams[team_id] = _read_json(root / "teams" / f"{team_id}.json")
    meta_dir = root / "meta"
    meta = {
        "reaction_taxonomy": _read_json(meta_dir / "reaction-taxonomy.json"),
        "source_quality_taxonomy": _read_json(meta_dir / "source-quality-taxonomy.json"),
        "story_patterns": _read_json(meta_dir / "story-patterns.json"),
    }
    wvn_path = meta_dir / "world-versus-nerds.json"
    if wvn_path.exists():
        meta["world_versus_nerds"] = _read_json(wvn_path)
    watchlist_path = root / "source-intake" / "watchlist.json"
    watchlist = _read_json(watchlist_path) if watchlist_path.exists() else {"rows": []}
    return {
        "root": root,
        "index": index,
        "teams": teams,
        "meta": meta,
        "watchlist": watchlist,
    }


def derived_independence_groups(
    source_ids: Sequence[Any],
    registry: Dict[str, Dict[str, Any]],
) -> List[str]:
    groups: List[str] = []
    seen: Set[str] = set()
    for sid in source_ids or []:
        row = registry.get(str(sid)) or {}
        group = str(row.get("independence_group") or sid)
        if group not in seen:
            seen.add(group)
            groups.append(group)
    return groups


def analysis_independence_groups(
    source_ids: Sequence[Any],
    registry: Dict[str, Dict[str, Any]],
) -> List[str]:
    """Independence groups that may count toward analytical consensus."""
    groups: List[str] = []
    seen: Set[str] = set()
    for sid in source_ids or []:
        row = registry.get(str(sid)) or {}
        lane = str(row.get("audience_lane") or "")
        # Official fact pages / pure transaction records do not count as analysis agreement.
        if lane in FACT_AUDIENCE_LANES and lane != "local_beat_reporting":
            # local beat can be reporting AND analysis-capable; transaction/official fact alone cannot
            if lane == "official_league_or_team_fact":
                continue
            if lane == "transaction_reporting" and not row.get("supports_characterization"):
                continue
        if is_generic_specificity(str(row.get("specificity") or "")):
            continue
        if str(sid) in GENERIC_HUB_SOURCE_IDS:
            continue
        group = str(row.get("independence_group") or sid)
        if group not in seen:
            seen.add(group)
            groups.append(group)
    return groups


def source_has_nerd_evidence_lane(row: Dict[str, Any]) -> bool:
    lane = str(row.get("audience_lane") or "")
    mode = str(row.get("evidence_mode") or "")
    stype = str(row.get("source_type") or "")
    return (
        lane in NERD_SIDE_EVIDENCE_LANES
        or mode in NERD_SIDE_EVIDENCE_MODES
        or stype in NERD_SIDE_SOURCE_TYPES
    )


def validate_intelligence_sources(source_status: Dict[str, Any]) -> List[str]:
    errors: List[str] = []
    for row in source_status.get("intelligence_sources") or []:
        if not isinstance(row, dict):
            continue
        sid = str(row.get("id") or "unknown")
        for field in REQUIRED_INTEL_SOURCE_FIELDS:
            if field not in row or row.get(field) is None or row.get(field) == "":
                errors.append(f"intelligence_source {sid}: missing required field {field}")
        url = str(row.get("url") or "")
        declared = str(row.get("specificity") or "")
        inferred = url_specificity(url)
        if declared == "specific_article" and inferred != "specific_article":
            errors.append(
                f"intelligence_source {sid}: specificity=specific_article but URL shape is {inferred} ({url})"
            )
        if declared in {"outlet_section", "generic_homepage_hub"} and row.get(
            "may_support_lead"
        ) is True:
            errors.append(
                f"intelligence_source {sid}: generic/outlet specificity cannot may_support_lead=true"
            )
        if inferred == "generic_homepage_hub" and declared == "specific_article":
            errors.append(
                f"intelligence_source {sid}: generic hub URL cannot be labeled specific_article"
            )
        status = str(row.get("url_verification_status") or "")
        if status and status not in URL_VERIFICATION_STATUSES:
            errors.append(
                f"intelligence_source {sid}: invalid url_verification_status={status!r}"
            )
        if status == "broken" and row.get("may_support_lead") is True:
            errors.append(
                f"intelligence_source {sid}: broken URL cannot may_support_lead=true"
            )
        if status in {"verified_resolves", "verified_paywalled", "verified_via_search", "blocked_by_automation"}:
            if status == "blocked_by_automation" and not row.get("url_verification_note"):
                errors.append(
                    f"intelligence_source {sid}: blocked_by_automation requires verification note"
                )
    return errors


def validate_pack(
    pack: Dict[str, Any],
    *,
    franchise_ids: Sequence[str],
    source_status: Dict[str, Any],
    known_player_ids: Optional[Sequence[str]] = None,
) -> List[str]:
    """Return validation error strings (empty means ok)."""
    errors: List[str] = []
    errors.extend(validate_intelligence_sources(source_status))
    franchise_set = set(franchise_ids)
    registry = _registry_sources(source_status)
    source_ids = set(registry)

    index = pack.get("index") or {}
    teams = pack.get("teams") or {}
    index_ids = [str(r.get("team_id") or "") for r in (index.get("teams") or [])]

    if sorted(index_ids) != sorted(franchise_set):
        missing = sorted(franchise_set - set(index_ids))
        extra = sorted(set(index_ids) - franchise_set)
        if missing:
            errors.append(f"index missing franchise teams: {missing}")
        if extra:
            errors.append(f"index has unknown teams: {extra}")

    if set(teams) != set(index_ids):
        errors.append(
            "team files do not match index: "
            f"missing={sorted(set(index_ids) - set(teams))} "
            f"extra={sorted(set(teams) - set(index_ids))}"
        )

    pattern_ids = {
        str(p.get("pattern_id"))
        for p in ((pack.get("meta") or {}).get("story_patterns") or {}).get("patterns")
        or []
        if p.get("pattern_id")
    }
    audience_lanes = {
        str(a.get("id"))
        for a in ((pack.get("meta") or {}).get("reaction_taxonomy") or {}).get(
            "audience_lanes"
        )
        or []
        if a.get("id")
    }

    global_ids: Dict[str, str] = {}

    def claim_id(kind: str, team_id: str, value: str) -> None:
        if value in global_ids and global_ids[value] != f"{kind}:{team_id}":
            errors.append(
                f"duplicate id '{value}' across {global_ids[value]} and {kind}:{team_id}"
            )
        global_ids[value] = f"{kind}:{team_id}"

    for team_id, doc in sorted(teams.items()):
        errors.extend(
            _validate_team_doc(
                team_id,
                doc,
                franchise_set=franchise_set,
                registry=registry,
                source_ids=source_ids,
                pattern_ids=pattern_ids,
                audience_lanes=audience_lanes,
                claim_id=claim_id,
            )
        )

    errors.extend(_validate_world_versus_nerds(pack, registry))
    return errors


def _validate_team_doc(
    team_id: str,
    doc: Dict[str, Any],
    *,
    franchise_set: Set[str],
    registry: Dict[str, Dict[str, Any]],
    source_ids: Set[str],
    pattern_ids: Set[str],
    audience_lanes: Set[str],
    claim_id,
) -> List[str]:
    errors: List[str] = []
    identity = doc.get("identity") or {}
    if identity.get("team_id") != team_id:
        errors.append(f"{team_id}: identity.team_id mismatch")
    depth = identity.get("research_depth")
    if depth not in RESEARCH_DEPTHS:
        errors.append(f"{team_id}: invalid research_depth={depth!r}")
    status = identity.get("coverage_status")
    if status not in COVERAGE_STATUSES:
        errors.append(f"{team_id}: invalid coverage_status={status!r}")

    if depth == "skeleton" and status != "priority_b_league_context":
        errors.append(f"{team_id}: skeleton depth must be priority_b_league_context")
    if depth == "deep" and status != "priority_a_round1":
        errors.append(f"{team_id}: deep depth requires coverage_status=priority_a_round1")
    if depth == "deep" and team_id not in ROUND1_TEAM_IDS:
        errors.append(f"{team_id}: deep status reserved for Round 1 pathway teams")

    gaps = doc.get("major_gaps") or identity.get("major_gaps") or []
    if depth in {"skeleton", "scaffold"} and not gaps:
        errors.append(f"{team_id}: {depth} pack must declare major_gaps")

    if depth == "deep":
        errors.extend(_validate_deep_coverage(team_id, doc))

    events = list(doc.get("timeline_events") or [])
    event_ids: Set[str] = set()
    by_id: Dict[str, Dict[str, Any]] = {}
    for ev in events:
        eid = str(ev.get("event_id") or "")
        if not eid:
            errors.append(f"{team_id}: timeline event missing event_id")
            continue
        if eid in event_ids:
            errors.append(f"{team_id}: duplicate event_id {eid}")
        event_ids.add(eid)
        by_id[eid] = ev
        claim_id("event", team_id, eid)
        errors.extend(_validate_claimish(team_id, eid, ev, source_ids, registry))
        # Fact vs inferred dependency separation
        if ev.get("claim_tier") == "fact":
            dep_tier = ev.get("dependency_claim_tier")
            if dep_tier is None:
                errors.append(
                    f"{team_id}/{eid}: fact events must set dependency_claim_tier "
                    "(use null only via explicit 'none' string if no dependency claim)"
                )
            elif dep_tier not in CLAIM_TIERS | {"none"}:
                errors.append(
                    f"{team_id}/{eid}: invalid dependency_claim_tier={dep_tier!r}"
                )
            elif dep_tier != "none":
                if not ev.get("dependency_note"):
                    errors.append(f"{team_id}/{eid}: dependency_claim needs dependency_note")
                if ev.get("dependency_confidence") not in {"High", "Medium", "Low"}:
                    errors.append(
                        f"{team_id}/{eid}: dependency_claim needs dependency_confidence"
                    )
        lead_el = ev.get("lead_eligibility")
        if lead_el not in LEAD_ELIGIBILITY:
            errors.append(f"{team_id}/{eid}: invalid lead_eligibility={lead_el!r}")
        if ev.get("may_lead") is True:
            errors.append(
                f"{team_id}/{eid}: may_lead=true forbidden in research corpus phase"
            )
        for tid in ev.get("teams") or []:
            if tid not in franchise_set:
                errors.append(f"{team_id}/{eid}: unknown team ref {tid}")

    for eid, ev in by_id.items():
        prior = ev.get("required_prior_event_id")
        if prior:
            if prior not in by_id:
                errors.append(f"{team_id}/{eid}: unresolved required_prior {prior}")
            else:
                py = by_id[prior].get("year")
                ey = ev.get("year")
                if isinstance(py, int) and isinstance(ey, int) and ey < py:
                    errors.append(
                        f"{team_id}/{eid}: year {ey} precedes required prior {prior} ({py})"
                    )
        for down in ev.get("downstream_event_ids") or []:
            if down not in by_id:
                errors.append(f"{team_id}/{eid}: unresolved downstream {down}")

    if _has_causal_loop(
        {
            eid: (
                [ev["required_prior_event_id"]]
                if ev.get("required_prior_event_id")
                else []
            )
            for eid, ev in by_id.items()
        }
    ):
        errors.append(f"{team_id}: causal loop in timeline required_prior graph")

    for row in doc.get("human_context") or []:
        hid = str(row.get("context_id") or "")
        if not hid:
            errors.append(f"{team_id}: human_context missing context_id")
            continue
        claim_id("human", team_id, hid)
        if row.get("universal_trait") is True:
            errors.append(f"{team_id}/{hid}: universal_trait=true forbidden")
        errors.extend(_validate_claimish(team_id, hid, row, source_ids, registry))

    for hinge in doc.get("hinges") or []:
        hid = str(hinge.get("hinge_id") or "")
        if not hid:
            errors.append(f"{team_id}: hinge missing hinge_id")
            continue
        claim_id("hinge", team_id, hid)
        tier = hinge.get("terminal_claim_tier")
        if tier not in CLAIM_TIERS:
            errors.append(f"{team_id}/{hid}: invalid terminal_claim_tier={tier!r}")
        errors.extend(
            _validate_sources(team_id, hid, hinge.get("source_ids") or [], source_ids)
        )
        if hinge.get("may_lead") is True:
            errors.append(f"{team_id}/{hid}: hinge may_lead=true forbidden")
        if hinge.get("dependency_claim_tier") not in CLAIM_TIERS | {"none", None}:
            # optional but if present must be valid
            if hinge.get("dependency_claim_tier") is not None:
                errors.append(
                    f"{team_id}/{hid}: invalid dependency_claim_tier"
                )
        if tier in {"strong_inference", "editorial_projection"} and _only_generic_or_outlet(
            hinge.get("source_ids") or [], registry
        ):
            errors.append(
                f"{team_id}/{hid}: potentially lead-worthy hinge supported only by generic/outlet sources"
            )
        for node in hinge.get("causal_nodes") or []:
            node_event = node.get("event_id")
            if node_event and node_event not in by_id:
                errors.append(
                    f"{team_id}/{hid}: hinge causal node unknown event {node_event}"
                )

    for reaction in doc.get("reactions") or []:
        rid = str(reaction.get("reaction_id") or "")
        if not rid:
            errors.append(f"{team_id}: reaction missing reaction_id")
            continue
        claim_id("reaction", team_id, rid)
        lane = reaction.get("audience_lane")
        if lane and audience_lanes and lane not in audience_lanes:
            errors.append(f"{team_id}/{rid}: unknown audience_lane {lane}")
        srcs = reaction.get("source_ids") or []
        errors.extend(_validate_sources(team_id, rid, srcs, source_ids))
        # Reject manual independence inflation
        if "independence_groups" in reaction or "independence_group_count" in reaction:
            errors.append(
                f"{team_id}/{rid}: reaction must not author independence_groups/count; "
                "independence is derived from source registry"
            )
        consensus = reaction.get("consensus_label")
        if consensus not in CONSENSUS_LABELS:
            errors.append(f"{team_id}/{rid}: invalid consensus_label={consensus!r}")
        derived = analysis_independence_groups(srcs, registry)
        if consensus == "broad_consensus" and len(derived) < 3:
            errors.append(
                f"{team_id}/{rid}: broad_consensus requires >=3 specific independent "
                f"analysis-capable sources (derived={derived})"
            )
        if consensus == "multi_source_agreement" and len(derived) < 2:
            errors.append(
                f"{team_id}/{rid}: multi_source_agreement requires >=2 specific independent sources"
            )
        if consensus in {"broad_consensus", "multi_source_agreement"} and _only_generic_or_outlet(
            srcs, registry
        ):
            errors.append(
                f"{team_id}/{rid}: consensus cannot rest only on generic/outlet sources"
            )

    for seed in doc.get("story_seeds") or []:
        sid = str(seed.get("seed_id") or "")
        if not sid:
            errors.append(f"{team_id}: story_seed missing seed_id")
            continue
        claim_id("seed", team_id, sid)
        if seed.get("status") != "inactive":
            errors.append(f"{team_id}/{sid}: seeds must remain inactive")
        if seed.get("may_lead") is True:
            errors.append(f"{team_id}/{sid}: may_lead=true forbidden")
        if seed.get("recommended_status") not in RECOMMENDED_STATUSES:
            errors.append(f"{team_id}/{sid}: invalid recommended_status")
        pid = seed.get("pattern_id")
        if pid and pattern_ids and pid not in pattern_ids:
            errors.append(f"{team_id}/{sid}: unknown pattern_id {pid}")

    return errors


def _validate_deep_coverage(team_id: str, doc: Dict[str, Any]) -> List[str]:
    errors: List[str] = []
    events = doc.get("timeline_events") or []
    humans = doc.get("human_context") or []
    reactions = doc.get("reactions") or []
    hinges = doc.get("hinges") or []
    seeds = doc.get("story_seeds") or []
    if len(events) < 6:
        errors.append(f"{team_id}: deep requires >=6 timeline events (has {len(events)})")
    years = {e.get("year") for e in events if e.get("year") is not None}
    if len(years) < 3:
        errors.append(f"{team_id}: deep requires events spanning >=3 calendar years")
    if len(humans) < 2:
        errors.append(f"{team_id}: deep requires >=2 human_context rows")
    if len(reactions) < 4:
        errors.append(f"{team_id}: deep requires >=4 reactions")
    lanes = {r.get("audience_lane") for r in reactions}
    if len(lanes) < 3:
        errors.append(f"{team_id}: deep requires >=3 audience lanes in reactions")
    timings = {r.get("reaction_timing") for r in reactions}
    if not ({"draft_night", "immediate_aftermath", "pre_draft"} & timings) or not (
        {"one_season_reassessment", "multi_year_hindsight"} & timings
    ):
        errors.append(
            f"{team_id}: deep requires both contemporary and hindsight reaction timing"
        )
    if not (
        {"local_beat_reporting", "player_or_coach_firsthand"} & lanes
    ):
        errors.append(
            f"{team_id}: deep requires local_beat_reporting or player_or_coach_firsthand reaction"
        )
    if "film_analytics_analysis" not in lanes and "draft_scouting" not in lanes:
        errors.append(
            f"{team_id}: deep requires film_analytics_analysis or draft_scouting reaction"
        )
    if len(hinges) < 2:
        errors.append(f"{team_id}: deep requires >=2 hinges")
    if len(seeds) < 2:
        errors.append(f"{team_id}: deep requires >=2 story seeds")
    dims = doc.get("coverage_dimensions") or {}
    for key in (
        "schema_completeness",
        "factual_timeline_depth",
        "human_organizational_depth",
        "reaction_diversity",
        "source_specificity",
        "causal_hinge_readiness",
        "calibration_readiness",
    ):
        if key not in dims:
            errors.append(f"{team_id}: deep requires coverage_dimensions.{key}")
    return errors


def _validate_world_versus_nerds(
    pack: Dict[str, Any], registry: Dict[str, Dict[str, Any]]
) -> List[str]:
    errors: List[str] = []
    doc = ((pack.get("meta") or {}).get("world_versus_nerds")) or {}
    for row in doc.get("rows") or []:
        rid = str(row.get("contrast_id") or "unknown")
        status = row.get("status")
        if status not in {
            "finding",
            "research_hypothesis",
            "common_narrative_needs_verification",
            "insufficient_evidence",
        }:
            errors.append(f"world_vs_nerds {rid}: invalid status={status!r}")
        mainstream = [str(s) for s in (row.get("mainstream_source_ids") or [])]
        nerd = [str(s) for s in (row.get("film_analytics_or_scouting_source_ids") or [])]
        overlap = sorted(set(mainstream) & set(nerd))
        if overlap and status == "finding":
            errors.append(
                f"world_vs_nerds {rid}: finding cannot reuse sources on both sides: {overlap}"
            )
        if status == "finding":
            if len(mainstream) < 1 or len(nerd) < 1:
                errors.append(
                    f"world_vs_nerds {rid}: finding requires specific opposing source lanes"
                )
            for sid in list(mainstream) + list(nerd):
                if sid not in registry:
                    errors.append(f"world_vs_nerds {rid}: unresolved source {sid}")
                else:
                    src = registry[sid] or {}
                    spec = str(src.get("specificity") or "")
                    if is_generic_specificity(spec) or sid in GENERIC_HUB_SOURCE_IDS:
                        errors.append(
                            f"world_vs_nerds {rid}: finding cannot use generic source {sid}"
                        )
                    if str(src.get("url_verification_status") or "") == "broken":
                        errors.append(
                            f"world_vs_nerds {rid}: finding cannot use broken source {sid}"
                        )
            if nerd and not any(
                source_has_nerd_evidence_lane(registry.get(sid) or {}) for sid in nerd
            ):
                errors.append(
                    f"world_vs_nerds {rid}: expert side lacks film/analytics/scouting/process lane"
                )
            mainstream_text = str(row.get("mainstream_argued") or "").strip().lower()
            nerd_text = str(row.get("nerd_argued") or "").strip().lower()
            if mainstream_text and nerd_text and mainstream_text == nerd_text:
                errors.append(
                    f"world_vs_nerds {rid}: mainstream and nerd arguments are identical"
                )
            contrast_kind = str(row.get("contrast_kind") or "")
            disagreement = str(row.get("disagreement_type") or "")
            period = str(row.get("comparable_time_period") or "")
            looks_time_shift = any(
                p.search(disagreement) or p.search(period) or p.search(contrast_kind)
                for p in TIME_SHIFT_MARKERS
            ) or (
                "pre-draft" in period.lower() and "hindsight" in period.lower()
            )
            if looks_time_shift and contrast_kind != "time_shift":
                errors.append(
                    f"world_vs_nerds {rid}: time-shift comparison must set contrast_kind=time_shift"
                )
            for field in (
                "comparable_time_period",
                "mainstream_argued",
                "nerd_argued",
                "disagreement_type",
                "hindsight_change",
                "confidence",
                "remaining_gaps",
                "contrast_kind",
            ):
                if not row.get(field):
                    errors.append(f"world_vs_nerds {rid}: finding missing {field}")
    return errors


def _validate_claimish(
    team_id: str,
    oid: str,
    row: Dict[str, Any],
    source_ids: Set[str],
    registry: Dict[str, Dict[str, Any]],
) -> List[str]:
    errors: List[str] = []
    tier = row.get("claim_tier")
    if tier not in CLAIM_TIERS:
        errors.append(f"{team_id}/{oid}: invalid claim_tier={tier!r}")
    text = " ".join(
        str(row.get(k) or "")
        for k in ("description", "claim", "source_said", "characterization")
    )
    if tier == "fact":
        for pat in INVENTED_OUTCOME_FACT_PATTERNS:
            if pat.search(text):
                errors.append(
                    f"{team_id}/{oid}: invented outcome language labeled as fact"
                )
                break
    errors.extend(_validate_sources(team_id, oid, row.get("source_ids") or [], source_ids))
    if (
        tier in {"strong_inference", "editorial_projection", "sourced_characterization"}
        and row.get("counterfactual_candidate")
        and _only_generic_or_outlet(row.get("source_ids") or [], registry)
    ):
        errors.append(
            f"{team_id}/{oid}: counterfactual/characterization supported only by generic/outlet sources"
        )
    return errors


def _validate_sources(
    team_id: str, oid: str, ids: Sequence[Any], known: Set[str]
) -> List[str]:
    errors: List[str] = []
    for sid in ids:
        if str(sid) not in known:
            errors.append(f"{team_id}/{oid}: unresolved source_id {sid}")
    return errors


def _only_generic_or_outlet(
    ids: Sequence[Any], registry: Dict[str, Dict[str, Any]]
) -> bool:
    if not ids:
        return True
    for sid in ids:
        if str(sid) in GENERIC_HUB_SOURCE_IDS:
            continue
        row = registry.get(str(sid)) or {}
        spec = str(row.get("specificity") or "")
        if not is_generic_specificity(spec):
            return False
    return True


def _has_causal_loop(graph: Dict[str, List[str]]) -> bool:
    visiting: Set[str] = set()
    visited: Set[str] = set()

    def dfs(node: str) -> bool:
        if node in visiting:
            return True
        if node in visited:
            return False
        visiting.add(node)
        for nxt in graph.get(node) or []:
            if nxt and dfs(nxt):
                return True
        visiting.remove(node)
        visited.add(node)
        return False

    return any(dfs(n) for n in graph)


def coverage_dimensions_for(doc: Dict[str, Any]) -> Dict[str, Any]:
    """Compute honest multi-dimensional coverage scores for audits."""
    identity = doc.get("identity") or {}
    events = doc.get("timeline_events") or []
    humans = doc.get("human_context") or []
    reactions = doc.get("reactions") or []
    hinges = doc.get("hinges") or []
    seeds = doc.get("story_seeds") or []
    lanes = {r.get("audience_lane") for r in reactions}
    years = {e.get("year") for e in events if e.get("year") is not None}
    authored = doc.get("coverage_dimensions") or {}
    return {
        "schema_completeness": authored.get(
            "schema_completeness",
            "complete"
            if all(
                [
                    identity.get("team_id"),
                    events is not None,
                    humans is not None,
                    hinges is not None,
                    reactions is not None,
                ]
            )
            else "incomplete",
        ),
        "factual_timeline_depth": authored.get(
            "factual_timeline_depth",
            "thin"
            if len(events) < 4
            else ("moderate" if len(years) < 3 else "substantial"),
        ),
        "human_organizational_depth": authored.get(
            "human_organizational_depth",
            "thin" if len(humans) < 2 else ("moderate" if len(humans) < 3 else "substantial"),
        ),
        "reaction_diversity": authored.get(
            "reaction_diversity",
            "thin" if len(lanes) < 2 else ("moderate" if len(lanes) < 3 else "substantial"),
        ),
        "source_specificity": authored.get("source_specificity", "unrated"),
        "causal_hinge_readiness": authored.get(
            "causal_hinge_readiness",
            "thin" if len(hinges) < 1 else ("moderate" if len(hinges) < 2 else "substantial"),
        ),
        "calibration_readiness": authored.get("calibration_readiness", "not_ready"),
        "counts": {
            "timeline_events": len(events),
            "human_context": len(humans),
            "reactions": len(reactions),
            "audience_lanes": len(lanes),
            "hinges": len(hinges),
            "story_seeds": len(seeds),
            "event_years": len(years),
        },
    }


def build_coverage_audit(pack: Dict[str, Any]) -> Dict[str, Any]:
    rows = []
    for team_id, doc in sorted((pack.get("teams") or {}).items()):
        identity = doc.get("identity") or {}
        dims = coverage_dimensions_for(doc)
        rows.append(
            {
                "team_id": team_id,
                "team_name": identity.get("team_name"),
                "research_depth": identity.get("research_depth"),
                "coverage_status": identity.get("coverage_status"),
                "starting_state_confidence": identity.get(
                    "starting_state_confidence", "Low"
                ),
                "timeline_event_count": dims["counts"]["timeline_events"],
                "human_context_count": dims["counts"]["human_context"],
                "reaction_count": dims["counts"]["reactions"],
                "audience_lane_count": dims["counts"]["audience_lanes"],
                "hinge_count": dims["counts"]["hinges"],
                "story_seed_count": dims["counts"]["story_seeds"],
                "coverage_dimensions": {
                    k: dims[k]
                    for k in (
                        "schema_completeness",
                        "factual_timeline_depth",
                        "human_organizational_depth",
                        "reaction_diversity",
                        "source_specificity",
                        "causal_hinge_readiness",
                        "calibration_readiness",
                    )
                },
                "major_gaps": list(
                    doc.get("major_gaps") or identity.get("major_gaps") or []
                ),
            }
        )
    depth_counts: Dict[str, int] = {}
    for r in rows:
        depth_counts[str(r["research_depth"])] = depth_counts.get(
            str(r["research_depth"]), 0
        ) + 1
    return {
        "model_version": "team_intelligence_coverage_audit_v1_1",
        "description": (
            "Builder-owned coverage audit for Team Intelligence Pack v1.1. "
            "Distinguishes schema completeness from research depth. "
            "Regenerate with tools/build_team_intelligence_audit.py."
        ),
        "team_count": len(rows),
        "depth_counts": depth_counts,
        "priority_a_round1_deep_count": sum(
            1 for r in rows if r["research_depth"] == "deep"
        ),
        "scaffold_count": sum(1 for r in rows if r["research_depth"] == "scaffold"),
        "skeleton_count": sum(1 for r in rows if r["research_depth"] == "skeleton"),
        "totals": {
            "timeline_events": sum(r["timeline_event_count"] for r in rows),
            "human_context": sum(r["human_context_count"] for r in rows),
            "reactions": sum(r["reaction_count"] for r in rows),
            "hinges": sum(r["hinge_count"] for r in rows),
            "story_seeds": sum(r["story_seed_count"] for r in rows),
        },
        "teams": rows,
    }


def assert_no_network_dependency(pack: Dict[str, Any]) -> List[str]:
    errors: List[str] = []
    blob = json.dumps(pack.get("teams") or {}, ensure_ascii=False)
    if "api_key" in blob.lower():
        errors.append("pack appears to embed api_key material")
    for team_id, doc in (pack.get("teams") or {}).items():
        if doc.get("runtime_fetch") or doc.get("live_api"):
            errors.append(f"{team_id}: runtime_fetch/live_api flag forbidden")
    return errors


HISTORICAL_TOP3_SLOTS = (
    {
        "pick_number": 1,
        "drafting_team_id": "minnesota-timberwolves",
        "drafting_team_name": "Minnesota",
        "historical_player_id": "anthony-edwards",
        "historical_player_token": "edwards",
    },
    {
        "pick_number": 2,
        "drafting_team_id": "golden-state-warriors",
        "drafting_team_name": "Golden State",
        "historical_player_id": "james-wiseman",
        "historical_player_token": "wiseman",
    },
    {
        "pick_number": 3,
        "drafting_team_id": "charlotte-hornets",
        "drafting_team_name": "Charlotte",
        "historical_player_id": "lamelo-ball",
        "historical_player_token": "ball",
    },
)

PLAYER_TOKEN_TO_ID = {
    "haliburton": "tyrese-haliburton",
    "wiseman": "james-wiseman",
    "ball": "lamelo-ball",
    "lamelo": "lamelo-ball",
    "edwards": "anthony-edwards",
    "ant": "anthony-edwards",
    "bane": "desmond-bane",
    "maxey": "tyrese-maxey",
    "okongwu": "onyeka-okongwu",
    "vassell": "devin-vassell",
    "avdija": "deni-avdija",
    "deni": "deni-avdija",
}


def _board_player_tokens(board_line: str) -> Set[str]:
    parts = re.split(r"[/,]| and ", board_line.lower())
    tokens: Set[str] = set()
    for part in parts:
        cleaned = re.sub(r"[^a-z\s-]", " ", part).strip()
        if not cleaned:
            continue
        words = [w for w in cleaned.replace("-", " ").split() if w]
        if words:
            tokens.add(words[-1])
            tokens.add(" ".join(words))
    return tokens


def parse_calibration_board_tables(text: str) -> List[Dict[str, Any]]:
    """Parse markdown board tables into semantic pick mappings."""
    scenarios: List[Dict[str, Any]] = []
    parts = re.split(r"(?=^### Scenario\b)", text, flags=re.M)
    for part in parts:
        m = re.match(r"^### Scenario\s+(\d+)\b[^\n]*", part, re.M)
        if not m:
            continue
        scenario_num = int(m.group(1))
        # Prefer explicit markdown tables with Changed/Unchanged column.
        rows = re.findall(
            r"^\|\s*(\d+)\s*\|\s*([^|]+)\|\s*([^|]+)\|\s*([^|]+)\|\s*([^|]+)\|",
            part,
            re.M,
        )
        picks: List[Dict[str, Any]] = []
        for pick_s, team, alt, hist, changed_cell in rows:
            pick_number = int(pick_s)
            alt_tok = re.sub(r"[^a-z]", "", alt.lower())
            hist_tok = re.sub(r"[^a-z]", "", hist.lower())
            # Normalize common names
            for key in list(PLAYER_TOKEN_TO_ID):
                if key in alt_tok:
                    alt_tok = key
                    break
            for key in list(PLAYER_TOKEN_TO_ID):
                if key in hist_tok:
                    hist_tok = key
                    break
            changed = "changed" in changed_cell.lower() and "unchanged" not in changed_cell.lower()
            if "unchanged" in changed_cell.lower():
                changed = False
            picks.append(
                {
                    "pick_number": pick_number,
                    "drafting_team": team.strip(),
                    "alternate_token": alt_tok,
                    "historical_token": hist_tok,
                    "alternate_player_id": PLAYER_TOKEN_TO_ID.get(alt_tok),
                    "historical_player_id": PLAYER_TOKEN_TO_ID.get(hist_tok),
                    "changed": changed,
                }
            )
        scenarios.append({"scenario_number": scenario_num, "picks": picks, "section": part})
    return scenarios


def validate_board_semantics(scenarios: Sequence[Dict[str, Any]]) -> List[str]:
    """Semantic board checks — not phrase searches for 'unchanged slot'."""
    errors: List[str] = []
    for sc in scenarios:
        num = sc.get("scenario_number")
        picks = list(sc.get("picks") or [])
        if len(picks) != 3:
            errors.append(f"scenario {num}: expected 3 mapped picks, found {len(picks)}")
            continue
        by_pick = {int(p["pick_number"]): p for p in picks}
        for slot in HISTORICAL_TOP3_SLOTS:
            p = by_pick.get(int(slot["pick_number"]))
            if not p:
                errors.append(f"scenario {num}: missing pick {slot['pick_number']}")
                continue
            # Fixed draft-order team check (name contains team label).
            team_l = str(p.get("drafting_team") or "").lower()
            expect = str(slot["drafting_team_name"]).lower()
            if expect not in team_l and slot["drafting_team_id"].split("-")[0] not in team_l:
                errors.append(
                    f"scenario {num} pick {slot['pick_number']}: drafting team "
                    f"{p.get('drafting_team')!r} does not match fixed order {expect}"
                )
            hist_id = p.get("historical_player_id")
            if hist_id and hist_id != slot["historical_player_id"]:
                errors.append(
                    f"scenario {num} pick {slot['pick_number']}: historical selection "
                    f"mismatch {hist_id} != {slot['historical_player_id']}"
                )
            alt_id = p.get("alternate_player_id")
            changed = bool(p.get("changed"))
            if alt_id and hist_id:
                actually_changed = alt_id != hist_id
                if actually_changed != changed:
                    errors.append(
                        f"scenario {num} pick {slot['pick_number']}: changed={changed} "
                        f"but alternate {alt_id} vs historical {hist_id}"
                    )
        section = str(sc.get("section") or "")
        # Gold A combo check uses alternate selections only.
        alt_ids = {
            str(p.get("alternate_player_id") or "")
            for p in picks
            if p.get("alternate_player_id")
        }
        if {"tyrese-haliburton", "tyrese-maxey", "desmond-bane"}.issubset(alt_ids):
            errors.append(f"scenario {num}: recreates locked Gold A player combination")
        _ = section  # section retained for future option-level audits
    return errors


def false_loss_claims_for_board(
    picks: Sequence[Dict[str, Any]], option_texts: Sequence[str]
) -> List[str]:
    """Detect options claiming a team loses a player it still selects."""
    errors: List[str] = []
    for p in picks:
        if p.get("changed"):
            continue
        alt = str(p.get("alternate_token") or p.get("alternate_player_id") or "")
        team = str(p.get("drafting_team") or "")
        if not alt:
            continue
        team_key = team.split()[0] if team else ""
        for text in option_texts:
            if re.search(
                rf"{re.escape(team_key)}.{{0,100}}never.{{0,60}}{re.escape(alt)}|"
                rf"{re.escape(alt)}.{{0,80}}(?:never|loses|leaves|erased).{{0,60}}{re.escape(team_key)}|"
                rf"{re.escape(team_key)}.{{0,40}}loses.{{0,40}}{re.escape(alt)}",
                text,
                re.I | re.S,
            ):
                errors.append(
                    f"unchanged {alt} on {team} cannot be framed as an alternate-timeline loss: {text[:80]}"
                )
    return errors


def validate_calibration_packet(packet_path: Path) -> List[str]:
    """Validate Keegan-facing calibration packet structure and board semantics."""
    errors: List[str] = []
    if not packet_path.exists():
        return [f"missing calibration packet: {packet_path}"]
    text = packet_path.read_text(encoding="utf-8")
    scenarios = parse_calibration_board_tables(text)
    if len(scenarios) < 7 or len(scenarios) > 9:
        errors.append(f"expected 7-9 scenarios with board tables, found {len(scenarios)}")
    errors.extend(validate_board_semantics(scenarios))
    for sc in scenarios:
        options = re.findall(r"^\*\*[A-D]\.\*\*\s*(.+)$", str(sc.get("section") or ""), re.M)
        false_claims = false_loss_claims_for_board(sc.get("picks") or [], options)
        if not false_claims:
            continue
        labeled_invalid = re.search(
            r"invalid as|qualitative.?only|qualitative guidance|not a ranking fixture",
            str(sc.get("section") or ""),
            re.I,
        )
        if labeled_invalid:
            continue
        for claim in false_claims:
            errors.append(f"scenario {sc.get('scenario_number')}: {claim}")
    # Legacy bare **Board:** lists are forbidden going forward.
    bare = re.findall(r"\*\*Board:\*\*\s*(.+)", text)
    if bare:
        errors.append(
            "bare **Board:** player lists are forbidden; use pick/team/alternate/historical tables"
        )
    for pat in TRAP_MARKERS:
        if pat.search(text):
            errors.append(f"calibration packet contains trap/doctrine marker: {pat.pattern}")
    for bad in (
        r"\bfalse instinct\b",
        r"\bexpected rejection\b",
        r"\bdoctrine failure\b",
        r"\bknowingly disposable\b",
    ):
        if re.search(bad, text, re.I):
            errors.append(f"calibration packet contains disposable-option marker: {bad}")
    if re.search(r"\bguarantees?\b.+\bfinals\b", text, re.I):
        errors.append("calibration packet invents guaranteed Finals outcomes")
    if re.search(r"\bre-?test(?:ing)?\b.{0,40}\bgold\s*a\b|\bgold\s*a\b.{0,40}\bre-?test", text, re.I):
        errors.append("calibration packet should not re-test locked Gold A")
    elif re.search(r"\bgold\s*a\b", text, re.I) and not re.search(
        r"\bgold\s*a\b.{0,40}\b(?:remains )?locked\b|\b(?:remains )?locked\b.{0,40}\bgold\s*a\b",
        text,
        re.I,
    ):
        errors.append("calibration packet should not re-test locked Gold A")
    if re.search(
        r"\bLeBron never joins Philadelphia\b.*\bHero\b|\bHero\b.*\bLeBron never joins",
        text,
        re.I | re.S,
    ):
        errors.append("calibration packet appears to re-test the locked LeBron-destination hero")
    maxey_org = re.search(
        r"Maxey.{0,220}(?:organizational|foundation|Philadelphia|Philly).{0,220}",
        text,
        re.I | re.S,
    )
    if maxey_org and not re.search(r"LeBron|2026", maxey_org.group(0), re.I):
        if not re.search(r"Maxey[\s\S]{0,400}(?:LeBron|2026)|(?:LeBron|2026)[\s\S]{0,400}Maxey", text, re.I):
            errors.append(
                "Maxey organizational calibration copy omits the established 2026 LeBron endpoint"
            )
    if "implementer-only" in text.lower() or "diagnostic key" in text.lower():
        errors.append("Keegan packet must not include implementer diagnostic key")
    # Answers must not remain in the question packet.
    if re.search(r"^Scenario #\d+\s*:", text, re.M):
        errors.append("Keegan answers must not remain in the question-only calibration packet")
    return errors


def load_normalized_calibration(repo_root: Optional[Path] = None) -> Dict[str, Any]:
    root = repo_root or Path(__file__).resolve().parents[2]
    path = (
        root
        / "data"
        / "teams"
        / "intelligence"
        / "calibration"
        / "normalized-results-v1.1.1.json"
    )
    return _read_json(path)


def validate_normalized_calibration(doc: Dict[str, Any]) -> List[str]:
    errors: List[str] = []
    for row in doc.get("scenarios") or []:
        sid = row.get("scenario_id")
        status = row.get("status")
        board = list(row.get("board") or [])
        if len(board) != 3:
            errors.append(f"{sid}: expected 3 board rows")
            continue
        # Fixed draft-order team ids.
        for slot, pick in zip(HISTORICAL_TOP3_SLOTS, sorted(board, key=lambda p: int(p["pick_number"]))):
            if int(pick.get("pick_number") or 0) != int(slot["pick_number"]):
                errors.append(f"{sid}: pick order mismatch at {slot['pick_number']}")
            if pick.get("drafting_team_id") != slot["drafting_team_id"]:
                errors.append(
                    f"{sid} pick {slot['pick_number']}: drafting_team_id "
                    f"{pick.get('drafting_team_id')} != {slot['drafting_team_id']}"
                )
            if pick.get("historical_player_id") != slot["historical_player_id"]:
                errors.append(
                    f"{sid} pick {slot['pick_number']}: historical_player_id mismatch"
                )
            alt = pick.get("alternate_player_id")
            hist = pick.get("historical_player_id")
            changed = bool(pick.get("changed"))
            if alt and hist and (alt != hist) != changed:
                errors.append(
                    f"{sid} pick {slot['pick_number']}: changed={changed} but "
                    f"alt={alt} hist={hist}"
                )
        if status == "invalid_prompt_qualitative_only":
            if row.get("fixture_eligible"):
                errors.append(f"{sid}: invalid scenario cannot be fixture_eligible")
            if row.get("ranking") is not None:
                errors.append(f"{sid}: invalid scenario cannot carry engine ranking fixture")
            if not row.get("qualitative_doctrine"):
                errors.append(f"{sid}: invalid scenario missing qualitative_doctrine")
            if row.get("package_architecture"):
                errors.append(f"{sid}: invalid scenario cannot set package_architecture")
        elif status in {"valid", "valid_research_gated"}:
            if row.get("fixture_eligible") and row.get("ranking") is None and not row.get(
                "hero_option"
            ):
                errors.append(f"{sid}: valid fixture needs ranking or hero_option")
            if not row.get("package_architecture"):
                errors.append(f"{sid}: valid scenario missing package_architecture")
        else:
            errors.append(f"{sid}: unknown status {status!r}")
    return errors


def _audit_verified_date_from_sources(rows: Sequence[Dict[str, Any]]) -> str:
    """Derive audit verified_date from recorded source verification dates."""
    dates: List[str] = []
    for row in rows:
        value = str(row.get("url_verified_date") or "").strip()
        if value:
            dates.append(value)
    if not dates:
        raise ValueError("no url_verified_date values available to build source audit")
    # Lexicographic max is correct for ISO YYYY-MM-DD.
    return max(dates)


def build_source_audit(source_status: Dict[str, Any]) -> Dict[str, Any]:
    """Builder-owned offline source-verification audit (no live network)."""
    rows = []
    counts: Dict[str, int] = {k: 0 for k in sorted(URL_VERIFICATION_STATUSES)}
    replaced = []
    for row in source_status.get("intelligence_sources") or []:
        if not isinstance(row, dict) or not row.get("id"):
            continue
        status = str(row.get("url_verification_status") or "unverified")
        counts[status] = counts.get(status, 0) + 1
        entry = {
            "id": row.get("id"),
            "name": row.get("name"),
            "url": row.get("url"),
            "url_verification_status": status,
            "url_verified_date": row.get("url_verified_date"),
            "url_verification_method": row.get("url_verification_method"),
            "canonical_url": row.get("canonical_url"),
            "previous_url": row.get("previous_url"),
            "url_verification_note": row.get("url_verification_note") or "",
            "may_support_lead": bool(row.get("may_support_lead")),
            "audience_lane": row.get("audience_lane"),
            "specificity": row.get("specificity"),
        }
        rows.append(entry)
        if row.get("previous_url") or (
            row.get("canonical_url") and row.get("canonical_url") != row.get("url")
        ):
            replaced.append(
                {
                    "id": row.get("id"),
                    "previous_url": row.get("previous_url"),
                    "url": row.get("url"),
                    "canonical_url": row.get("canonical_url") or row.get("url"),
                }
            )
    exact_verified = (
        counts.get("verified_resolves", 0)
        + counts.get("verified_via_search", 0)
        + counts.get("verified_paywalled", 0)
        + counts.get("blocked_by_automation", 0)
    )
    return {
        "model_version": "team_intelligence_source_audit_v1_1_1",
        "description": (
            "Builder-owned offline audit of Team Intelligence exact-article URL verification. "
            "Quality gate checks freshness/consistency of this artifact; it does not fetch URLs. "
            "Regenerate with tools/build_team_intelligence_source_audit.py."
        ),
        "verified_date": _audit_verified_date_from_sources(rows),
        "intelligence_source_count": len(rows),
        "unique_url_count": len({str(r.get("url") or "") for r in rows}),
        "counts_by_status": counts,
        "exact_verified_source_count": exact_verified,
        "totals": {
            "verified_resolves": counts.get("verified_resolves", 0),
            "verified_via_search": counts.get("verified_via_search", 0),
            "verified_paywalled": counts.get("verified_paywalled", 0),
            "blocked_by_automation": counts.get("blocked_by_automation", 0),
            "broken": counts.get("broken", 0),
            "unverified": counts.get("unverified", 0),
        },
        "replaced_or_removed_urls": replaced,
        "sources": rows,
    }


def validate_source_audit(
    audit: Dict[str, Any],
    source_status: Dict[str, Any],
    *,
    today: Optional[str] = None,
) -> List[str]:
    """Validate checked-in source audit against registry (offline).

    `today` defaults to the actual local date. Inject an ISO date in tests for
    deterministic freshness checks.
    """
    from datetime import date, datetime

    errors: List[str] = []
    expected = build_source_audit(source_status)
    if audit.get("model_version") != expected["model_version"]:
        errors.append("source audit model_version mismatch")
    if audit.get("counts_by_status") != expected["counts_by_status"]:
        errors.append("source audit counts_by_status stale vs registry")
    if audit.get("intelligence_source_count") != expected["intelligence_source_count"]:
        errors.append("source audit intelligence_source_count stale vs registry")
    if audit.get("verified_date") != expected["verified_date"]:
        errors.append("source audit verified_date stale vs registry source verification dates")
    # Compare source id/status/url/verified_date tuples for consistency.
    got = {
        (
            r.get("id"),
            r.get("url"),
            r.get("url_verification_status"),
            r.get("url_verified_date"),
        )
        for r in (audit.get("sources") or [])
    }
    want = {
        (
            r.get("id"),
            r.get("url"),
            r.get("url_verification_status"),
            r.get("url_verified_date"),
        )
        for r in expected["sources"]
    }
    if got != want:
        errors.append("source audit source rows stale vs registry")
    verified_date = str(audit.get("verified_date") or "")
    try:
        vday = datetime.strptime(verified_date, "%Y-%m-%d").date()
    except ValueError:
        errors.append(f"source audit verified_date invalid: {verified_date!r}")
        return errors
    ref = date.fromisoformat(today) if today else date.today()
    age = (ref - vday).days
    if age < 0:
        errors.append(
            f"source audit verified_date is in the future: verified_date={verified_date} "
            f"today={ref.isoformat()} age_days={age}"
        )
    elif age > SOURCE_AUDIT_MAX_AGE_DAYS:
        errors.append(
            f"source audit stale: verified_date={verified_date} age_days={age} "
            f"max={SOURCE_AUDIT_MAX_AGE_DAYS}"
        )
    if expected["totals"].get("broken", 0):
        # Broken rows must not be lead-supporting in registry (caught elsewhere),
        # but audit should surface them explicitly.
        broken_ids = [
            r.get("id")
            for r in expected["sources"]
            if r.get("url_verification_status") == "broken"
        ]
        if broken_ids and not any(
            r.get("id") in broken_ids for r in (audit.get("sources") or [])
        ):
            errors.append("source audit missing broken source rows")
    return errors
