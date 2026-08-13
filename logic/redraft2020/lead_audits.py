"""
Pure builders for Results Brain lead-distribution and board-calibration audits.

Unit tests exercise these in memory / temp dirs. Repository artifacts are written
only by `tools/build_lead_audits.py` (or an explicit quality-gate step).
"""

from __future__ import annotations

import re
from collections import Counter
from typing import Any, Dict, List, Optional, Sequence, Tuple

from .data_pack import DataPack, load_data_pack
from .displacement import build_displacement_section
from .lead_story import build_lead_story
from .pipeline import build_draft_diff_from_scenario
from .scenario_cache import decode_document, load_scenario_cache
from .win_delta import build_standings_delta_section

MAXEY_AUDIT_CASES: List[Tuple[str, List[Dict[str, Any]]]] = [
    (
        "min-1-weak",
        [
            {"pick_number": 1, "player_id": "tyrese-maxey"},
            {"pick_number": 2, "player_id": "james-wiseman"},
            {"pick_number": 3, "player_id": "lamelo-ball"},
        ],
    ),
    (
        "min-1-medium",
        [
            {"pick_number": 1, "player_id": "tyrese-maxey"},
            {"pick_number": 2, "player_id": "onyeka-okongwu"},
            {"pick_number": 3, "player_id": "lamelo-ball"},
        ],
    ),
    (
        "min-1-major",
        [
            {"pick_number": 1, "player_id": "tyrese-maxey"},
            {"pick_number": 2, "player_id": "tyrese-haliburton"},
            {"pick_number": 3, "player_id": "desmond-bane"},
        ],
    ),
    (
        "gsw-2-weak",
        [
            {"pick_number": 1, "player_id": "anthony-edwards"},
            {"pick_number": 2, "player_id": "tyrese-maxey"},
            {"pick_number": 3, "player_id": "lamelo-ball"},
        ],
    ),
    (
        "gsw-2-medium",
        [
            {"pick_number": 1, "player_id": "onyeka-okongwu"},
            {"pick_number": 2, "player_id": "tyrese-maxey"},
            {"pick_number": 3, "player_id": "lamelo-ball"},
        ],
    ),
    (
        "gsw-2-major",
        [
            {"pick_number": 1, "player_id": "tyrese-haliburton"},
            {"pick_number": 2, "player_id": "tyrese-maxey"},
            {"pick_number": 3, "player_id": "desmond-bane"},
        ],
    ),
    (
        "cha-3-weak",
        [
            {"pick_number": 1, "player_id": "anthony-edwards"},
            {"pick_number": 2, "player_id": "james-wiseman"},
            {"pick_number": 3, "player_id": "tyrese-maxey"},
        ],
    ),
    (
        "cha-3-medium",
        [
            {"pick_number": 1, "player_id": "anthony-edwards"},
            {"pick_number": 2, "player_id": "devin-vassell"},
            {"pick_number": 3, "player_id": "tyrese-maxey"},
        ],
    ),
    (
        "cha-3-major",
        [
            {"pick_number": 1, "player_id": "desmond-bane"},
            {"pick_number": 2, "player_id": "tyrese-haliburton"},
            {"pick_number": 3, "player_id": "tyrese-maxey"},
        ],
    ),
    (
        "min-1-bane-co",
        [
            {"pick_number": 1, "player_id": "tyrese-maxey"},
            {"pick_number": 2, "player_id": "james-wiseman"},
            {"pick_number": 3, "player_id": "desmond-bane"},
        ],
    ),
    (
        "gsw-2-edwards-ball",
        [
            {"pick_number": 1, "player_id": "anthony-edwards"},
            {"pick_number": 2, "player_id": "tyrese-maxey"},
            {"pick_number": 3, "player_id": "lamelo-ball"},
        ],
    ),
    (
        "cha-3-halliburton-okongwu",
        [
            {"pick_number": 1, "player_id": "tyrese-haliburton"},
            {"pick_number": 2, "player_id": "onyeka-okongwu"},
            {"pick_number": 3, "player_id": "tyrese-maxey"},
        ],
    ),
]

BANE_AUDIT_CASES: List[Tuple[str, List[Dict[str, Any]]]] = [
    (
        "bane-gsw-gold-c",
        [
            {"pick_number": 1, "player_id": "anthony-edwards"},
            {"pick_number": 2, "player_id": "desmond-bane"},
            {"pick_number": 3, "player_id": "lamelo-ball"},
        ],
    ),
    (
        "bane-gsw-halliburton",
        [
            {"pick_number": 1, "player_id": "tyrese-haliburton"},
            {"pick_number": 2, "player_id": "desmond-bane"},
            {"pick_number": 3, "player_id": "lamelo-ball"},
        ],
    ),
    (
        "bane-gsw-okongwu",
        [
            {"pick_number": 1, "player_id": "onyeka-okongwu"},
            {"pick_number": 2, "player_id": "desmond-bane"},
            {"pick_number": 3, "player_id": "lamelo-ball"},
        ],
    ),
    (
        "bane-min-removed-gsw-upgrade",
        [
            {"pick_number": 1, "player_id": "desmond-bane"},
            {"pick_number": 2, "player_id": "tyrese-haliburton"},
            {"pick_number": 3, "player_id": "lamelo-ball"},
        ],
    ),
    (
        "bane-cha-removed-gsw-upgrade",
        [
            {"pick_number": 1, "player_id": "anthony-edwards"},
            {"pick_number": 2, "player_id": "tyrese-haliburton"},
            {"pick_number": 3, "player_id": "desmond-bane"},
        ],
    ),
    (
        "bane-compete-maxey",
        [
            {"pick_number": 1, "player_id": "tyrese-maxey"},
            {"pick_number": 2, "player_id": "desmond-bane"},
            {"pick_number": 3, "player_id": "lamelo-ball"},
        ],
    ),
    (
        "bane-compete-edwards-lamelo",
        [
            {"pick_number": 1, "player_id": "anthony-edwards"},
            {"pick_number": 2, "player_id": "desmond-bane"},
            {"pick_number": 3, "player_id": "lamelo-ball"},
        ],
    ),
    (
        "bane-compete-halliburton",
        [
            {"pick_number": 1, "player_id": "tyrese-haliburton"},
            {"pick_number": 2, "player_id": "desmond-bane"},
            {"pick_number": 3, "player_id": "deni-avdija"},
        ],
    ),
]


