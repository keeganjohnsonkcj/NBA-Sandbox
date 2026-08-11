"""TimelineReport schema constants + validation (docs/report-schema.md)."""

from __future__ import annotations

from typing import Any, Dict, List, Tuple

TITLE_CONTEXT = "Redraft Lab: 2020"
HORIZON = (
    "dossier through 2022-23; standings fallout through 2024-25 "
    "(2020-21…2024-25)"
)
# MVP lock: confidence never exceeds Medium (alternate-history humility).
CONFIDENCE_BANDS = frozenset({"Medium", "Low"})
BULLET_LAYERS = frozenset({"fact", "assumption", "speculation"})

MAX_SUMMARY_WORDS = 120
# Draft-change path bullets (not modeled fallout winner/loser judgments).
MAX_PATHS_ADDED = 3
MAX_PATHS_FORGONE = 3
# Legacy aliases — prefer MAX_PATHS_* in new code.
MAX_WINNERS = MAX_PATHS_ADDED
MAX_LOSERS = MAX_PATHS_FORGONE
MAX_BUTTERFLIES = 3
MAX_FRANCHISE_IMPACT = 3
MAX_CONFIDENCE_RATIONALE = 3
MAX_FRANCHISE_CAVEATS = 2
MAX_FRANCHISE_SENTENCES = 5

REQUIRED_TOP_LEVEL = (
    "scenario_id",
    "title_context",
    "horizon",
    "material_change",
    "confidence",
    "confidence_rationale",
    "what_changed",
    "summary",
    "paths_added",
    "paths_forgone",
    "butterfly_effects",
    "franchise_impact",
    "appendix",
    "standings_delta",
    "league_fallout",
    "displacement",
    "basketball_brain",
    "reality_vs_rewrite",
    "methodology",
    "source_status",
)

REALITY_VS_REWRITE_CUES = frozenset(
    {
        "Stayed at pick",
        "Moved within Top 3",
        "Pulled into Top 3",
        "Displaced from Top 3",
    }
)

BRAIN_TRANSLATION_LEVELS = frozenset({"Low", "Medium", "High"})
BRAIN_EXPLANATION_KEYS = (
    "team_id",
    "pick_number",
    "alt_player_id",
    "real_player_id",
    "fit_summary",
    "role_gain",
    "role_loss",
    "runway_note",
    "translation_risk",
    "basketball_reasons",
    "trust_label",
    "confidence",
)

# Language guardrails: the dashboard is dramatic, not fraudulent.
BANNED_PHRASES = (
    "would have won the title",
    "would have won a title",
    "wins the championship",
    "would have been champions",
    "guaranteed title",
    "guaranteed ring",
    "guaranteed championship",
    "guaranteed playoff berth",
    "we simulated",
    "full simulation of the league",
)

VALUE_LOST_TIERS = frozenset({"high", "medium", "low"})
FALLOUT_RESULT_KINDS = frozenset({"material", "baseline"})
DISPLACEMENT_DIRECTNESS = frozenset({"direct", "downstream"})
DISPLACEMENT_VALUE_TYPES = frozenset(
    {
        "franchise identity reset",
        "lead creation",
        "playoff-fit shooting",
        "second-side scoring",
        "rotation stability",
        "developmental runway",
        "trade-value pathway",
        "defensive identity",
        "low-maintenance role player value",
    }
)


def _word_count(text: str) -> int:
    return len([w for w in text.split() if w])


def _sentence_count(text: str) -> int:
    # Simple splitter for MVP caps — not linguistic perfection.
    parts = [p.strip() for p in text.replace("?", ".").replace("!", ".").split(".")]
    return len([p for p in parts if p])


def schema_what_changed_from_diff(diff: Dict[str, Any]) -> Dict[str, Any]:
    """
    Project draft-diff output into schema WhatChanged.

    Report payload includes **changed picks only**.
    Read-only picks 4–14 are never embedded here (UI context later).
    """
    raw = diff.get("what_changed") or {}
    changes = []
    for row in raw.get("changes") or []:
        if not row.get("changed"):
            continue
        changes.append(
            {
                "pick_number": int(row["pick_number"]),
                "team_id": row["team_id"],
                "real_player_id": row["real_player_id"],
                "alt_player_id": row["alt_player_id"],
                "changed": True,
            }
        )
    return {
        "changes": changes,
        "unchanged_pick_numbers": list(raw.get("unchanged_pick_numbers") or []),
    }


