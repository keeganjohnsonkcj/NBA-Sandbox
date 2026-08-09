#!/usr/bin/env python3
"""
Evaluate Lead Story Selector on curated counterfactual fixtures.

Prints an inspectable before/after-style report: the old drafting-team
impact-card headline vs the selected lead story, plus top candidates.

Usage:
  python3 tools/eval_lead_story.py
  python3 tools/eval_lead_story.py --json
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path
from typing import Any, Dict, List

REPO_ROOT = Path(__file__).resolve().parents[1]
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

from logic.redraft2020.data_pack import load_data_pack
from logic.redraft2020.displacement import build_displacement_section
from logic.redraft2020.lead_story import build_lead_story
from logic.redraft2020.league_fallout import build_league_fallout
from logic.redraft2020.pipeline import build_draft_diff_from_scenario
from logic.redraft2020.win_delta import build_standings_delta_section

FIXTURES: List[Dict[str, Any]] = [
    {
        "name": "Haliburton @ #2 (GSW) — two-franchise trade hinge",
        "expect": "erased Haliburton-for-Sabonis trade / IND+SAC paths",
        "scenario": {
            "scenario_id": "eval-hali-gsw",
            "selections": [
                {"pick_number": 1, "player_id": "anthony-edwards"},
                {"pick_number": 2, "player_id": "tyrese-haliburton"},
                {"pick_number": 3, "player_id": "lamelo-ball"},
            ],
        },
    },
    {
        "name": "Maxey @ #1 (MIN) — contender-adjacent star path removed",
        "expect": "Philadelphia loses Maxey path outranks local MIN bump",
        "scenario": {
            "scenario_id": "eval-maxey-min",
            "selections": [
                {"pick_number": 1, "player_id": "tyrese-maxey"},
                {"pick_number": 2, "player_id": "james-wiseman"},
                {"pick_number": 3, "player_id": "lamelo-ball"},
            ],
        },
    },
    {
        "name": "Bane @ #3 (CHA) — draft-night routing cascade",
        "expect": "Memphis Bane path / traded-pick routing",
        "scenario": {
            "scenario_id": "eval-bane-cha",
            "selections": [
                {"pick_number": 1, "player_id": "anthony-edwards"},
                {"pick_number": 2, "player_id": "james-wiseman"},
                {"pick_number": 3, "player_id": "desmond-bane"},
            ],
        },
    },
    {
        "name": "Top 3 reshuffle only — local lead is legitimate",
        "expect": "drafting-team story may lead (no outside ripples)",
        "scenario": {
            "scenario_id": "eval-local-shuffle",
            "selections": [
                {"pick_number": 1, "player_id": "lamelo-ball"},
                {"pick_number": 2, "player_id": "anthony-edwards"},
                {"pick_number": 3, "player_id": "james-wiseman"},
            ],
        },
    },
    {
        "name": "Hayes @ #2 — limited downstream history",
        "expect": "handles weak displacement without inventing drama",
        "scenario": {
            "scenario_id": "eval-hayes",
            "selections": [
                {"pick_number": 1, "player_id": "anthony-edwards"},
                {"pick_number": 2, "player_id": "killian-hayes"},
                {"pick_number": 3, "player_id": "lamelo-ball"},
            ],
        },
    },
]


def evaluate_fixture(fixture: Dict[str, Any]) -> Dict[str, Any]:
    pack = load_data_pack()
    scenario = fixture["scenario"]
    diff = build_draft_diff_from_scenario(scenario)
    standings = build_standings_delta_section(diff, pack)
    displacement = build_displacement_section(diff, pack)
    story = build_lead_story(diff, pack, standings, displacement)
    fallout = build_league_fallout(diff, pack, standings, displacement)

    cards = list(standings.get("impact_cards") or [])
    old_lead = cards[0]["headline"] if cards else "(no impact card)"
    lead = story.get("lead") or {}
    top = sorted(
        story.get("candidates") or [],
        key=lambda c: float(c.get("total_score") or 0),
        reverse=True,
    )[:5]
    return {
        "name": fixture["name"],
        "expect": fixture["expect"],
        "before_impact_card_headline": old_lead,
        "after_lead_headline": fallout.get("headline"),
        "lead": {
            "candidate_id": lead.get("candidate_id"),
            "category": lead.get("category"),
            "scope": lead.get("scope"),
            "certainty": lead.get("certainty"),
            "total_score": lead.get("total_score"),
            "invariant_applied": lead.get("invariant_applied"),
            "why_selected": lead.get("why_selected"),
            "causal_path": lead.get("causal_path"),
        },
        "top_candidates": [
            {
                "rank": i + 1,
                "candidate_id": c.get("candidate_id"),
                "headline": c.get("headline"),
                "scope": c.get("scope"),
                "category": c.get("category"),
                "certainty": c.get("certainty"),
                "total_score": c.get("total_score"),
                "penalties": [p.get("code") for p in (c.get("penalties") or [])],
            }
            for i, c in enumerate(top)
        ],
    }


def render_text(rows: List[Dict[str, Any]]) -> str:
    lines = ["# Lead Story Selector — evaluation report", ""]
    for row in rows:
        lines.append(f"## {row['name']}")
        lines.append(f"Expected concept: {row['expect']}")
        lines.append(f"Before (max impact_card): {row['before_impact_card_headline']}")
        lines.append(f"After  (lead story):      {row['after_lead_headline']}")
        lead = row["lead"]
        lines.append(
            "Lead meta: "
            f"scope={lead.get('scope')} category={lead.get('category')} "
            f"certainty={lead.get('certainty')} score={lead.get('total_score')} "
            f"invariant={lead.get('invariant_applied')}"
        )
        lines.append(f"Why: {lead.get('why_selected')}")
        lines.append("Top candidates:")
        for c in row["top_candidates"]:
            pens = ",".join(c["penalties"]) if c["penalties"] else "-"
            lines.append(
                f"  {c['rank']}. [{c['total_score']}] {c['headline']} "
                f"({c['scope']}/{c['category']}/{c['certainty']}; penalties={pens})"
            )
        lines.append("")
    return "\n".join(lines)


def main(argv: List[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--json", action="store_true", help="Emit JSON instead of text")
    parser.add_argument(
        "--out",
        type=Path,
        default=None,
        help="Optional path to write the report",
    )
    args = parser.parse_args(argv)
    rows = [evaluate_fixture(f) for f in FIXTURES]
    payload = render_text(rows) if not args.json else json.dumps(rows, indent=2)
    if args.out:
        args.out.parent.mkdir(parents=True, exist_ok=True)
        args.out.write_text(payload + ("\n" if not payload.endswith("\n") else ""), encoding="utf-8")
    print(payload)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
