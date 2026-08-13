#!/usr/bin/env python3
"""
Editorial calibration report for Lead Story Selector (lead_story_v2).

Generates ~30 representative 2020 Top 3 scenarios, records inspectable ranking
details, representation gaps, and a ranking audit. Does not tune weights.

Usage:
  python3 tools/calibrate_lead_story.py
  python3 tools/calibrate_lead_story.py --out data/generated/redraft2020/lead-story-calibration.md
"""

from __future__ import annotations

import argparse
import json
import sys
from collections import Counter
from pathlib import Path
from typing import Any, Dict, List, Optional, Sequence, Tuple

REPO_ROOT = Path(__file__).resolve().parents[1]
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

from logic.redraft2020.data_pack import load_data_pack
from logic.redraft2020.displacement import build_displacement_section
from logic.redraft2020.lead_story import CANDIDATE_CLASSES, build_lead_story
from logic.redraft2020.league_fallout import build_league_fallout
from logic.redraft2020.pipeline import build_draft_diff_from_scenario
from logic.redraft2020.win_delta import build_standings_delta_section

HUMAN_COLUMNS = """
| Verdict (Gold / Good / Correct but boring / Wrong lead / Unsupported) |  |
| Send-to-a-friend score (1–5) |  |
| Most important actual consequence |  |
| Better lead angle |  |
| Missing historical fact or dependency |  |
| Certainty correction |  |
| Notes |  |
""".strip()


def _sel(p1: str, p2: str, p3: str, sid: str) -> Dict[str, Any]:
    return {
        "scenario_id": sid,
        "selections": [
            {"pick_number": 1, "player_id": p1},
            {"pick_number": 2, "player_id": p2},
            {"pick_number": 3, "player_id": p3},
        ],
    }