def validate_timeline_report(report: Dict[str, Any]) -> Tuple[bool, List[str]]:
    """Return (ok, errors). Rejects invalid shapes / over-cap sections."""
    errors: List[str] = []

    if not isinstance(report, dict):
        return False, ["Report must be an object"]

    for key in REQUIRED_TOP_LEVEL:
        if key not in report:
            errors.append(f"Missing required field: {key}")

    if errors:
        return False, errors

    if "section_labels" in report:
        errors.append("section_labels is not part of the canonical report payload")

    if report.get("title_context") != TITLE_CONTEXT:
        errors.append(f"title_context must be '{TITLE_CONTEXT}'")
    if report.get("horizon") != HORIZON:
        errors.append(f"horizon must be '{HORIZON}'")
    if report.get("confidence") not in CONFIDENCE_BANDS:
        errors.append("confidence must be Medium | Low (MVP: never High)")
    if not isinstance(report.get("material_change"), bool):
        errors.append("material_change must be a boolean")

    if not isinstance(report.get("scenario_id"), str) or not report["scenario_id"]:
        errors.append("scenario_id must be a non-empty string")

    rationale = report.get("confidence_rationale")
    if not isinstance(rationale, list):
        errors.append("confidence_rationale must be a list")
    else:
        if len(rationale) > MAX_CONFIDENCE_RATIONALE:
            errors.append(
                f"confidence_rationale exceeds max {MAX_CONFIDENCE_RATIONALE}"
            )
        if not all(isinstance(x, str) for x in rationale):
            errors.append("confidence_rationale items must be strings")

    summary = report.get("summary")
    if not isinstance(summary, str):
        errors.append("summary must be a string")
    elif _word_count(summary) > MAX_SUMMARY_WORDS:
        errors.append(f"summary exceeds max ~{MAX_SUMMARY_WORDS} words")

    # Legacy keys must stay absent — they contradicted league_fallout judgments.
    for legacy in ("winners", "losers"):
        if legacy in report:
            errors.append(
                f"{legacy} is removed; use paths_added / paths_forgone for draft-change facts"
            )
    _validate_bullets(report.get("paths_added"), "paths_added", MAX_PATHS_ADDED, errors)
    _validate_bullets(
        report.get("paths_forgone"), "paths_forgone", MAX_PATHS_FORGONE, errors
    )
    _validate_bullets(
        report.get("butterfly_effects"),
        "butterfly_effects",
        MAX_BUTTERFLIES,
        errors,
        require_speculation=True,
    )

    impact = report.get("franchise_impact")
    if not isinstance(impact, list):
        errors.append("franchise_impact must be a list")
    else:
        if len(impact) > MAX_FRANCHISE_IMPACT:
            errors.append(
                f"franchise_impact exceeds max {MAX_FRANCHISE_IMPACT} teams"
            )
        for i, blurb in enumerate(impact):
            _validate_franchise_blurb(blurb, i, errors)

    appendix = report.get("appendix")
    if not isinstance(appendix, dict):
        errors.append("appendix must be an object")
    else:
        for key in ("facts", "assumptions", "speculation"):
            val = appendix.get(key)
            if not isinstance(val, list) or not all(isinstance(x, str) for x in val):
                errors.append(f"appendix.{key} must be a list of strings")

    what = report.get("what_changed")
    if not isinstance(what, dict):
        errors.append("what_changed must be an object")
    else:
        if "changes" not in what or "unchanged_pick_numbers" not in what:
            errors.append("what_changed requires changes and unchanged_pick_numbers")
        else:
            if not isinstance(what["unchanged_pick_numbers"], list):
                errors.append("unchanged_pick_numbers must be a list")
            changes = what["changes"]
            if not isinstance(changes, list):
                errors.append("what_changed.changes must be a list")
            else:
                for i, row in enumerate(changes):
                    _validate_change_row(row, i, errors)
                    if isinstance(row, dict) and row.get("changed") is False:
                        errors.append(
                            f"what_changed.changes[{i}] must be a changed pick only"
                        )

            material = report.get("material_change")
            if material is False and changes:
                errors.append("material_change=false but what_changed.changes is not empty")
            if material is True and isinstance(changes, list) and not changes:
                errors.append("material_change=true but what_changed.changes is empty")

    _validate_standings_delta(report.get("standings_delta"), report.get("material_change"), errors)
    _validate_league_fallout(
        report.get("league_fallout"), report.get("material_change"), errors
    )
    _validate_displacement(report.get("displacement"), errors)
    _validate_basketball_brain(
        report.get("basketball_brain"),
        report.get("material_change"),
        report.get("confidence"),
        report.get("what_changed"),
        errors,
    )
    _validate_reality_vs_rewrite(
        report.get("reality_vs_rewrite"),
        report.get("material_change"),
        errors,
    )
    _validate_methodology(report.get("methodology"), errors)
    _validate_source_status(report.get("source_status"), errors)
    _validate_language(report, errors)

    return (len(errors) == 0), errors


