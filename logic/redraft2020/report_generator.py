"""Schema-validated report generator (deterministic mock — no external LLM)."""

from __future__ import annotations

from pathlib import Path
from typing import Any, Dict, Optional

from .data_pack import load_data_pack
from .mock_report import build_mock_timeline_report
from .pipeline import build_draft_diff_from_scenario
from .report_schema import validate_timeline_report


GENERATOR_ID = "deterministic_mock_v1"


def generate_timeline_report_from_diff(
    diff: Dict[str, Any],
    data_root: Optional[Path] = None,
) -> Dict[str, Any]:
    """
    Build + validate a TimelineReport from a draft-diff result.

    Always returns an envelope:
      ok, report|None, validation{errors,warnings}, generator, draft_diff_ok
    """
    warnings = list((diff.get("validation") or {}).get("warnings") or [])

    if not diff.get("ok"):
        return {
            "ok": False,
            "generator": GENERATOR_ID,
            "draft_diff_ok": False,
            "report": None,
            "validation": {
                "errors": list(
                    (diff.get("validation") or {}).get("errors")
                    or ["Draft diff was not ok; cannot generate report."]
                ),
                "warnings": warnings,
            },
        }

    pack = load_data_pack(data_root)
    report = build_mock_timeline_report(diff, pack)
    ok, errors = validate_timeline_report(report)
    if not ok:
        return {
            "ok": False,
            "generator": GENERATOR_ID,
            "draft_diff_ok": True,
            "report": None,
            "invalid_report": report,
            "validation": {"errors": errors, "warnings": warnings},
        }

    return {
        "ok": True,
        "generator": GENERATOR_ID,
        "draft_diff_ok": True,
        "report": report,
        "validation": {"errors": [], "warnings": warnings},
    }


def build_timeline_report_from_scenario(
    raw_scenario: Dict[str, Any],
    data_root: Optional[Path] = None,
) -> Dict[str, Any]:
    """Scenario → draft diff → mock TimelineReport → schema validation."""
    diff = build_draft_diff_from_scenario(raw_scenario, data_root=data_root)
    return generate_timeline_report_from_diff(diff, data_root=data_root)
