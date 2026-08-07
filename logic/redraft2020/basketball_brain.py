"""
Basketball Brain v1 — deterministic fit / role / runway explanations.

Combines static player archetypes + team environments with existing fit/impact
fields. No LLM. No new win-delta math. Explanation only.
"""

from __future__ import annotations

from typing import Any, Dict, List, Optional, Sequence, Tuple

from . import knowledge
from .data_pack import DataPack

BRAIN_MODEL_ID = "basketball_brain_v1"
TRUST_LABEL = "Internal model assumption"
PLAYOFF_SCALABILITY = frozenset({"high", "medium", "low"})
VETERAN_PRESSURE = frozenset({"high", "medium", "low"})
TRANSLATION_RISK_LEVELS = ("Low", "Medium", "High")
MAX_REASONS = 4
MAX_EXPLANATIONS = 3

# Compact shared vocabulary (also declared in the JSON packs).
ROLE_VOCAB = frozenset(
    {
        "lead creator",
        "secondary creator",
        "advantage passer",
        "spot-up spacer",
        "rim runner",
        "switch wing",
        "point-of-attack defender",
        "rim protector",
        "connector",
        "movement shooter",
        "transition organizer",
        "vertical spacer",
        "low-usage finisher",
    }
)
NEED_VOCAB = frozenset(
    {
        "on-ball creation",
        "secondary creation",
        "spacing",
        "frontcourt defense",
        "wing defense",
        "rim pressure",
        "immediate rotation value",
        "franchise initiator",
        "bench scoring",
        "switch size",
    }
)

# Map team need language → player role / trait cues for matching.
# Keep cues narrow — broad traits like bare "size" create false frontcourt hits.
NEED_TO_CUES = {
    "on-ball creation": {"lead creator", "secondary creator", "shot creation", "handle"},
    "secondary creation": {
        "secondary creator",
        "advantage passer",
        "shot creation",
        "quick decisions",
    },
    "spacing": {
        "spot-up spacer",
        "movement shooter",
        "spot-up shooting",
        "movement shooting",
    },
    "frontcourt defense": {"rim protector", "rim protection"},
    "wing defense": {
        "switch wing",
        "point-of-attack defender",
        "switchability",
        "point-of-attack defense",
    },
    "rim pressure": {"rim runner", "rim pressure", "vertical spacer"},
    "immediate rotation value": {"immediate-contributor", "low-mistake decisions"},
    "franchise initiator": {
        "lead creator",
        "advantage passer",
        "passing vision",
        "transition organizer",
    },
    "bench scoring": {"shot creation", "spot-up shooting", "burst", "movement shooting"},
    "switch size": {"switch wing", "switchability"},
}


def player_archetype(pack: DataPack, player_id: str) -> Dict[str, Any]:
    row = pack.player_archetypes.get(player_id)
    if row:
        return row
    curated = pack.curated_players.get(player_id) or {}
    tags = list(curated.get("archetype_tags") or [])[:2]
    label = tags[0].replace("-", " ") if tags else "developmental prospect"
    return {
        "player_id": player_id,
        "archetype_label": label,
        "primary_roles": tags[:2] or ["connector"],
        "secondary_roles": [],
        "offensive_traits": [],
        "defensive_traits": [],
        "context_needs": [],
        "development_runway": "standard developmental runway",
        "risk_flags": [],
        "playoff_scalability": "medium",
        "translation_note": "",
        "verified": False,
        "input_kind": "internal_model_assumption",
        "fallback": True,
    }


def team_environment(pack: DataPack, team_id: str) -> Dict[str, Any]:
    row = pack.team_environments.get(team_id)
    if row:
        return row
    team = pack.top3_teams.get(team_id) or {}
    return {
        "team_id": team_id,
        "team_name": team.get("team_name") or pack.team_name_for(team_id),
        "timeline_state_2020": "unmodeled franchise context",
        "primary_needs": [],
        "secondary_needs": [],
        "usage_environment": team.get("development_environment")
        or "standard NBA development runway",
        "spacing_context": "",
        "defensive_context": "",
        "development_runway": team.get("development_environment")
        or "standard developmental runway",
        "veteran_pressure": "medium",
        "role_conflict_risks": [],
        "role_unlocks": [],
        "verified": False,
        "input_kind": "internal_model_assumption",
        "fallback": True,
    }