def _collect_strings(value: Any, out: List[str]) -> None:
    if isinstance(value, str):
        out.append(value)
    elif isinstance(value, dict):
        for item in value.values():
            _collect_strings(item, out)
    elif isinstance(value, list):
        for item in value:
            _collect_strings(item, out)


def _validate_language(report: Dict[str, Any], errors: List[str]) -> None:
    """Reject over-claiming language anywhere in the report payload."""
    strings: List[str] = []
    for key in (
        "summary",
        "paths_added",
        "paths_forgone",
        "butterfly_effects",
        "franchise_impact",
        "league_fallout",
        "displacement",
        "basketball_brain",
        "reality_vs_rewrite",
        "appendix",
    ):
        _collect_strings(report.get(key), strings)
    board_strings: List[str] = []
    _collect_strings(report.get("reality_vs_rewrite"), board_strings)
    board_blob = " ".join(board_strings).lower()
    for banned in (
        "full alternate draft",
        "shadow draft",
        "new lottery",
        "re-simulated draft",
        "projected draft order",
    ):
        if banned in board_blob:
            errors.append(
                f"reality_vs_rewrite language implies a full draft rewrite: '{banned}'"
            )
    blob = " ".join(strings).lower()
    for phrase in BANNED_PHRASES:
        if phrase in blob:
            errors.append(f"report language contains banned over-claim: '{phrase}'")


def _validate_league_fallout(
    value: Any,
    material_change: Any,
    errors: List[str],
) -> None:
    if not isinstance(value, dict):
        errors.append("league_fallout must be an object")
        return
    required = (
        "model",
        "season_id",
        "result_kind",
        "headline",
        "subhead",
        "result_line",
        "biggest_winner",
        "biggest_loser",
        "most_changed_identity",
        "conference_fallout",
        "key_metrics",
        "value_removed_elsewhere",
        "language_note",
        "confidence",
    )
    for key in required:
        if key not in value:
            errors.append(f"league_fallout missing {key}")
    if value.get("season_id") != "2024-25":
        errors.append("league_fallout.season_id must be 2024-25")
    if value.get("result_kind") not in FALLOUT_RESULT_KINDS:
        errors.append("league_fallout.result_kind must be material|baseline")
    if value.get("confidence") not in CONFIDENCE_BANDS:
        errors.append("league_fallout.confidence must be Medium|Low")
    if not value.get("language_note"):
        errors.append("league_fallout.language_note is required")

    for key in ("headline", "subhead", "result_line"):
        if not isinstance(value.get(key), str) or not value.get(key, "").strip():
            errors.append(f"league_fallout.{key} must be a non-empty string")

    metrics = value.get("key_metrics")
    if not isinstance(metrics, list) or not metrics:
        errors.append("league_fallout.key_metrics must be a non-empty list")
    else:
        for i, metric in enumerate(metrics):
            if not isinstance(metric, dict):
                errors.append(f"league_fallout.key_metrics[{i}] must be an object")
                continue
            for key in ("label", "value"):
                if not metric.get(key):
                    errors.append(f"league_fallout.key_metrics[{i}] missing {key}")

    conf = value.get("conference_fallout")
    if not isinstance(conf, dict):
        errors.append("league_fallout.conference_fallout must be an object")
    else:
        for side in ("east", "west"):
            block = conf.get(side)
            if not isinstance(block, dict):
                errors.append(f"league_fallout.conference_fallout.{side} must be an object")
                continue
            for key in ("label", "summary", "movers", "band_changes", "has_movement"):
                if key not in block:
                    errors.append(
                        f"league_fallout.conference_fallout.{side} missing {key}"
                    )

    kind = value.get("result_kind")
    if material_change is False and kind != "baseline":
        errors.append("no material draft change must produce a baseline fallout result")
    if kind == "baseline":
        for key in ("biggest_winner", "biggest_loser", "most_changed_identity"):
            if value.get(key) is not None:
                errors.append(f"baseline fallout must leave {key} null")

    for key in ("biggest_winner", "biggest_loser", "most_changed_identity"):
        spotlight = value.get(key)
        if spotlight is None:
            continue
        if not isinstance(spotlight, dict):
            errors.append(f"league_fallout.{key} must be an object or null")
            continue
        for field in ("team_id", "team_name", "headline", "why", "confidence"):
            if not spotlight.get(field):
                errors.append(f"league_fallout.{key} missing {field}")
        if spotlight.get("confidence") not in CONFIDENCE_BANDS:
            errors.append(f"league_fallout.{key}.confidence must be Medium|Low")

    _validate_lead_story(value.get("lead_story"), kind, errors)