# Curated ~30 scenarios spanning the requested editorial coverage.
CALIBRATION_SET: List[Dict[str, Any]] = [
    {
        "id": "C01",
        "bucket": "famous_downstream_trade",
        "label": "GSW drafts Haliburton #2 (Edwards/LaMelo hold)",
        "why_included": "Famous multi-team trade hinge vs Warriors runway language",
        "scenario": _sel(
            "anthony-edwards", "tyrese-haliburton", "lamelo-ball", "cal-hali-gsw"
        ),
    },
    {
        "id": "C02",
        "bucket": "patrick_williams_case",
        "label": "CHA drafts Patrick Williams #3 instead of LaMelo",
        "why_included": "Primary editorial calibration case — franchise centerpiece vs Bulls extension/cap",
        "scenario": _sel(
            "anthony-edwards", "james-wiseman", "patrick-williams", "cal-williams-cha"
        ),
    },
    {
        "id": "C03",
        "bucket": "franchise_loses_star",
        "label": "MIN drafts LaMelo #1 — Edwards leaves Minnesota",
        "why_included": "Franchise loses the star it actually drafted",
        "scenario": _sel(
            "lamelo-ball", "james-wiseman", "anthony-edwards", "cal-lamelo-min"
        ),
    },
    {
        "id": "C04",
        "bucket": "franchise_loses_star",
        "label": "CHA drafts Edwards #3 — Hornets lose LaMelo",
        "why_included": "Strong local franchise-identity loss",
        "scenario": _sel(
            "james-wiseman", "lamelo-ball", "anthony-edwards", "cal-edwards-cha"
        ),
    },
    {
        "id": "C05",
        "bucket": "homegrown_star_path",
        "label": "MIN drafts Maxey #1",
        "why_included": "Contender-adjacent star path removed from Philadelphia",
        "scenario": _sel(
            "tyrese-maxey", "james-wiseman", "lamelo-ball", "cal-maxey-min"
        ),
    },
    {
        "id": "C06",
        "bucket": "draft_night_routing",
        "label": "CHA drafts Bane #3",
        "why_included": "Draft-night routing chain (Memphis)",
        "scenario": _sel(
            "anthony-edwards", "james-wiseman", "desmond-bane", "cal-bane-cha"
        ),
    },
    {
        "id": "C07",
        "bucket": "draft_night_routing",
        "label": "GSW drafts Bane #2",
        "why_included": "Famous effect vs dynasty-window framing competition",
        "scenario": _sel(
            "anthony-edwards", "desmond-bane", "lamelo-ball", "cal-bane-gsw"
        ),
    },
    {
        "id": "C08",
        "bucket": "weak_ripple",
        "label": "GSW drafts Hayes #2",
        "why_included": "Weak/negative-outcome-avoided ripple; local may deserve lead",
        "scenario": _sel(
            "anthony-edwards", "killian-hayes", "lamelo-ball", "cal-hayes-gsw"
        ),
    },
    {
        "id": "C09",
        "bucket": "local_proper_lead",
        "label": "Top 3 reshuffle only (LaMelo/Edwards/Wiseman)",
        "why_included": "No outside pull — drafting-team improvement can correctly lead",
        "scenario": _sel(
            "lamelo-ball", "anthony-edwards", "james-wiseman", "cal-local-shuffle"
        ),
    },
    {
        "id": "C10",
        "bucket": "obscure_multi_team",
        "label": "MIN drafts Nesmith #1",
        "why_included": "Technically multi-team / traded path, less famous than Haliburton",
        "scenario": _sel(
            "aaron-nesmith", "james-wiseman", "lamelo-ball", "cal-nesmith-min"
        ),
    },
    {
        "id": "C11",
        "bucket": "medium_downstream",
        "label": "GSW drafts Avdija #2",
        "why_included": "Named trade path, medium significance",
        "scenario": _sel(
            "anthony-edwards", "deni-avdija", "lamelo-ball", "cal-avdija-gsw"
        ),
    },
    {
        "id": "C12",
        "bucket": "extension_path",
        "label": "CHA drafts Vassell #3",
        "why_included": "Original-team extension / builder piece removed",
        "scenario": _sel(
            "anthony-edwards", "james-wiseman", "devin-vassell", "cal-vassell-cha"
        ),
    },
    {
        "id": "C13",
        "bucket": "warriors_window",
        "label": "GSW drafts Maxey #2",
        "why_included": "Dynasty/window framing vs Sixers star-path erasure",
        "scenario": _sel(
            "anthony-edwards", "tyrese-maxey", "lamelo-ball", "cal-maxey-gsw"
        ),
    },
    {
        "id": "GOLD_A",
        "bucket": "results_brain_v2",
        "label": "Hali / Maxey / Bane — Maxey→Philly→LeBron spine",
        "why_included": "Results Brain v2 gold: dated organizational projection must beat cascade restatement",
        "scenario": _sel(
            "tyrese-haliburton",
            "tyrese-maxey",
            "desmond-bane",
            "cal-gold-a-maxey-lebron",
        ),
    },
    {
        "id": "GOLD_D",
        "bucket": "results_brain_v2",
        "label": "Okongwu / Vassell / Avdija complementary Top 3",
        "why_included": "Results Brain v2 gold: structural incentive consequence, no belittling copy",
        "scenario": _sel(
            "onyeka-okongwu",
            "devin-vassell",
            "deni-avdija",
            "cal-gold-d-complementary",
        ),
    },
    {
        "id": "C14",
        "bucket": "warriors_window",
        "label": "GSW drafts Haliburton #2, CHA takes Williams",
        "why_included": "Multiple competitive leads: trade hinge + Charlotte identity + Bulls contract",
        "scenario": _sel(
            "anthony-edwards",
            "tyrese-haliburton",
            "patrick-williams",
            "cal-hali-williams",
        ),
    },
    {
        "id": "C15",
        "bucket": "multiple_competitive",
        "label": "MIN Maxey, GSW Haliburton, CHA Bane",
        "why_included": "Three strong outside ripples compete",
        "scenario": _sel(
            "tyrese-maxey", "tyrese-haliburton", "desmond-bane", "cal-triple-ripple"
        ),
    },
    {
        "id": "C16",
        "bucket": "avoided_underperformer",
        "label": "MIN drafts Hayes #1",
        "why_included": "Team avoiding an underperforming developmental pick",
        "scenario": _sel(
            "killian-hayes", "james-wiseman", "lamelo-ball", "cal-hayes-min"
        ),
    },
    {
        "id": "C17",
        "bucket": "low_ripple",
        "label": "GSW drafts Okoro #2",
        "why_included": "Weak historical ripple / replaceable role",
        "scenario": _sel(
            "anthony-edwards", "isaac-okoro", "lamelo-ball", "cal-okoro-gsw"
        ),
    },
    {
        "id": "C18",
        "bucket": "low_ripple",
        "label": "CHA drafts Okongwu #3",
        "why_included": "Limited downstream; Charlotte identity loss may dominate",
        "scenario": _sel(
            "anthony-edwards", "james-wiseman", "onyeka-okongwu", "cal-okongwu-cha"
        ),
    },
    {
        "id": "C19",
        "bucket": "certain_local_vs_speculative",
        "label": "Reality board (baseline)",
        "why_included": "No meaningful rewrite — baseline control",
        "scenario": _sel(
            "anthony-edwards", "james-wiseman", "lamelo-ball", "cal-reality"
        ),
    },
    {
        "id": "C20",
        "bucket": "star_into_top3",
        "label": "CHA drafts Haliburton #3",
        "why_included": "Star into Top 3; Hornets identity vs Pacers/Kings hinge",
        "scenario": _sel(
            "anthony-edwards", "james-wiseman", "tyrese-haliburton", "cal-hali-cha"
        ),
    },
    {
        "id": "C21",
        "bucket": "star_into_top3",
        "label": "MIN drafts Haliburton #1",
        "why_included": "Star into #1; Edwards path vs Haliburton trade hinge",
        "scenario": _sel(
            "tyrese-haliburton", "james-wiseman", "lamelo-ball", "cal-hali-min"
        ),
    },
    {
        "id": "C22",
        "bucket": "franchise_identity",
        "label": "Wiseman to Charlotte, LaMelo to GSW, Edwards holds",
        "why_included": "Identity swaps without outside high-tier pull",
        "scenario": _sel(
            "anthony-edwards", "lamelo-ball", "james-wiseman", "cal-lamelo-gsw"
        ),
    },
    {
        "id": "C23",
        "bucket": "cap_flexibility_case",
        "label": "GSW drafts Williams #2",
        "why_included": "Extension/cap flexibility without Charlotte losing LaMelo",
        "scenario": _sel(
            "anthony-edwards", "patrick-williams", "lamelo-ball", "cal-williams-gsw"
        ),
    },
    {
        "id": "C24",
        "bucket": "secondary_scoring",
        "label": "CHA drafts Cole Anthony #3",
        "why_included": "Low-tier path removal vs Charlotte identity",
        "scenario": _sel(
            "anthony-edwards", "james-wiseman", "cole-anthony", "cal-anthony-cha"
        ),
    },
    {
        "id": "C25",
        "bucket": "rotation_downstream",
        "label": "MIN drafts Toppin #1",
        "why_included": "Downstream rotation path (Indiana) — obscure multi-team",
        "scenario": _sel(
            "obi-toppin", "james-wiseman", "lamelo-ball", "cal-toppin-min"
        ),
    },
    {
        "id": "C26",
        "bucket": "strong_local_outcome",
        "label": "Edwards to GSW, Wiseman to MIN, LaMelo holds",
        "why_included": "Strong local / window outcomes; no outside pull",
        "scenario": _sel(
            "james-wiseman", "anthony-edwards", "lamelo-ball", "cal-edwards-gsw"
        ),
    },
    {
        "id": "C27",
        "bucket": "multiple_competitive",
        "label": "Maxey #1, Bane #2, Williams #3",
        "why_included": "Homegrown star + routing + extension/cap compete",
        "scenario": _sel(
            "tyrese-maxey", "desmond-bane", "patrick-williams", "cal-maxey-bane-williams"
        ),
    },
    {
        "id": "C28",
        "bucket": "famous_vs_obscure",
        "label": "Avdija #1, Nesmith #2, Okoro #3",
        "why_included": "Mostly medium/low ripples; tests over-promotion of multi-team labels",
        "scenario": _sel(
            "deni-avdija", "aaron-nesmith", "isaac-okoro", "cal-medium-pack"
        ),
    },
    {
        "id": "C29",
        "bucket": "warriors_window",
        "label": "GSW drafts Vassell #2",
        "why_included": "Repeated Warriors/window framing risk vs Spurs builder piece",
        "scenario": _sel(
            "anthony-edwards", "devin-vassell", "lamelo-ball", "cal-vassell-gsw"
        ),
    },
    {
        "id": "C30",
        "bucket": "patrick_williams_variant",
        "label": "LaMelo #1, Haliburton #2, Williams #3",
        "why_included": "Charlotte still loses LaMelo? No — LaMelo at MIN; CHA gets Williams; Hali hinge present",
        "scenario": _sel(
            "lamelo-ball", "tyrese-haliburton", "patrick-williams", "cal-lamelo-hali-williams"
        ),
    },
    {
        "id": "C31",
        "bucket": "localized_roster_consequence",
        "label": "CHA drafts Okoro #3",
        "why_included": "Likely weak outside story; identity loss may be the whole story",
        "scenario": _sel(
            "anthony-edwards", "james-wiseman", "isaac-okoro", "cal-okoro-cha"
        ),
    },
    {
        "id": "C32",
        "bucket": "whole_board_cascade",
        "label": "Bane #1, Haliburton #2, Maxey #3",
        "why_included": (
            "Human-reviewed whole-board cascade case — connected surface impact "
            "beats any single consequence; do not solve via the Bane/Haliburton 0.06 gap"
        ),
        "scenario": _sel(
            "desmond-bane",
            "tyrese-haliburton",
            "tyrese-maxey",
            "cal-bane-hali-maxey",
        ),
    },
]


