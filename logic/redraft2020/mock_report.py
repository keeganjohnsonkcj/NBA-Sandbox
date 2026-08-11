"""Deterministic mock TimelineReport builder using enriched static pack context."""

from __future__ import annotations

import json
from typing import Any, Dict, List, Optional, Tuple

from . import knowledge
from .basketball_brain import (
    attach_brain_to_impact_cards,
    build_basketball_brain_section,
)
from .data_pack import DataPack
from .displacement import build_displacement_section
from .league_fallout import build_league_fallout
from .reality_vs_rewrite import build_reality_vs_rewrite
from .report_schema import (
    HORIZON,
    MAX_BUTTERFLIES,
    MAX_FRANCHISE_IMPACT,
    MAX_PATHS_ADDED,
    MAX_PATHS_FORGONE,
    MAX_SUMMARY_WORDS,
    TITLE_CONTEXT,
    schema_what_changed_from_diff,
)
from .win_delta import build_standings_delta_section


def _clip_words(text: str, max_words: int) -> str:
    words = text.split()
    if len(words) <= max_words:
        return text.strip()
    return " ".join(words[:max_words]).strip()


def _tags(player: Dict[str, Any]) -> str:
    tags = player.get("archetype_tags") or []
    return ", ".join(tags[:3]) if tags else "developmental prospect"


def _lc_first(text: str) -> str:
    if not text:
        return text
    return text[0].lower() + text[1:]


def _sentence_fragment(text: str) -> str:
    """Lowercase the first character and strip trailing sentence punctuation."""
    fragment = _lc_first((text or "").strip())
    return fragment.rstrip(".!?")


def _player(pack: DataPack, player_id: str) -> Dict[str, Any]:
    return pack.curated_players.get(player_id) or {
        "player_id": player_id,
        "name": pack.player_name(player_id),
        "position": "?",
        "archetype_tags": [],
        "pre_draft_profile": "",
        "real_world_outcome_summary": "",
    }


def _team(pack: DataPack, team_id: str) -> Dict[str, Any]:
    return pack.top3_teams.get(team_id) or {
        "team_id": team_id,
        "team_name": team_id,
        "team_need_at_draft": "unclear need",
        "development_environment": "standard NBA development runway",
        "timeline_changing_player_profile": "",
        "roster_direction_2020": "",
        "why_real_pick_made_sense": "",
    }


def build_mock_timeline_report(
    diff: Dict[str, Any],
    pack: Optional[DataPack] = None,
) -> Dict[str, Any]:
    """
    Produce basketball-specific placeholder prose from draft diff + static pack.

    Deterministic: same inputs → same report. Generator: deterministic_mock_v1.
    """
    if not diff.get("ok") or not diff.get("what_changed"):
        raise ValueError("Cannot build report from failed or empty draft diff")
    if pack is None:
        raise ValueError("DataPack is required for enriched mock reports")

    scenario = diff["scenario"]
    what_changed = schema_what_changed_from_diff(diff)
    changed_rows = list(what_changed["changes"])
    unchanged = list(what_changed["unchanged_pick_numbers"])
    material_change = len(changed_rows) > 0

    rich_by_pick = {
        int(r["pick_number"]): r for r in diff["what_changed"]["changes"]
    }

    summary = _build_summary(
        changed_rows, unchanged, rich_by_pick, material_change, pack
    )
    paths_added = _build_paths_added(changed_rows, rich_by_pick, material_change, pack)
    paths_forgone = _build_paths_forgone(
        changed_rows, rich_by_pick, material_change, pack
    )
    franchise_impact = _build_franchise_impact(
        changed_rows, rich_by_pick, diff, pack
    )
    confidence, rationale = _build_confidence(material_change, diff)

    standings_delta = build_standings_delta_section(diff, pack)
    displacement = build_displacement_section(diff, pack)
    reality_vs_rewrite = build_reality_vs_rewrite(diff, pack, displacement)
    basketball_brain = build_basketball_brain_section(
        diff, pack, report_confidence=confidence
    )
    # Attach compact brain blurbs onto impact cards after brain is built.
    if standings_delta.get("impact_cards"):
        standings_delta = dict(standings_delta)
        standings_delta["impact_cards"] = attach_brain_to_impact_cards(
            standings_delta["impact_cards"], basketball_brain
        )
    league_fallout = build_league_fallout(diff, pack, standings_delta, displacement)
    butterflies = _build_butterflies(
        changed_rows,
        rich_by_pick,
        material_change,
        pack,
        standings_delta=standings_delta,
    )
    franchise_impact = _enrich_franchise_impact_with_brain(
        franchise_impact, basketball_brain
    )
    appendix = _build_appendix(
        diff,
        changed_rows,
        butterflies,
        material_change,
        pack,
        standings_delta,
        displacement,
        basketball_brain,
    )

    return {
        "scenario_id": scenario.get("scenario_id")
        or diff.get("scenario_id")
        or "anonymous-top3",
        "title_context": TITLE_CONTEXT,
        "horizon": HORIZON,
        "material_change": material_change,
        "confidence": confidence,
        "confidence_rationale": rationale,
        "what_changed": what_changed,
        "summary": summary,
        "paths_added": paths_added,
        "paths_forgone": paths_forgone,
        "butterfly_effects": butterflies,
        "franchise_impact": franchise_impact,
        "appendix": appendix,
        "standings_delta": standings_delta,
        "league_fallout": league_fallout,
        "displacement": displacement,
        "basketball_brain": basketball_brain,
        "reality_vs_rewrite": reality_vs_rewrite,
        "knowledge_status": knowledge.knowledge_status(pack),
        "methodology": _build_methodology(),
        "source_status": build_source_status(pack),
    }