def _validate_lead_story(value: Any, result_kind: Any, errors: List[str]) -> None:
    """Lead Story Selector payload — optional on older fixtures, required on new reports."""
    if value is None:
        # Older cached fixtures may omit it until rebuild; live generator always sets it.
        return
    if not isinstance(value, dict):
        errors.append("league_fallout.lead_story must be an object or null")
        return
    if value.get("model") not in {None, "lead_story_v1", "lead_story_v2"}:
        errors.append(
            "league_fallout.lead_story.model must be lead_story_v1 or lead_story_v2"
        )
    lead = value.get("lead")
    if not isinstance(lead, dict):
        errors.append("league_fallout.lead_story.lead must be an object")
        return
    for field in ("candidate_id", "headline", "causal_path", "category", "certainty"):
        if not str(lead.get(field) or "").strip():
            errors.append(f"league_fallout.lead_story.lead missing {field}")
    if lead.get("certainty") not in {"certain", "strong_inference", "speculative"}:
        errors.append(
            "league_fallout.lead_story.lead.certainty must be "
            "certain|strong_inference|speculative"
        )
    hero = lead.get("hero_package")
    if hero is not None:
        if not isinstance(hero, dict):
            errors.append("league_fallout.lead_story.lead.hero_package must be an object")
        else:
            for field in ("kicker", "declaration", "impact_summary"):
                if not str(hero.get(field) or "").strip():
                    errors.append(
                        f"league_fallout.lead_story.lead.hero_package missing {field}"
                    )
            if hero.get("confidence") not in {None, "Medium", "Low"}:
                errors.append(
                    "league_fallout.lead_story.lead.hero_package.confidence "
                    "must be Medium|Low"
                )
            terminal = hero.get("terminal_claim_tier") or hero.get(
                "declaration_claim_tier"
            )
            if terminal is not None and terminal not in {
                "fact",
                "sourced_characterization",
                "strong_inference",
                "editorial_projection",
            }:
                errors.append(
                    "league_fallout.lead_story.lead.hero_package.terminal_claim_tier "
                    "must be fact|sourced_characterization|strong_inference|"
                    "editorial_projection"
                )
            receipts = hero.get("causal_receipts")
            if receipts is not None and not isinstance(receipts, list):
                errors.append(
                    "league_fallout.lead_story.lead.hero_package.causal_receipts "
                    "must be a list"
                )
            elif isinstance(receipts, list):
                if len(receipts) > 4:
                    errors.append(
                        "league_fallout.lead_story.lead.hero_package.causal_receipts "
                        "max 4"
                    )
                for i, row in enumerate(receipts):
                    if not isinstance(row, dict):
                        continue
                    tier = row.get("tier")
                    if tier is not None and tier not in {
                        "fact",
                        "sourced_characterization",
                        "strong_inference",
                        "editorial_projection",
                    }:
                        errors.append(
                            "league_fallout.lead_story.lead.hero_package."
                            f"causal_receipts[{i}].tier invalid"
                        )
            holes = hero.get("rabbit_holes")
            if holes is not None and not isinstance(holes, list):
                errors.append(
                    "league_fallout.lead_story.lead.hero_package.rabbit_holes "
                    "must be a list"
                )
            elif isinstance(holes, list) and len(holes) > 3:
                errors.append(
                    "league_fallout.lead_story.lead.hero_package.rabbit_holes max 3"
                )
    candidates = value.get("candidates")
    if not isinstance(candidates, list):
        errors.append("league_fallout.lead_story.candidates must be a list")
        return
    if result_kind == "material" and not candidates:
        errors.append("material fallout lead_story must include candidates")
    for i, cand in enumerate(candidates):
        if not isinstance(cand, dict):
            errors.append(f"league_fallout.lead_story.candidates[{i}] must be an object")
            continue
        if not cand.get("candidate_id") or not cand.get("headline"):
            errors.append(
                f"league_fallout.lead_story.candidates[{i}] needs candidate_id and headline"
            )
        if cand.get("causal_path") is None:
            errors.append(
                f"league_fallout.lead_story.candidates[{i}] missing causal_path"
            )


