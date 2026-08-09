"""
Redraft Lab: 2020 — scenario builder, draft diff, schema-validated mock reports,
and transparent standings fallout.

No UI framework here. No live APIs. No external LLM. No simulation engine.
"""

from .assumptions import get_assumption_manifesto
from .basketball_brain import (
    BRAIN_MODEL_ID,
    build_basketball_brain_section,
    explain_pick_swap,
)
from .data_pack import DataPack, load_data_pack
from .displacement import build_displacement_section
from .draft_diff import compute_draft_diff
from .knowledge import knowledge_status
from .lead_story import build_lead_story
from .league_fallout import build_league_fallout
from .pipeline import build_draft_diff_from_scenario
from .reality_vs_rewrite import BOARD_MODEL as REALITY_VS_REWRITE_MODEL
from .reality_vs_rewrite import build_reality_vs_rewrite
from .report_generator import (
    build_timeline_report_from_scenario,
    generate_timeline_report_from_diff,
)
from .report_schema import validate_timeline_report
from .scenario import ValidationResult, validate_top3_scenario
from .scenario_cache import (
    CACHE_VERSION,
    SCENARIO_KEY_FORMAT,
    board_player_ids,
    build_scenario_cache,
    default_cache_path,
    envelope_for,
    envelope_for_key,
    load_scenario_cache,
    parse_scenario_key,
    scenario_key,
)
from .scenario_landscape import (
    LANDSCAPE_VERSION,
    build_scenario_landscape,
    default_landscape_path,
    load_scenario_landscape,
)

__all__ = [
    "BRAIN_MODEL_ID",
    "CACHE_VERSION",
    "DataPack",
    "LANDSCAPE_VERSION",
    "REALITY_VS_REWRITE_MODEL",
    "SCENARIO_KEY_FORMAT",
    "ValidationResult",
    "board_player_ids",
    "build_basketball_brain_section",
    "build_displacement_section",
    "build_draft_diff_from_scenario",
    "build_lead_story",
    "build_league_fallout",
    "build_reality_vs_rewrite",
    "build_scenario_cache",
    "build_scenario_landscape",
    "build_timeline_report_from_scenario",
    "compute_draft_diff",
    "default_cache_path",
    "default_landscape_path",
    "envelope_for",
    "envelope_for_key",
    "explain_pick_swap",
    "generate_timeline_report_from_diff",
    "get_assumption_manifesto",
    "knowledge_status",
    "load_data_pack",
    "load_scenario_cache",
    "load_scenario_landscape",
    "parse_scenario_key",
    "scenario_key",
    "validate_timeline_report",
    "validate_top3_scenario",
]