def build_lead_distribution_audit(cache: Dict[str, Any]) -> Dict[str, Any]:
    """Return lead-class / lead-id counts from a loaded scenario cache document."""
    roots = cache["encoding"]["roots"]
    class_counts: Counter = Counter()
    id_counts: Counter = Counter()
    for root in roots:
        envelope = decode_document(cache["encoding"], root)
        report = (envelope or {}).get("report") or {}
        lead = (
            ((report.get("league_fallout") or {}).get("lead_story") or {}).get("lead")
            or {}
        )
        class_counts[str(lead.get("candidate_class") or "unknown")] += 1
        id_counts[str(lead.get("candidate_id") or "unknown")] += 1
    return {
        "scenario_count": len(roots),
        "lead_class_counts": dict(class_counts.most_common()),
        "lead_id_counts": dict(id_counts.most_common(20)),
        "maxey_projection_leads": id_counts.get(
            "editorial-chain:maxey-philadelphia-lebron-2026", 0
        ),
        "maxey_leads": id_counts.get(
            "editorial-chain:maxey-philadelphia-lebron-2026", 0
        ),
        "bane_rivalry_leads": id_counts.get(
            "editorial-chain:bane-warriors-grizzlies-rivalry-personality", 0
        ),
        "gsw_bane_bridge_leads": id_counts.get(
            "editorial-chain:gsw-bane-two-era-bridge", 0
        ),
        "haliburton_identity_braid_leads": id_counts.get(
            "editorial-chain:haliburton-trade-indiana-identity-braid", 0
        ),
        "edwards_identity_leads": id_counts.get(
            "editorial-chain:edwards-minnesota-franchise-identity", 0
        ),
        # Legacy alias: rivalry chain only (not GSW–Bane bridge).
        "bane_leads": id_counts.get(
            "editorial-chain:bane-warriors-grizzlies-rivalry-personality", 0
        ),
    }


def _story_for_selections(
    selections: Sequence[Dict[str, Any]],
    *,
    scenario_id: str,
    pack: Optional[DataPack] = None,
) -> Dict[str, Any]:
    pack = pack or load_data_pack()
    scenario = {"scenario_id": scenario_id, "selections": list(selections)}
    diff = build_draft_diff_from_scenario(scenario)
    standings = build_standings_delta_section(diff, pack)
    displacement = build_displacement_section(diff, pack)
    return build_lead_story(diff, pack, standings, displacement)


def build_board_calibration_audit(
    cases: Optional[Sequence[Tuple[str, List[Dict[str, Any]]]]] = None,
    *,
    pack: Optional[DataPack] = None,
) -> List[Dict[str, Any]]:
    """Return board-relative Maxey/Bane calibration rows (no diversity quotas)."""
    pack = pack or load_data_pack()
    case_list = list(cases) if cases is not None else (MAXEY_AUDIT_CASES + BANE_AUDIT_CASES)
    rows: List[Dict[str, Any]] = []
    for label, selections in case_list:
        story = _story_for_selections(selections, scenario_id=label, pack=pack)
        lead = story["lead"]
        scored = [c for c in story["candidates"] if c.get("lead_eligible", True)]
        scored_sorted = sorted(
            scored,
            key=lambda c: (
                -float(c.get("total_score") or 0),
                c.get("candidate_id") or "",
            ),
        )
        runner = scored_sorted[1] if len(scored_sorted) > 1 else {}
        lead_score = float(lead.get("total_score") or 0)
        runner_score = float(runner.get("total_score") or 0)
        hero = lead.get("hero_package") or {}
        holes = hero.get("rabbit_holes") or []
        first_hole = holes[0] if holes else {}
        drafting_context = (
            f"{first_hole.get('title') or ''}: {first_hole.get('summary') or ''}".strip(
                ": "
            )
            or (hero.get("impact_summary") or "")
        )
        package_blob = (
            f"{hero.get('impact_summary')} {first_hole.get('title')} "
            f"{first_hole.get('summary')}"
        )
        rows.append(
            {
                "scenario": label,
                "lead_id": lead.get("candidate_id"),
                "lead_score": round(lead_score, 2),
                "runner_up_id": runner.get("candidate_id"),
                "runner_up_score": round(runner_score, 2),
                "margin": round(lead_score - runner_score, 2),
                "declaration": hero.get("declaration"),
                "drafting_team_context": drafting_context[:280],
                "league_consequence": (hero.get("impact_summary") or "")[:180],
                "furthest_year": (hero.get("time_span") or {}).get("end_year"),
                "terminal_claim_tier": hero.get("terminal_claim_tier"),
                "board_specific": bool(
                    re.search(
                        r"minnesota|charlotte|golden state|wiseman|edwards|lamelo|memphis",
                        package_blob,
                        re.I,
                    )
                ),
            }
        )
    return rows


def default_audit_dir(data_root: Optional[Any] = None):
    from pathlib import Path

    from .data_pack import default_data_root

    root = Path(data_root) if data_root else default_data_root()
    return root / "generated" / "redraft2020"