def _validate_displacement(value: Any, errors: List[str]) -> None:
    if not isinstance(value, dict):
        errors.append("displacement must be an object")
        return
    for key in ("model", "entries", "summary", "scope_note", "confidence"):
        if key not in value:
            errors.append(f"displacement missing {key}")
    if value.get("confidence") not in CONFIDENCE_BANDS:
        errors.append("displacement.confidence must be Medium|Low")
    if value.get("model") not in {
        "displacement_context_v1",
        "displacement_context_v2",
    }:
        errors.append("displacement.model must be displacement_context_v1|v2")
    entries = value.get("entries")
    if not isinstance(entries, list):
        errors.append("displacement.entries must be a list")
        return
    for i, entry in enumerate(entries):
        prefix = f"displacement.entries[{i}]"
        if not isinstance(entry, dict):
            errors.append(f"{prefix} must be an object")
            continue
        for key in (
            "player_id",
            "player_name",
            "to_team_id",
            "value_lost_summary",
            "value_lost_tier",
            "confidence_note",
            "conference_landscape_changes",
            "real_world_team_name",
            "path_removed_summary",
            "why_it_mattered",
            "value_type",
            "direct_or_downstream",
            "lost_value_tier",
            "trust_label",
        ):
            if key not in entry:
                errors.append(f"{prefix} missing {key}")
        if entry.get("value_lost_tier") not in VALUE_LOST_TIERS:
            errors.append(f"{prefix}.value_lost_tier must be high|medium|low")
        if entry.get("lost_value_tier") not in VALUE_LOST_TIERS:
            errors.append(f"{prefix}.lost_value_tier must be high|medium|low")
        if entry.get("direct_or_downstream") not in DISPLACEMENT_DIRECTNESS:
            errors.append(f"{prefix}.direct_or_downstream must be direct|downstream")
        if entry.get("value_type") not in DISPLACEMENT_VALUE_TYPES:
            errors.append(f"{prefix}.value_type uses an unknown value type")
        if entry.get("trust_label") != "Internal model assumption":
            errors.append(f"{prefix}.trust_label must be Internal model assumption")
        tags = entry.get("basketball_value_tags")
        if tags is not None and (
            not isinstance(tags, list) or not all(isinstance(x, str) for x in tags)
        ):
            errors.append(f"{prefix}.basketball_value_tags must be a list of strings")
        if entry.get("confidence") not in (None, *CONFIDENCE_BANDS):
            errors.append(f"{prefix}.confidence must be Medium|Low when present")
        if not isinstance(entry.get("conference_landscape_changes"), bool):
            errors.append(f"{prefix}.conference_landscape_changes must be boolean")