def _dims_line(dims: Dict[str, Any]) -> str:
    order = (
        "historical_divergence",
        "causal_reach",
        "fan_relevance",
        "specificity",
        "surprise",
        "franchise_identity",
        "confidence",
        "novelty",
    )
    parts = []
    for k in order:
        if k not in dims:
            continue
        val = dims.get(k)
        if isinstance(val, (int, float)):
            parts.append(f"{k}={float(val):.2f}")
        else:
            parts.append(f"{k}={val}")
    return ", ".join(parts) if parts else "(none)"


def _adj_line(items: Sequence[Dict[str, Any]], kind: str) -> str:
    if not items:
        return f"None ({kind})"
    return "; ".join(f"{i.get('code')} ({i.get('amount')})" for i in items)


def _score(val: Any) -> str:
    try:
        return f"{float(val):.2f}"
    except (TypeError, ValueError):
        return str(val)


def evaluate_case(case: Dict[str, Any]) -> Dict[str, Any]:
    pack = load_data_pack()
    scenario = case["scenario"]
    diff = build_draft_diff_from_scenario(scenario)
    standings = build_standings_delta_section(diff, pack)
    displacement = build_displacement_section(diff, pack)
    story = build_lead_story(diff, pack, standings, displacement)
    fallout = build_league_fallout(diff, pack, standings, displacement)

    lead = story.get("lead") or {}
    ranked = sorted(
        story.get("candidates") or [],
        key=lambda c: float(c.get("total_score") or 0),
        reverse=True,
    )
    next_four = [c for c in ranked if c.get("candidate_id") != lead.get("candidate_id")][
        :4
    ]
    selections = [
        f"#{s['pick_number']} {s['player_id']}" for s in scenario["selections"]
    ]
    return {
        "id": case["id"],
        "bucket": case["bucket"],
        "label": case["label"],
        "why_included": case["why_included"],
        "selections": selections,
        "headline": fallout.get("headline") or lead.get("headline"),
        "summary": (lead.get("summary") or "").strip(),
        "category": lead.get("category"),
        "candidate_class": lead.get("candidate_class"),
        "certainty": lead.get("certainty"),
        "scope": lead.get("scope"),
        "causal_path": lead.get("causal_path"),
        "total_score": lead.get("total_score"),
        "dimensions": lead.get("dimensions") or {},
        "bonuses": lead.get("bonuses") or [],
        "penalties": lead.get("penalties") or [],
        "invariant_applied": bool(
            story.get("invariant_applied") or lead.get("invariant_applied")
        ),
        "selection_notes": lead.get("selection_notes") or [],
        "why_selected": lead.get("why_selected"),
        "next_four": next_four,
        "all_candidates": ranked,
        "representation_gaps": story.get("representation_gaps") or [],
        "result_kind": fallout.get("result_kind"),
    }