def build_basketball_brain_section(
    diff: Dict[str, Any],
    pack: DataPack,
    report_confidence: str = "Medium",
) -> Dict[str, Any]:
    """
    Build the report-level Basketball Brain block.

    One explanation per changed Top 3 pick (max 3). Baseline → empty list.
    """
    conf = report_confidence if report_confidence in {"Medium", "Low"} else "Low"
    what = (diff.get("what_changed") or {}) if diff.get("ok") else {}
    changed = [row for row in (what.get("changes") or []) if row.get("changed")]
    explanations: List[Dict[str, Any]] = []
    for row in changed[:MAX_EXPLANATIONS]:
        explanations.append(
            explain_pick_swap(
                pack,
                team_id=row["team_id"],
                pick_number=int(row["pick_number"]),
                alt_player_id=row["alt_player_id"],
                real_player_id=row["real_player_id"],
                report_confidence=conf,
            )
        )
    return {
        "model": BRAIN_MODEL_ID,
        "explanations": explanations,
        "note": (
            "Basketball Brain is a deterministic explanation layer over static "
            "archetypes and team environments. It is not a player simulator, "
            "projection engine, or proof of outcomes."
        ),
        "trust_label": TRUST_LABEL,
    }


def explain_pick_swap(
    pack: DataPack,
    *,
    team_id: str,
    pick_number: int,
    alt_player_id: str,
    real_player_id: str,
    report_confidence: str = "Medium",
) -> Dict[str, Any]:
    """Deterministic fit explanation for one Top 3 swap."""
    alt = player_archetype(pack, alt_player_id)
    real = player_archetype(pack, real_player_id)
    env = team_environment(pack, team_id)
    team_name = env.get("team_name") or pack.team_name_for(team_id)
    alt_name = pack.player_name(alt_player_id)
    real_name = pack.player_name(real_player_id)

    fit_alt = knowledge.fit_score(pack, alt_player_id, team_id)
    fit_real = knowledge.fit_score(pack, real_player_id, team_id)
    swing = knowledge.largest_skill_swing(pack, alt_player_id, real_player_id)
    alt_fit_tags = knowledge.player_fit_tags(pack, alt_player_id)

    role_gain = _role_gain_line(alt)
    role_loss = _role_loss_line(real)
    runway_note = _runway_note(alt, env, alt_name)
    risk_level, risk_note = _translation_risk(
        pack, alt, env, alt_player_id, alt_fit_tags
    )
    reasons = _basketball_reasons(alt, real, env, fit_alt, swing, alt_fit_tags)
    fit_summary = _fit_summary(
        team_name=team_name,
        alt=alt,
        real=real,
        alt_name=alt_name,
        real_name=real_name,
        fit_alt=fit_alt,
        fit_real=fit_real,
        env=env,
        alt_fit_tags=alt_fit_tags,
    )

    # Explanation confidence never exceeds the parent report band.
    conf = report_confidence if report_confidence in {"Medium", "Low"} else "Low"
    if risk_level == "High" and conf == "Medium":
        conf = "Low"

    return {
        "team_id": team_id,
        "team_name": team_name,
        "pick_number": int(pick_number),
        "alt_player_id": alt_player_id,
        "real_player_id": real_player_id,
        "alt_archetype_label": alt.get("archetype_label") or "",
        "real_archetype_label": real.get("archetype_label") or "",
        "fit_summary": fit_summary,
        "role_gain": role_gain,
        "role_loss": role_loss,
        "runway_note": runway_note,
        "translation_risk": f"{risk_level}: {risk_note}",
        "translation_risk_level": risk_level,
        "basketball_reasons": reasons,
        "confidence": conf,
        "trust_label": TRUST_LABEL,
    }


def attach_brain_to_impact_cards(
    impact_cards: Sequence[Dict[str, Any]],
    brain: Dict[str, Any],
) -> List[Dict[str, Any]]:
    """Copy matching explanations onto standings impact cards (by team_id)."""
    by_team = {
        row["team_id"]: row
        for row in (brain.get("explanations") or [])
        if row.get("team_id")
    }
    out: List[Dict[str, Any]] = []
    for card in impact_cards:
        merged = dict(card)
        expl = by_team.get(card.get("team_id") or "")
        if expl:
            merged["basketball_brain"] = {
                "fit_summary": expl.get("fit_summary"),
                "role_gain": expl.get("role_gain"),
                "role_loss": expl.get("role_loss"),
                "runway_note": expl.get("runway_note"),
                "translation_risk": expl.get("translation_risk"),
                "basketball_reasons": list(expl.get("basketball_reasons") or []),
                "trust_label": TRUST_LABEL,
            }
        out.append(merged)
    return out