def _validate_reality_vs_rewrite(
    value: Any,
    material_change: Any,
    errors: List[str],
) -> None:
    if not isinstance(value, dict):
        errors.append("reality_vs_rewrite must be an object")
        return
    if value.get("model") != "reality_vs_rewrite_v1":
        errors.append("reality_vs_rewrite.model must be reality_vs_rewrite_v1")
    for key in (
        "label",
        "subtitle",
        "reality_label",
        "timeline_label",
        "summary",
        "context_note",
        "rows",
    ):
        if key not in value:
            errors.append(f"reality_vs_rewrite missing {key}")
    note = (value.get("context_note") or "").lower()
    if "4–14" not in note and "4-14" not in note:
        errors.append("reality_vs_rewrite.context_note must mention picks 4-14")
    if "cascade" not in note:
        errors.append("reality_vs_rewrite.context_note must refuse draft cascade")
    rows = value.get("rows")
    if not isinstance(rows, list) or len(rows) != 3:
        errors.append("reality_vs_rewrite.rows must have exactly 3 picks")
        return
    changed_count = 0
    for i, row in enumerate(rows):
        prefix = f"reality_vs_rewrite.rows[{i}]"
        if not isinstance(row, dict):
            errors.append(f"{prefix} must be an object")
            continue
        for key in (
            "pick_number",
            "team_id",
            "team_name",
            "real_player_id",
            "real_player_name",
            "alt_player_id",
            "alt_player_name",
            "changed",
            "status_label",
            "movement_cue",
        ):
            if key not in row:
                errors.append(f"{prefix} missing {key}")
        if row.get("pick_number") != i + 1:
            errors.append(f"{prefix}.pick_number must be {i + 1}")
        if not isinstance(row.get("changed"), bool):
            errors.append(f"{prefix}.changed must be boolean")
        elif row["changed"]:
            changed_count += 1
        if row.get("movement_cue") not in REALITY_VS_REWRITE_CUES:
            errors.append(f"{prefix}.movement_cue uses an unknown cue")
        real_cue = row.get("real_player_cue")
        if real_cue is not None and real_cue not in REALITY_VS_REWRITE_CUES:
            errors.append(f"{prefix}.real_player_cue uses an unknown cue")
        if row.get("changed") is False and row.get("movement_cue") != "Stayed at pick":
            errors.append(f"{prefix} unchanged row must stay at pick")
        if row.get("changed") is True and row.get("real_player_id") == row.get(
            "alt_player_id"
        ):
            errors.append(f"{prefix} changed row cannot keep the same player")
    if material_change is False and changed_count:
        errors.append("baseline scenario cannot have changed Reality vs Rewrite rows")
    if material_change is True and changed_count < 1:
        errors.append("material rewrite must change at least one Reality vs Rewrite row")


def _validate_basketball_brain(
    value: Any,
    material_change: Any,
    report_confidence: Any,
    what_changed: Any,
    errors: List[str],
) -> None:
    if not isinstance(value, dict):
        errors.append("basketball_brain must be an object")
        return
    if value.get("model") != "basketball_brain_v1":
        errors.append("basketball_brain.model must be basketball_brain_v1")
    if value.get("trust_label") != "Internal model assumption":
        errors.append(
            "basketball_brain.trust_label must be 'Internal model assumption'"
        )
    if not isinstance(value.get("note"), str) or not value.get("note"):
        errors.append("basketball_brain.note must be a non-empty string")
    explanations = value.get("explanations")
    if not isinstance(explanations, list):
        errors.append("basketball_brain.explanations must be a list")
        return
    if material_change is False and explanations:
        errors.append("baseline scenario must have empty basketball_brain.explanations")
    if material_change is True and not explanations:
        errors.append("material rewrite must include basketball_brain.explanations")
    if len(explanations) > MAX_FRANCHISE_IMPACT:
        errors.append(
            f"basketball_brain.explanations exceeds max {MAX_FRANCHISE_IMPACT}"
        )

    changed_pairs = set()
    if isinstance(what_changed, dict):
        for row in what_changed.get("changes") or []:
            if isinstance(row, dict):
                changed_pairs.add(
                    (
                        int(row.get("pick_number") or 0),
                        row.get("team_id"),
                        row.get("alt_player_id"),
                        row.get("real_player_id"),
                    )
                )

    for i, expl in enumerate(explanations):
        prefix = f"basketball_brain.explanations[{i}]"
        if not isinstance(expl, dict):
            errors.append(f"{prefix} must be an object")
            continue
        for key in BRAIN_EXPLANATION_KEYS:
            if key not in expl:
                errors.append(f"{prefix} missing {key}")
        if expl.get("confidence") not in CONFIDENCE_BANDS:
            errors.append(f"{prefix}.confidence must be Medium|Low")
        elif (
            report_confidence in CONFIDENCE_BANDS
            and expl.get("confidence") == "Medium"
            and report_confidence == "Low"
        ):
            errors.append(f"{prefix}.confidence exceeds report confidence")
        if expl.get("trust_label") != "Internal model assumption":
            errors.append(f"{prefix}.trust_label must be Internal model assumption")
        level = expl.get("translation_risk_level")
        if level is not None and level not in BRAIN_TRANSLATION_LEVELS:
            errors.append(f"{prefix}.translation_risk_level must be Low|Medium|High")
        reasons = expl.get("basketball_reasons")
        if not isinstance(reasons, list) or not all(isinstance(x, str) for x in reasons):
            errors.append(f"{prefix}.basketball_reasons must be a list of strings")
        elif not reasons:
            errors.append(f"{prefix}.basketball_reasons must be non-empty")
        pair = (
            int(expl.get("pick_number") or 0),
            expl.get("team_id"),
            expl.get("alt_player_id"),
            expl.get("real_player_id"),
        )
        if changed_pairs and pair not in changed_pairs:
            errors.append(f"{prefix} does not match a changed Top 3 pick")