def _build_methodology() -> List[Dict[str, str]]:
    return [
        {
            "label": "Source-backed facts",
            "body": "The real 2020 draft slots, picks 1–14 outcomes, franchise index, and 2024–25 standings are reviewed static inputs with source notes. Seasons 2020–21 through 2023–24 are unverified provisional baselines, not cited historical facts. Runtime reads local JSON only.",
        },
        {
            "label": "Player/archetype inputs",
            "body": "Curated-board identity fields are source-backed. Archetype tags, pre-draft profiles, and outcome summaries are internal model assumptions, not sourced statistics.",
        },
        {
            "label": "Static knowledge layer",
            "body": "Impact tiers, scores, franchise identity value, team fit tags, and timeline windows are hand-authored local files. Useful for a transparent model; still verified=false internal model assumptions.",
        },
        {
            "label": "Basketball Brain",
            "body": "Structured archetypes and team environments feed a deterministic fit explanation layer (role gain/loss, runway, translation risk). Explanation only — not a player simulator or new win math.",
        },
        {
            "label": "Value removed elsewhere",
            "body": "When an alternate pick came from outside the real Top 3, we name the real-world destination that loses him and estimate how much that path mattered. Path identities can be factual; value-lost tiers are fallout estimates. We do not re-simulate the rest of the draft.",
        },
        {
            "label": "Top 3 rewrite",
            "body": "Only picks 1-3 change. Picks 4-14 stay on screen as historical context and do not trigger a cascading draft simulation.",
        },
        {
            "label": "Reality vs Rewrite",
            "body": "A compact Top 3 comparison of the real 2020 board vs your timeline. Movement cues describe Top 3 placement only — they do not assign displaced players to new picks 4–14.",
        },
        {
            "label": "Win-delta translation",
            "body": "A transparent directional heuristic overlay compares the alternate player against the real pick, applies fit/opportunity assumptions, then applies a static standings adjustment.",
        },
        {
            "label": "Five-year standings horizon",
            "body": "The 2024–25 table is a fallout estimate from simplified win deltas on the source-backed final-horizon baseline. Earlier seasons in the five-year arc use unverified provisional baselines. This is not a full season simulation, possession model, or prediction engine.",
        },
    ]


def build_source_status(pack: DataPack) -> Dict[str, Any]:
    """
    Flatten the source registry into the shape the UI renders.

    Public because the offline export embeds the same structure — the shared
    renderer must see identical keys whether it reads the API or a static pack.
    """
    source = pack.source_status or {}
    datasets = [
        {"path": path, **details}
        for path, details in (source.get("datasets") or {}).items()
    ]
    return {
        "accessed_date": source.get("accessed_date") or "unknown",
        "model_disclaimer": source.get("model_disclaimer")
        or "The alternate timeline cannot be source-verified.",
        "datasets": datasets,
        "factual_sources": list(source.get("factual_sources") or []),
    }