def _join_phrases(items: Sequence[str], limit: int = 3) -> str:
    clean = [str(x).strip() for x in items if x and str(x).strip()]
    clean = clean[:limit]
    if not clean:
        return ""
    if len(clean) == 1:
        return clean[0]
    if len(clean) == 2:
        return f"{clean[0]} and {clean[1]}"
    return f"{', '.join(clean[:-1])}, and {clean[-1]}"


def _role_gain_line(alt: Dict[str, Any]) -> str:
    roles = list(alt.get("primary_roles") or [])[:2]
    traits = list(alt.get("offensive_traits") or [])[:3]
    bits = roles + [t for t in traits if t not in roles]
    phrase = _join_phrases(bits, limit=3)
    label = alt.get("archetype_label") or "alternate profile"
    if phrase:
        return f"Adds {phrase} ({label})."
    return f"Adds a {label} profile."


def _role_loss_line(real: Dict[str, Any]) -> str:
    roles = list(real.get("primary_roles") or [])[:2]
    phrase = _join_phrases(roles, limit=2)
    label = real.get("archetype_label") or "original profile"
    if phrase:
        return f"Removes the original {label} bet ({phrase})."
    return f"Removes the original {label} bet."


def _runway_note(alt: Dict[str, Any], env: Dict[str, Any], alt_name: str) -> str:
    pressure = (env.get("veteran_pressure") or "medium").lower()
    env_runway = (env.get("development_runway") or "").rstrip(".")
    alt_runway = (alt.get("development_runway") or "").rstrip(".")
    unlocks = _join_phrases(env.get("role_unlocks") or [], limit=2)
    conflicts = _join_phrases(env.get("role_conflict_risks") or [], limit=2)

    if pressure == "high":
        base = (
            f"Veteran pressure is high, so {alt_name}'s runway is narrower for raw "
            f"experimentation"
        )
        if env_runway:
            base += f" — {env_runway[0].lower() + env_runway[1:]}"
        if conflicts:
            base += f". Watch for {conflicts}"
        return base[:220] + ("." if not base.endswith(".") else "")

    if pressure == "low":
        base = f"{alt_name} gets a more open development runway here"
        if alt_runway:
            base += f"; {alt_runway[0].lower() + alt_runway[1:]}"
        if unlocks:
            base += f". Unlocks: {unlocks}"
        return base[:220] + ("." if not base.endswith(".") else "")

    base = f"Development setting is mixed for {alt_name}"
    if env_runway:
        base += f" — {env_runway[0].lower() + env_runway[1:]}"
    elif alt_runway:
        base += f" — {alt_runway[0].lower() + alt_runway[1:]}"
    return base[:220] + ("." if not base.endswith(".") else "")


def _player_cues(arch: Dict[str, Any]) -> set:
    cues = set()
    for key in (
        "primary_roles",
        "secondary_roles",
        "offensive_traits",
        "defensive_traits",
        "context_needs",
    ):
        for item in arch.get(key) or []:
            cues.add(str(item).lower())
    return cues


def _needs_covered(
    arch: Dict[str, Any],
    needs: Sequence[str],
    fit_tags: Optional[Sequence[str]] = None,
) -> List[str]:
    cues = _player_cues(arch)
    for tag in fit_tags or []:
        cues.add(str(tag).lower().replace("_", "-"))
        cues.add(str(tag).lower().replace("-", " "))
    covered = []
    for need in needs:
        need_l = str(need).lower()
        mapped = {c.lower() for c in NEED_TO_CUES.get(need_l, set())}
        if cues & mapped or need_l in cues:
            covered.append(need)
    return covered