def _validate_methodology(value: Any, errors: List[str]) -> None:
    if not isinstance(value, list) or len(value) < 4:
        errors.append("methodology must be a list with at least four items")
        return
    for i, row in enumerate(value):
        if not isinstance(row, dict):
            errors.append(f"methodology[{i}] must be an object")
            continue
        if not row.get("label") or not row.get("body"):
            errors.append(f"methodology[{i}] requires label and body")


def _validate_source_status(value: Any, errors: List[str]) -> None:
    if not isinstance(value, dict):
        errors.append("source_status must be an object")
        return
    for key in ("accessed_date", "model_disclaimer", "datasets", "factual_sources"):
        if key not in value:
            errors.append(f"source_status missing {key}")
    if not isinstance(value.get("datasets"), list):
        errors.append("source_status.datasets must be a list")
    if not isinstance(value.get("factual_sources"), list):
        errors.append("source_status.factual_sources must be a list")


def _validate_standings_delta(
    value: Any,
    material_change: Any,
    errors: List[str],
) -> None:
    if not isinstance(value, dict):
        errors.append("standings_delta must be an object")
        return
    required = (
        "model",
        "seasons",
        "material_standings_shift",
        "actual_standings_reference",
        "affected_team_win_deltas",
        "impact_cards",
        "final_horizon_standings",
        "playoff_seed_notes",
        "unaffected_teams_note",
        "how_this_estimate_works",
        "uncertainty_notes",
        "confidence",
    )
    for key in required:
        if key not in value:
            errors.append(f"standings_delta missing {key}")
    if value.get("confidence") not in CONFIDENCE_BANDS:
        errors.append("standings_delta.confidence must be Medium|Low")
    if not isinstance(value.get("seasons"), list):
        errors.append("standings_delta.seasons must be a list")
    if not isinstance(value.get("affected_team_win_deltas"), list):
        errors.append("standings_delta.affected_team_win_deltas must be a list")
    if not isinstance(value.get("impact_cards"), list):
        errors.append("standings_delta.impact_cards must be a list")
    if not isinstance(value.get("playoff_seed_notes"), list):
        errors.append("standings_delta.playoff_seed_notes must be a list")
    if not isinstance(value.get("how_this_estimate_works"), list):
        errors.append("standings_delta.how_this_estimate_works must be a list")
    elif len(value.get("how_this_estimate_works") or []) < 1:
        errors.append("standings_delta.how_this_estimate_works must be non-empty")
    if not isinstance(value.get("uncertainty_notes"), list):
        errors.append("standings_delta.uncertainty_notes must be a list")
    if shift_cards := value.get("impact_cards"):
        if isinstance(shift_cards, list):
            for i, card in enumerate(shift_cards):
                if not isinstance(card, dict):
                    errors.append(f"standings_delta.impact_cards[{i}] must be an object")
                    continue
                for key in (
                    "team_id",
                    "peak_season",
                    "peak_win_delta",
                    "confidence",
                    "uncertainty_note",
                ):
                    if key not in card:
                        errors.append(
                            f"standings_delta.impact_cards[{i}] missing {key}"
                        )
    horizon = value.get("final_horizon_standings")
    if not isinstance(horizon, dict):
        errors.append("standings_delta.final_horizon_standings must be an object")
    else:
        if horizon.get("season_id") != "2024-25":
            errors.append(
                "standings_delta.final_horizon_standings.season_id must be 2024-25"
            )
        for conf in ("east", "west"):
            rows = horizon.get(conf)
            if not isinstance(rows, list) or len(rows) != 15:
                errors.append(
                    f"final_horizon_standings.{conf} must have 15 rows"
                )

    shift = value.get("material_standings_shift")
    if not isinstance(shift, bool):
        errors.append("standings_delta.material_standings_shift must be boolean")
    elif material_change is False and shift is True:
        errors.append("no material draft change cannot claim material_standings_shift")
    elif material_change is True and shift is False:
        # Allowed only if model chose zero effect; still prefer True when changes exist.
        pass
    elif material_change is False:
        if value.get("affected_team_win_deltas"):
            errors.append("unchanged scenario must have empty affected_team_win_deltas")
        if value.get("impact_cards"):
            errors.append("unchanged scenario must have empty impact_cards")

    projected = value.get("projected_adjusted_standings")
    if shift:
        if not isinstance(projected, dict):
            errors.append("projected_adjusted_standings required when shift is true")
        else:
            for season, tables in projected.items():
                if not isinstance(tables, dict):
                    errors.append(f"projected standings for {season} must be an object")
                    continue
                for conf in ("east", "west"):
                    rows = tables.get(conf)
                    if not isinstance(rows, list) or len(rows) != 15:
                        errors.append(
                            f"{season} {conf} must have 15 standing rows"
                        )
                        continue
                    seeds = [r.get("seed") for r in rows if isinstance(r, dict)]
                    if sorted(seeds) != list(range(1, 16)):
                        errors.append(f"{season} {conf} seeds must be 1..15")
                    confs = {
                        # conference implied by table key; ensure team_ids present
                        r.get("team_id")
                        for r in rows
                        if isinstance(r, dict)
                    }
                    if len(confs) != 15:
                        errors.append(f"{season} {conf} must include 15 distinct teams")
    elif not shift and projected is not None:
        errors.append(
            "no-shift standings_delta should set projected_adjusted_standings to null"
        )