def _class_coverage(rows: Sequence[Dict[str, Any]]) -> Dict[str, Dict[str, Any]]:
    seen: Dict[str, List[str]] = {c: [] for c in CANDIDATE_CLASSES}
    for row in rows:
        for cand in row.get("all_candidates") or []:
            cls = cand.get("candidate_class") or ""
            if cls in seen and row["id"] not in seen[cls]:
                seen[cls].append(row["id"])
            # Heuristic mapping from category/source text when class unset.
            cat = cand.get("category") or ""
            mapping = {
                "downstream_trade": "downstream_trade_erased",
                "traded_pick_cascade": "draft_night_routing_changes",
                "avoided_contract": "bad_draft_or_extension_avoided",
                "cap_flexibility": "cap_flexibility_from_avoided_contract",
                "negative_outcome_avoided": "negative_outcome_avoided",
                "contender_window": "contender_window_changes",
                "immediate_fit": "local_roster_fit_is_biggest_story",
            }
            mapped = mapping.get(cat)
            if mapped and row["id"] not in seen[mapped]:
                seen[mapped].append(row["id"])
            if cand.get("franchise_defining") and row["id"] not in seen[
                "franchise_era_or_identity_disappears"
            ]:
                seen["franchise_era_or_identity_disappears"].append(row["id"])
            if (
                cand.get("scope") == "drafting_team"
                and cand.get("peak_win_delta", 0)
                and int(cand.get("peak_win_delta") or 0) > 0
                and row["id"] not in seen["franchise_gains_different_star"]
            ):
                seen["franchise_gains_different_star"].append(row["id"])
            if (
                cand.get("scope") == "drafting_team"
                and "lose their franchise identity" in (cand.get("headline") or "").lower()
                and row["id"] not in seen["franchise_loses_drafted_star"]
            ):
                seen["franchise_loses_drafted_star"].append(row["id"])
        if row.get("result_kind") == "baseline" or (
            row.get("scope") == "drafting_team"
            and not any(
                c.get("scope") == "league" and int(c.get("significance") or 0) >= 6
                for c in row.get("all_candidates") or []
            )
        ):
            if row["id"] not in seen["localized_roster_consequence"]:
                seen["localized_roster_consequence"].append(row["id"])

    # Hard gap: displaced player landing elsewhere is locked out.
    coverage = {}
    for cls, ids in seen.items():
        if cls == "displaced_player_lands_elsewhere":
            coverage[cls] = {
                "status": "cannot_represent",
                "examples": [],
                "note": "Blocked by stay-with-drafter; do not invent alternate destinations.",
            }
        elif ids:
            coverage[cls] = {
                "status": "represented",
                "examples": ids[:6],
                "note": "",
            }
        else:
            coverage[cls] = {
                "status": "gap",
                "examples": [],
                "note": "No calibration scenario currently emits this class.",
            }
    return coverage