def sanitize_source_status(source_status: Dict[str, Any]) -> Dict[str, Any]:
    """
    Drop source URLs from a flattened source-status block.

    Offline artifacts (the standalone export and the scenario cache it embeds)
    ship citation names but not links, so nothing in a file handed around
    offline can imply a live fetch. Returns a deep copy; the input is untouched.
    """
    scrubbed = json.loads(json.dumps(source_status or {}))
    for group in ("factual_sources", "intelligence_sources", "style_inspiration"):
        for source in scrubbed.get(group) or []:
            if isinstance(source, dict):
                source.pop("url", None)
    return scrubbed


def _build_summary(
    changed_rows: List[Dict[str, Any]],
    unchanged: List[int],
    rich_by_pick: Dict[int, Dict[str, Any]],
    material_change: bool,
    pack: DataPack,
) -> str:
    if not material_change:
        text = (
            "No material draft change. Picks 1–3 still match the real 2020 board, "
            "so there is no alternate fit, role, or franchise-direction fork to narrate. "
            "Locked assumptions still apply: fixed draft order and stay-with-drafter "
            "through 2022–23. Treat this as a baseline reality report, not a new timeline."
        )
        return _clip_words(text, MAX_SUMMARY_WORDS)

    parts = [
        "Redraft Lab: 2020 Top 3 rewrite (fixed order). "
        f"Material changes at {_pick_list(changed_rows)}."
    ]
    for row in changed_rows:
        rich = rich_by_pick[row["pick_number"]]
        alt = _player(pack, row["alt_player_id"])
        real = _player(pack, row["real_player_id"])
        team = _team(pack, row["team_id"])
        need = _sentence_fragment(
            team.get("team_need_at_draft") or "roster balance"
        )
        parts.append(
            f"Pick {row['pick_number']} {rich['team_name']}: "
            f"{alt.get('name')} ({alt.get('position')}; {_tags(alt)}) instead of "
            f"{real.get('name')}. Pre-draft need leaned toward {need}."
        )
    if unchanged:
        parts.append(
            f"Unchanged Top 3 pick(s): {', '.join(str(n) for n in unchanged)}."
        )
    parts.append(
        "Horizon ends 2022–23 under stay-with-drafter. Fit and opportunity notes below "
        "are labeled; fallout stays speculative."
    )
    return _clip_words(" ".join(parts), MAX_SUMMARY_WORDS)


def _pick_list(changed_rows: List[Dict[str, Any]]) -> str:
    nums = [str(r["pick_number"]) for r in changed_rows]
    if len(nums) == 1:
        return f"pick {nums[0]}"
    if len(nums) == 2:
        return f"picks {nums[0]} and {nums[1]}"
    return f"picks {', '.join(nums[:-1])}, and {nums[-1]}"


def _build_paths_added(
    changed_rows: List[Dict[str, Any]],
    rich_by_pick: Dict[int, Dict[str, Any]],
    material_change: bool,
    pack: DataPack,
) -> List[Dict[str, str]]:
    """Draft-board additions only — not modeled fallout winners."""
    if not material_change:
        return [
            {
                "text": "No material draft change — no alternate paths added versus real life.",
                "layer": "fact",
            }
        ]
    bullets: List[Dict[str, str]] = []
    for row in changed_rows:
        if len(bullets) >= MAX_PATHS_ADDED:
            break
        rich = rich_by_pick[row["pick_number"]]
        alt = _player(pack, row["alt_player_id"])
        team = _team(pack, row["team_id"])
        env = _lc_first(
            team.get("development_environment") or "available developmental runway"
        )
        bullets.append(
            {
                "text": (
                    f"{rich['team_name']} add {alt.get('name')} ({alt.get('position')}, "
                    f"{_tags(alt)}) into a context where {env} "
                    f"This is a board-path change, not a modeled franchise win. "
                    f"Uncertainty: early role chemistry remains speculative."
                ),
                "layer": "assumption",
            }
        )
    return bullets[:MAX_PATHS_ADDED]