def _translation_risk(
    pack: DataPack,
    alt: Dict[str, Any],
    env: Dict[str, Any],
    alt_player_id: str,
    alt_fit_tags: Optional[Sequence[str]] = None,
) -> Tuple[str, str]:
    primary_needs = list(env.get("primary_needs") or [])
    covered = _needs_covered(alt, primary_needs, alt_fit_tags)
    coverage = len(covered) / max(1, len(primary_needs)) if primary_needs else 0.5
    pressure = (env.get("veteran_pressure") or "medium").lower()
    scalability = (alt.get("playoff_scalability") or "medium").lower()
    conflicts = list(env.get("role_conflict_risks") or [])
    context_needs = {str(x).lower() for x in (alt.get("context_needs") or [])}

    # Real-world path context (displacement) for translation honesty.
    disp = pack.displacement.get(alt_player_id) or {}
    real_dest = disp.get("eventual_team_id") or disp.get("original_team_id")
    dest_env = team_environment(pack, real_dest) if real_dest else None
    path_shift = False
    if dest_env and not dest_env.get("fallback"):
        if (dest_env.get("veteran_pressure") or "") != pressure:
            path_shift = True
        if (dest_env.get("timeline_state_2020") or "") != (
            env.get("timeline_state_2020") or ""
        ):
            path_shift = True

    score = 0
    if coverage < 0.34:
        score += 2
    elif coverage < 0.67:
        score += 1
    if pressure == "high" and (
        "on-ball reps" in context_needs or "usage" in context_needs
    ):
        score += 1
    if pressure == "high" and scalability == "low":
        score += 1
    if conflicts and coverage < 0.67:
        score += 1
    if path_shift:
        score += 1

    if score >= 3:
        level = "High"
    elif score >= 1:
        level = "Medium"
    else:
        level = "Low"

    if level == "Low":
        note = (
            "the skill set looks portable into this environment within this model"
        )
    elif path_shift:
        note = (
            "the skill set is portable, but the role would not perfectly match "
            "his real-world development runway"
        )
    elif coverage < 0.34:
        note = (
            "this environment's primary needs only partially overlap his best roles"
        )
    else:
        note = (
            "fit is plausible, with real questions about role, runway, or pressure"
        )
    return level, note


def _basketball_reasons(
    alt: Dict[str, Any],
    real: Dict[str, Any],
    env: Dict[str, Any],
    fit_alt: Dict[str, Any],
    swing: Dict[str, Any],
    alt_fit_tags: Optional[Sequence[str]] = None,
) -> List[str]:
    reasons: List[str] = []
    axis = swing.get("axis")
    if axis and int(swing.get("delta") or 0) != 0:
        reasons.append(str(axis))
    for want in (fit_alt.get("matched_wants") or [])[:2]:
        label = str(want).replace("-", " ")
        if label not in reasons:
            reasons.append(label)
    covered = _needs_covered(alt, env.get("primary_needs") or [], alt_fit_tags)
    for need in covered[:2]:
        if need not in reasons:
            reasons.append(need)
    if env.get("development_runway"):
        reasons.append("development runway")
    # Role contrast cue
    alt_roles = set(alt.get("primary_roles") or [])
    real_roles = set(real.get("primary_roles") or [])
    if alt_roles - real_roles and "role change" not in reasons:
        reasons.append("role change")
    # De-dupe preserve order
    out: List[str] = []
    for r in reasons:
        if r and r not in out:
            out.append(r)
        if len(out) >= MAX_REASONS:
            break
    return out or ["franchise identity"]


def _fit_summary(
    *,
    team_name: str,
    alt: Dict[str, Any],
    real: Dict[str, Any],
    alt_name: str,
    real_name: str,
    fit_alt: Dict[str, Any],
    fit_real: Dict[str, Any],
    env: Dict[str, Any],
    alt_fit_tags: Optional[Sequence[str]] = None,
) -> str:
    alt_label = alt.get("archetype_label") or alt_name
    real_label = real.get("archetype_label") or real_name
    bonus = int(fit_alt.get("bonus") or 0) - int(fit_real.get("bonus") or 0)
    covered = _needs_covered(alt, env.get("primary_needs") or [], alt_fit_tags)
    short_team = team_name.replace("Golden State Warriors", "Golden State")
    short_team = short_team.replace("Minnesota Timberwolves", "Minnesota")
    short_team = short_team.replace("Charlotte Hornets", "Charlotte")

    if covered:
        need_bit = _join_phrases(covered[:2], limit=2)
        if bonus >= 0:
            return (
                f"{short_team} trades a {real_label} profile for a {alt_label} who "
                f"better answers {need_bit}."
            )[:180]
        return (
            f"{short_team} trades a {real_label} for a {alt_label}, gaining "
            f"{need_bit} while accepting a less clean overall need match."
        )[:180]
    if bonus < 0:
        return (
            f"{short_team} swaps a {real_label} for a {alt_label}, accepting a "
            f"less clean match to listed 2020 needs inside this model."
        )[:180]
    return (
        f"{short_team} trades {real_label} upside for {alt_label} traits — a "
        f"role and runway rewrite more than a pure need clone."
    )[:180]


def brain_status(pack: DataPack) -> Dict[str, Any]:
    return {
        "model": BRAIN_MODEL_ID,
        "archetype_rows": len(pack.player_archetypes),
        "environment_rows": len(pack.team_environments),
        "top3_environments_present": all(
            tid in pack.team_environments
            for tid in (
                "minnesota-timberwolves",
                "golden-state-warriors",
                "charlotte-hornets",
            )
        ),
        "all_brain_inputs_unverified": True,
    }