def ranking_audit(rows: Sequence[Dict[str, Any]]) -> List[str]:
    """Identify structural biases without tuning."""
    notes: List[str] = []
    leads = [r for r in rows if r.get("result_kind") != "baseline"]
    cat_counts = Counter(r.get("category") for r in leads)
    scope_counts = Counter(r.get("scope") for r in leads)
    multi_leads = sum(1 for r in leads if any(
        (c.get("candidate_id") == r.get("headline") and False)  # placeholder
        for c in []
    ))
    # Count leads whose winning candidate is multi_team / named historical hinge.
    multi_team_wins = 0
    named_ripple_wins = 0
    local_wins = 0
    franchise_local_wins = 0
    invariant_hits = 0
    speculative_near_misses = 0
    named_bonus_wins = 0
    for r in leads:
        lead_cand = next(
            (
                c
                for c in r.get("all_candidates") or []
                if c.get("headline") == r.get("headline")
            ),
            None,
        )
        if not lead_cand:
            lead_cand = (r.get("all_candidates") or [None])[0]
        if not lead_cand:
            continue
        if lead_cand.get("multi_team"):
            multi_team_wins += 1
        if lead_cand.get("source") == "historical_ripple" and lead_cand.get("named_event"):
            named_ripple_wins += 1
        if any(
            b.get("code") == "named_certain_historical_event"
            for b in (lead_cand.get("bonuses") or [])
        ):
            named_bonus_wins += 1
        if lead_cand.get("scope") == "drafting_team":
            local_wins += 1
            if lead_cand.get("franchise_defining") or lead_cand.get("category") == (
                "franchise_turning_point"
            ):
                franchise_local_wins += 1
        if r.get("invariant_applied"):
            invariant_hits += 1
        # Speculative high-drama near top
        for c in (r.get("all_candidates") or [])[:3]:
            if c.get("certainty") == "speculative" and float(c.get("total_score") or 0) > 40:
                speculative_near_misses += 1
                break

    n = max(1, len(leads))
    notes.append(
        f"Lead category mix among {len(leads)} material scenarios: "
        + ", ".join(f"{k}={v}" for k, v in cat_counts.most_common())
    )
    notes.append(
        f"Lead scope mix: "
        + ", ".join(f"{k}={v}" for k, v in scope_counts.most_common())
    )
    notes.append(
        f"Multi-team candidates won the lead in {multi_team_wins}/{len(leads)} "
        f"material scenarios ({100 * multi_team_wins / n:.0f}%)."
    )
    notes.append(
        f"Named historical-ripple events won in {named_ripple_wins}/{len(leads)} "
        f"({100 * named_ripple_wins / n:.0f}%)."
    )
    notes.append(
        f"Leads carrying the +8 `named_certain_historical_event` bonus: "
        f"{named_bonus_wins}/{len(leads)}."
    )
    notes.append(
        f"Drafting-team leads: {local_wins}/{len(leads)}; "
        f"of those, franchise-identity locals: {franchise_local_wins}."
    )
    notes.append(
        f"Invariant applied in {invariant_hits}/{len(leads)} material scenarios."
    )
    notes.append(
        f"Scenarios with a speculative candidate in the top 3 by score: "
        f"{speculative_near_misses}."
    )

    # Structural risk flags (for human review — not auto-fixes).
    if named_ripple_wins / n >= 0.45:
        notes.append(
            "AUDIT FLAG: Named historical hinges win often. Confirm this reflects "
            "true consequence strength, not residual favoritism from the "
            "`named_certain_historical_event` +8 bonus or reach scoring."
        )
    if multi_team_wins / n >= 0.55:
        notes.append(
            "AUDIT FLAG: Multi-team results win frequently. Check whether "
            "`causal_reach` (team-count and multi_team bump) is doing too much work "
            "versus fan relevance / franchise identity."
        )
    if local_wins / n <= 0.15:
        notes.append(
            "AUDIT FLAG: Drafting-team effects rarely lead. Verify they are not "
            "still suppressed by generic-local penalties or divergence down-weighting "
            "when they are the most important story."
        )
    williams = next((r for r in rows if r["id"] == "C02"), None)
    if williams:
        runner = (williams.get("all_candidates") or [None, None])[1]
        if (
            "extension" in (williams.get("headline") or "").lower()
            and runner
            and "franchise identity" in (runner.get("headline") or "").lower()
        ):
            notes.append(
                "AUDIT FLAG: Franchise-identity local loss may be undervalued — in C02 "
                "the Williams extension outranked “Hornets lose their franchise identity "
                "engine.” Human label needed before any weight change."
            )
    hayes = next((r for r in rows if r["id"] == "C08"), None)
    if hayes and "hayes" in (hayes.get("headline") or "").lower():
        notes.append(
            "AUDIT FLAG: Weak negative-outcome-avoided story led in C08 (Hayes). "
            "Likely over-promoted by named-certain +8 / surprise scoring relative to "
            "fan relevance — mark Wrong lead or Correct but boring if you agree."
        )
    # Cap flexibility overstatement check
    cap_leads = [
        r
        for r in leads
        if r.get("category") == "cap_flexibility"
        or "flexibility" in (r.get("headline") or "").lower()
    ]
    if cap_leads:
        notes.append(
            "AUDIT FLAG: Cap-flexibility language led in "
            + ", ".join(r["id"] for r in cap_leads)
            + ". Confirm certainty is not overstated and speculative free-agent "
            "success did not sneak into the lead."
        )
    else:
        notes.append(
            "Cap-flexibility candidates did not win any lead in this set "
            "(good if they remain supporting/strong_inference only)."
        )

    avoided = [r for r in leads if r.get("category") in {"avoided_contract", "negative_outcome_avoided"}]
    if not avoided:
        notes.append(
            "AUDIT FLAG: Avoided bad contracts / negative outcomes never led. "
            "May be undervalued — or correctly weaker than identity/trade hinges. Needs human labels."
        )

    # Compare CHA-Williams case specifically.
    if williams:
        notes.append(
            "Patrick Williams case (C02) lead: "
            f"“{williams.get('headline')}” "
            f"(category={williams.get('category')}, certainty={williams.get('certainty')}, "
            f"score={_score(williams.get('total_score'))}, "
            f"invariant={williams.get('invariant_applied')})."
        )
        tops = ", ".join(
            f"{_score(c.get('total_score'))}:{c.get('headline')}"
            for c in (williams.get("all_candidates") or [])[:5]
        )
        notes.append(f"C02 top candidates: {tops}")

    notes.append(
        "Invariant semantics in this build: generic local runway/window copy is "
        "removed from contention only when a clearly stronger, well-supported "
        "alternative exists. League-wide/multi-team is NOT an automatic winner."
    )
    notes.append(
        "Category multipliers are neutralized (all 1.0) for this calibration pass. "
        "Do not retune until human Gold/Good/Wrong labels are collected."
    )
    return notes