def _build_paths_forgone(
    changed_rows: List[Dict[str, Any]],
    rich_by_pick: Dict[int, Dict[str, Any]],
    material_change: bool,
    pack: DataPack,
) -> List[Dict[str, str]]:
    """Draft-board paths forgone — not modeled fallout losers."""
    if not material_change:
        return [
            {
                "text": "No material draft change — no alternate paths forgone versus real life.",
                "layer": "fact",
            }
        ]
    bullets: List[Dict[str, str]] = []
    for row in changed_rows:
        if len(bullets) >= MAX_PATHS_FORGONE:
            break
        rich = rich_by_pick[row["pick_number"]]
        real = _player(pack, row["real_player_id"])
        team = _team(pack, row["team_id"])
        why = team.get("why_real_pick_made_sense") or "the real selection matched a stated need"
        bullets.append(
            {
                "text": (
                    f"{rich['team_name']} forgo {real.get('name')} "
                    f"({real.get('position')}; {_tags(real)}). "
                    f"In real life, {why} "
                    f"That is a concrete board-path change; multi-year regret magnitude is uncertain "
                    f"and is not a modeled franchise-loss judgment."
                ),
                "layer": "fact",
            }
        )
    return bullets[:MAX_PATHS_FORGONE]


def _build_butterflies(
    changed_rows: List[Dict[str, Any]],
    rich_by_pick: Dict[int, Dict[str, Any]],
    material_change: bool,
    pack: DataPack,
    standings_delta: Optional[Dict[str, Any]] = None,
) -> List[Dict[str, str]]:
    if not material_change:
        return [
            {
                "text": "No material draft change — no fallout effects proposed.",
                "layer": "speculation",
            }
        ]
    bullets: List[Dict[str, str]] = []
    cards = list((standings_delta or {}).get("impact_cards") or [])
    seed_notes = list((standings_delta or {}).get("playoff_seed_notes") or [])

    def _card_rank(card: Dict[str, Any]) -> tuple:
        dlt = abs(int(card.get("peak_win_delta") or 0))
        moved = int(
            card.get("actual_seed") is not None
            and card.get("adjusted_seed") is not None
            and card.get("actual_seed") != card.get("adjusted_seed")
        )
        return (moved, dlt)

    # Prefer seed movers / non-zero ΔW first — skip flat star-for-star noise.
    ranked = sorted(cards, key=_card_rank, reverse=True)
    for card in ranked:
        if len(bullets) >= MAX_BUTTERFLIES:
            break
        dlt = int(card.get("peak_win_delta") or 0)
        a_seed = card.get("actual_seed")
        adj_seed = card.get("adjusted_seed")
        seed_moved = a_seed is not None and adj_seed is not None and a_seed != adj_seed
        if dlt == 0 and not seed_moved:
            continue

        team_name = card.get("team_name") or card.get("team_id")
        peak_season = card.get("peak_season")
        label = card.get("peak_delta_label") or "flat"
        if seed_moved:
            direction = "up the bracket" if adj_seed < a_seed else "down the bracket"
            home = (
                "home-court odds improve"
                if adj_seed < a_seed and adj_seed <= 4
                else "home-court / seeding leverage shifts"
                if adj_seed < a_seed
                else "seeding leverage worsens"
            )
            seed_bit = (
                f" Peak season {peak_season}: seed {a_seed}→{adj_seed} ({direction}); "
                f"{home}."
            )
        else:
            seed_bit = (
                f" Peak season {peak_season}: seed holds near {a_seed} despite "
                f"ΔW {dlt:+d} ({label}) — still a direction signal, not a lock."
            )

        matching = next(
            (r for r in changed_rows if r.get("team_id") == card.get("team_id")),
            None,
        )
        alt_name = real_name = "the alternate pick"
        if matching:
            alt_name = pack.player_name(matching["alt_player_id"])
            real_name = pack.player_name(matching["real_player_id"])

        text = (
            f"Playoff-path fallout (speculative): {team_name} taking {alt_name} "
            f"instead of {real_name} is modeled at ΔW {dlt:+d} in {peak_season} ({label})."
            f"{seed_bit} Uncertainty is high — this is not a simulated season."
        )
        bullets.append({"text": _clip_words(text, 62), "layer": "speculation"})

    if len(bullets) < MAX_BUTTERFLIES and seed_notes:
        text = (
            f"Seeding fallout (speculative): {seed_notes[0]} "
            f"Fan/media debate would argue whether the rewrite 'stole' or 'saved' a playoff band. "
            f"Unaffected teams keep real win totals."
        )
        bullets.append({"text": _clip_words(text, 60), "layer": "speculation"})

    if len(bullets) < MAX_BUTTERFLIES and changed_rows:
        row = changed_rows[0]
        rich = rich_by_pick[row["pick_number"]]
        alt = _player(pack, row["alt_player_id"])
        real = _player(pack, row["real_player_id"])
        team = _team(pack, row["team_id"])
        profile = team.get("timeline_changing_player_profile") or (
            "a different archetype would nudge scheme and usage"
        )
        text = (
            f"Franchise-direction fallout (speculative): {rich['team_name']} building around "
            f"{alt.get('name')} instead of {real.get('name')} changes identity talk through 2024–25 — "
            f"patience, usage, and 'was it worth it?' narratives. Context: {profile}"
        )
        bullets.append({"text": _clip_words(text, 60), "layer": "speculation"})

    return bullets[:MAX_BUTTERFLIES]