def _validate_bullets(
    value: Any,
    field: str,
    max_n: int,
    errors: List[str],
    *,
    require_speculation: bool = False,
) -> None:
    if not isinstance(value, list):
        errors.append(f"{field} must be a list")
        return
    if len(value) > max_n:
        errors.append(f"{field} exceeds max {max_n}")
    for i, bullet in enumerate(value):
        if not isinstance(bullet, dict):
            errors.append(f"{field}[{i}] must be an object")
            continue
        if not isinstance(bullet.get("text"), str) or not bullet["text"].strip():
            errors.append(f"{field}[{i}].text must be a non-empty string")
        layer = bullet.get("layer")
        if layer not in BULLET_LAYERS:
            errors.append(f"{field}[{i}].layer must be fact|assumption|speculation")
        elif require_speculation and layer != "speculation":
            errors.append(f"{field}[{i}].layer must be speculation")


def _validate_franchise_blurb(blurb: Any, index: int, errors: List[str]) -> None:
    prefix = f"franchise_impact[{index}]"
    if not isinstance(blurb, dict):
        errors.append(f"{prefix} must be an object")
        return
    if not isinstance(blurb.get("team_id"), str) or not blurb["team_id"]:
        errors.append(f"{prefix}.team_id must be a non-empty string")
    summary = blurb.get("summary")
    if not isinstance(summary, str) or not summary.strip():
        errors.append(f"{prefix}.summary must be a non-empty string")
    else:
        sc = _sentence_count(summary)
        if sc > MAX_FRANCHISE_SENTENCES:
            errors.append(
                f"{prefix}.summary exceeds max {MAX_FRANCHISE_SENTENCES} sentences"
            )
    if blurb.get("confidence") not in CONFIDENCE_BANDS:
        errors.append(f"{prefix}.confidence must be Medium|Low")
    caveats = blurb.get("caveats")
    if not isinstance(caveats, list):
        errors.append(f"{prefix}.caveats must be a list")
    else:
        if len(caveats) > MAX_FRANCHISE_CAVEATS:
            errors.append(
                f"{prefix}.caveats exceeds max {MAX_FRANCHISE_CAVEATS}"
            )
        if not all(isinstance(c, str) for c in caveats):
            errors.append(f"{prefix}.caveats items must be strings")


def _validate_change_row(row: Any, index: int, errors: List[str]) -> None:
    prefix = f"what_changed.changes[{index}]"
    if not isinstance(row, dict):
        errors.append(f"{prefix} must be an object")
        return
    required = (
        "pick_number",
        "team_id",
        "real_player_id",
        "alt_player_id",
        "changed",
    )
    for key in required:
        if key not in row:
            errors.append(f"{prefix} missing {key}")
    if "pick_number" in row and row["pick_number"] not in (1, 2, 3):
        errors.append(f"{prefix}.pick_number must be 1|2|3")
    if "changed" in row and not isinstance(row["changed"], bool):
        errors.append(f"{prefix}.changed must be boolean")