def render_markdown(rows: List[Dict[str, Any]]) -> str:
    coverage = _class_coverage(rows)
    audit = ranking_audit(rows)
    lines: List[str] = []
    lines.append("# Lead Story Selector — Editorial Calibration Report")
    lines.append("")
    lines.append("**Status:** Awaiting human labels — do not tune from this file yet.")
    lines.append("**Model:** `lead_story_v2`")
    lines.append(
        "**Governing question:** What is the most important and compelling piece of "
        "recognizable NBA reality that changes in this scenario?"
    )
    lines.append("")
    lines.append("## Product principle (corrected)")
    lines.append("")
    lines.append(
        "The selector must compare all defensible consequences and choose the most "
        "consequential, specific, surprising, recognizable, and fan-relevant change. "
        "It must **not** systematically favor erased trades, multi-team reach, "
        "league-wide scope, drafting-team improvement, or franchise-identity stories."
    )
    lines.append("")
    lines.append(
        "Invariant meaning used here: *a generic local improvement cannot beat a "
        "clearly stronger, well-supported consequence.* It does **not** mean every "
        "league-wide candidate beats every local candidate."
    )
    lines.append("")
    lines.append("## Candidate-class coverage")
    lines.append("")
    lines.append("| Class | Status | Example scenarios | Note |")
    lines.append("|---|---|---|---|")
    for cls in CANDIDATE_CLASSES:
        info = coverage[cls]
        examples = ", ".join(info["examples"]) if info["examples"] else "—"
        lines.append(
            f"| `{cls}` | {info['status']} | {examples} | {info['note'] or '—'} |"
        )
    lines.append("")
    lines.append("## Ranking audit (pre-label)")
    lines.append("")
    for note in audit:
        lines.append(f"- {note}")
    lines.append("")
    lines.append("## Scenario dossier")
    lines.append("")
    lines.append(
        f"n = {len(rows)} scenarios. Human-review columns are blank for labeling."
    )
    lines.append("")

    for row in rows:
        lines.append(f"### {row['id']} — {row['label']}")
        lines.append("")
        lines.append(f"- **Bucket:** {row['bucket']}")
        lines.append(f"- **Why included:** {row['why_included']}")
        lines.append(f"- **Counterfactual selection:** {', '.join(row['selections'])}")
        lines.append(f"- **Selected lead headline:** {row['headline']}")
        explanation = row["summary"] or row.get("why_selected") or ""
        if explanation:
            # One-sentence reader-facing explanation preference.
            sentence = explanation.split(". ")[0].rstrip(".") + "."
            lines.append(f"- **Reader-facing explanation:** {sentence}")
        lines.append(f"- **Consequence category:** `{row.get('category')}`")
        if row.get("candidate_class"):
            lines.append(f"- **Candidate class:** `{row.get('candidate_class')}`")
        lines.append(f"- **Certainty:** `{row.get('certainty')}`")
        lines.append(f"- **Scope:** `{row.get('scope')}`")
        lines.append(f"- **Full causal path:** {row.get('causal_path') or '—'}")
        lines.append(
            f"- **Lead score:** {_score(row.get('total_score'))} "
            f"(components: {_dims_line(row.get('dimensions') or {})})"
        )
        lines.append(f"- **Bonuses:** {_adj_line(row.get('bonuses') or [], 'bonus')}")
        lines.append(
            f"- **Penalties:** {_adj_line(row.get('penalties') or [], 'penalty')}"
        )
        lines.append(
            f"- **Ranking invariant affected result:** "
            f"{'yes — ' + '; '.join(row.get('selection_notes') or []) if row.get('invariant_applied') else 'no'}"
        )
        lines.append("- **Next four candidate stories:**")
        if row.get("next_four"):
            for i, c in enumerate(row["next_four"], 1):
                lines.append(
                    f"  {i}. **{_score(c.get('total_score'))}** — {c.get('headline')} "
                    f"(`{c.get('category')}` / `{c.get('certainty')}` / "
                    f"`{c.get('scope')}`)"
                )
                lines.append(
                    f"     components: {_dims_line(c.get('dimensions') or {})}; "
                    f"bonuses: {_adj_line(c.get('bonuses') or [], 'bonus')}; "
                    f"penalties: {_adj_line(c.get('penalties') or [], 'penalty')}"
                )
        else:
            lines.append("  (none)")
        gaps = row.get("representation_gaps") or []
        if gaps:
            lines.append("- **Stories current data could not represent:**")
            for g in gaps:
                lines.append(
                    f"  - `{g.get('class')}` ({g.get('status')}): {g.get('note')}"
                )
        else:
            lines.append(
                "- **Stories current data could not represent:** none flagged for this scenario"
            )
        lines.append("")
        lines.append("**Human review**")
        lines.append("")
        lines.append(HUMAN_COLUMNS)
        lines.append("")

    lines.append("## Recurring editorial weaknesses to watch while labeling")
    lines.append("")
    lines.append(
        "1. **Historical-hinge gravity** — named trade/routing erasures are highly "
        "specific and often deserve to win, but the +8 named-event bonus can make "
        "them sticky even when a local franchise-identity loss is the real story."
    )
    lines.append(
        "2. **Reach via entity count** — `causal_reach` rewards more teams/players; "
        "obscure multi-team paths can look “bigger” than a singular famous local loss."
    )
    lines.append(
        "3. **Generic runway suppression** — necessary for Warriors/window spam, but "
        "can over-penalize legitimate contention-window leads when that truly is the story."
    )
    lines.append(
        "4. **Cap optimism** — avoided contracts can create flexibility candidates; "
        "successful spending/contention upgrades must stay speculative and non-lead."
    )
    lines.append(
        "5. **Stay-with-drafter silence** — alternate destinations for unselected real "
        "Top 3 stars (e.g. where LaMelo goes if Charlotte takes Williams) cannot be invented."
    )
    lines.append(
        "6. **Contracts ignored by MVP assumptions** — only authored ripple rows make "
        "extensions/cap stories compete; absence is a data gap, not a judgment that they do not matter."
    )
    lines.append("")
    lines.append("## Next step")
    lines.append("")
    lines.append(
        "Fill the human-review columns. Do **not** retune weights, invariants, or "
        "category multipliers until Gold/Good/Wrong labels exist for this set."
    )
    lines.append("")
    return "\n".join(lines)