def _build_franchise_impact(
    changed_rows: List[Dict[str, Any]],
    rich_by_pick: Dict[int, Dict[str, Any]],
    diff: Dict[str, Any],
    pack: DataPack,
) -> List[Dict[str, Any]]:
    blurbs: List[Dict[str, Any]] = []
    for row in changed_rows:
        if len(blurbs) >= MAX_FRANCHISE_IMPACT:
            break
        rich = rich_by_pick[row["pick_number"]]
        alt = _player(pack, row["alt_player_id"])
        real = _player(pack, row["real_player_id"])
        team = _team(pack, row["team_id"])
        direction = team.get("roster_direction_2020") or team.get(
            "team_building_direction", ""
        )
        need = _lc_first(
            team.get("team_need_at_draft") or "an impact starter-track piece"
        )
        env = team.get("development_environment") or "a standard developmental runway"
        summary = (
            f"{rich['team_name']} keep pick {row['pick_number']} but land "
            f"{alt.get('name')} ({alt.get('position')}; {_tags(alt)}) instead of "
            f"{real.get('name')}. Entering the draft they needed {need}. "
            f"{direction} "
            f"Development setting: {env} "
            f"Through 2022–23 under stay-with-drafter, expect a different role map and "
            f"franchise direction emphasis — not a scored projection. Uncertainty remains high."
        )
        # Keep to ~5 sentences for schema
        sentences = [s.strip() for s in summary.replace("!", ".").split(".") if s.strip()]
        summary = ". ".join(sentences[:5]) + "."
        blurbs.append(
            {
                "team_id": row["team_id"],
                "summary": summary,
                "confidence": "Medium",
                "caveats": [
                    "Deterministic mock prose using static pack context — a fallout estimate, not a simulation.",
                    "Franchise-need and fit language draws on internal model assumptions (verified=false).",
                ],
            }
        )
    affected = set(diff.get("teams_affected") or [])
    return [b for b in blurbs if b["team_id"] in affected][:MAX_FRANCHISE_IMPACT]


def _enrich_franchise_impact_with_brain(
    blurbs: List[Dict[str, Any]],
    basketball_brain: Dict[str, Any],
) -> List[Dict[str, Any]]:
    """Attach Basketball Brain fit lines onto franchise blurbs without rewriting math."""
    by_team = {
        row["team_id"]: row
        for row in (basketball_brain.get("explanations") or [])
        if row.get("team_id")
    }
    out: List[Dict[str, Any]] = []
    for blurb in blurbs:
        merged = dict(blurb)
        expl = by_team.get(blurb.get("team_id") or "")
        if expl:
            merged["fit_summary"] = expl.get("fit_summary")
            merged["role_gain"] = expl.get("role_gain")
            merged["role_loss"] = expl.get("role_loss")
            merged["runway_note"] = expl.get("runway_note")
            merged["translation_risk"] = expl.get("translation_risk")
            merged["basketball_reasons"] = list(expl.get("basketball_reasons") or [])
            # Never let brain confidence exceed the dossier blurb band.
            brain_conf = expl.get("confidence") or merged.get("confidence") or "Low"
            blurb_conf = merged.get("confidence") or "Low"
            if brain_conf == "Medium" and blurb_conf == "Low":
                brain_conf = "Low"
            merged["brain_confidence"] = brain_conf
        out.append(merged)
    return out