def main(argv: Optional[Sequence[str]] = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--out",
        type=Path,
        default=REPO_ROOT
        / "data"
        / "generated"
        / "redraft2020"
        / "lead-story-calibration.md",
    )
    parser.add_argument(
        "--json-out",
        type=Path,
        default=REPO_ROOT
        / "data"
        / "generated"
        / "redraft2020"
        / "lead-story-calibration.json",
    )
    args = parser.parse_args(list(argv) if argv is not None else None)

    rows = [evaluate_case(case) for case in CALIBRATION_SET]
    md = render_markdown(rows)
    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(md if md.endswith("\n") else md + "\n", encoding="utf-8")
    print(f"Wrote {args.out} ({len(rows)} scenarios)")

    if args.json_out:
        serializable = []
        for row in rows:
            slim = dict(row)
            # Keep JSON actionable but smaller than full envelopes.
            slim["next_four"] = [
                {
                    "candidate_id": c.get("candidate_id"),
                    "headline": c.get("headline"),
                    "category": c.get("category"),
                    "certainty": c.get("certainty"),
                    "scope": c.get("scope"),
                    "total_score": c.get("total_score"),
                    "dimensions": c.get("dimensions"),
                    "bonuses": c.get("bonuses"),
                    "penalties": c.get("penalties"),
                }
                for c in row.get("next_four") or []
            ]
            slim["all_candidates"] = [
                {
                    "candidate_id": c.get("candidate_id"),
                    "headline": c.get("headline"),
                    "category": c.get("category"),
                    "candidate_class": c.get("candidate_class"),
                    "certainty": c.get("certainty"),
                    "scope": c.get("scope"),
                    "total_score": c.get("total_score"),
                    "multi_team": c.get("multi_team"),
                    "source": c.get("source"),
                    "significance": c.get("significance"),
                }
                for c in row.get("all_candidates") or []
            ]
            serializable.append(slim)
        args.json_out.parent.mkdir(parents=True, exist_ok=True)
        args.json_out.write_text(
            json.dumps(serializable, indent=2) + "\n", encoding="utf-8"
        )
        print(f"Wrote {args.json_out}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