def _build_confidence(
    material_change: bool,
    diff: Dict[str, Any],
) -> Tuple[str, List[str]]:
    warnings = (diff.get("validation") or {}).get("warnings") or []
    pending_verification = any(
        "verified" in w.lower() or "verification" in w.lower() for w in warnings
    )
    confidence = "Medium"
    if not material_change:
        rationale = [
            "No material draft change versus real 2020 Top 3.",
            "MVP policy caps confidence at Medium for alternate-history humility.",
        ]
    else:
        rationale = [
            "Pick/team identity changes are source-backed facts; fit/role claims use internal model assumptions.",
            "MVP policy caps confidence at Medium — standings fallout stays a directional estimate.",
            "Standings layer uses a transparent directional heuristic overlay through 2024–25; not a simulator.",
        ]
    if pending_verification:
        rationale = rationale[:2] + [
            "Reports still surface source-confidence warnings while model-assumption rows remain verified=false."
        ]
    return confidence, rationale[:3]


def _build_appendix(
    diff: Dict[str, Any],
    changed_rows: List[Dict[str, Any]],
    butterflies: List[Dict[str, str]],
    material_change: bool,
    pack: DataPack,
    standings_delta: Optional[Dict[str, Any]] = None,
    displacement: Optional[Dict[str, Any]] = None,
    basketball_brain: Optional[Dict[str, Any]] = None,
) -> Dict[str, List[str]]:
    facts = list((diff.get("layers") or {}).get("facts") or [])
    if material_change:
        for row in changed_rows:
            alt = _player(pack, row["alt_player_id"])
            real = _player(pack, row["real_player_id"])
            facts.append(
                f"Pick {row['pick_number']}: real {real.get('name')} "
                f"(original #{real.get('original_pick', '?')}) → "
                f"alternate {alt.get('name')} ({alt.get('position')}; {_tags(alt)})."
            )
    else:
        facts.append("No material draft change: alternate Top 3 equals real 2020 Top 3.")
    facts.append(
        "Picks 4–14 are UI historical context only and are not embedded in this report."
    )
    facts.append(
        "Standings reference files live under data/standings/ (2020-21…2024-25); only 2024-25 is source-backed."
    )

    assumptions = list((diff.get("layers") or {}).get("assumptions") or [])
    if not assumptions and diff.get("assumption_metadata"):
        assumptions = list(diff["assumption_metadata"].get("statements") or [])
    assumptions.append(
        "Standings fallout uses transparent_win_delta_v1 — a directional heuristic "
        "overlay / static standings adjustment, not precise forecasts."
    )
    assumptions.append(
        "Player impact scores, fit tags, identity shifts, and displacement "
        "judgments are hand-authored internal model assumptions under data/ "
        "(verified=false), even when informed by basketball knowledge."
    )
    assumptions.append(
        "Basketball Brain archetypes, team environments, and fit explanations are "
        "internal model assumptions — directional heuristic explanations, not proof."
    )
    for expl in list((basketball_brain or {}).get("explanations") or [])[:3]:
        summary = expl.get("fit_summary")
        if summary:
            assumptions.append(
                f"{expl.get('team_name') or expl.get('team_id')} brain read: {summary}"
            )
    for entry in list((standings_delta or {}).get("impact_cards") or [])[:3]:
        fit_note = entry.get("fit_note")
        if fit_note:
            assumptions.append(
                f"{entry.get('team_name')} fit read: {fit_note}"
            )

    speculation = [b["text"] for b in butterflies if b.get("layer") == "speculation"]
    if material_change:
        speculation.append(
            "Any title-path certainty from adjusted seeds would be over-claiming — omitted."
        )
        for note in list((standings_delta or {}).get("uncertainty_notes") or [])[:2]:
            speculation.append(note)
        for entry in list((displacement or {}).get("entries") or [])[:2]:
            speculation.append(
                f"Value removed elsewhere: {entry.get('value_lost_summary')} "
                f"{entry.get('confidence_note')}".strip()
            )

    def uniq(items: List[str]) -> List[str]:
        seen = set()
        out = []
        for item in items:
            if item not in seen:
                seen.add(item)
                out.append(item)
        return out

    return {
        "facts": uniq(facts),
        "assumptions": uniq(assumptions),
        "speculation": uniq(speculation),
    }
