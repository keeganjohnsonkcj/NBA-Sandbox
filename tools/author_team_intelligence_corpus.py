#!/usr/bin/env python3
"""
Author / rewrite Team Intelligence Pack team JSON + index from corpus builders.

Usage:
  python3 tools/author_team_intelligence_corpus.py
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
if str(REPO) not in sys.path:
    sys.path.insert(0, str(REPO))

from tools.team_intelligence_corpus import ALL_BUILDERS  # noqa: E402
from tools.team_intelligence_corpus.round1_sources import (  # noqa: E402
    FACTUAL_SOURCE_ENRICHMENTS,
    ROUND1_INTELLIGENCE_SOURCES,
)

OUT = REPO / "data" / "teams" / "intelligence"
TEAMS_DIR = OUT / "teams"


def _dumps(payload) -> str:
    return json.dumps(payload, indent=2, ensure_ascii=False) + "\n"


def _sync_round1_sources(source_status: dict) -> dict:
    """Merge Round 1 intelligence sources and factual enrichments into registry.

    Verification-event stamps (`accessed_date`, `url_verified_date`) on existing
    intelligence sources are preserved when the source id already exists, so
    ordinary corpus regeneration does not rewrite real verification dates.
    New source ids take dates from the authored Round 1 registry.
    """
    out = dict(source_status)
    existing = {
        str(row.get("id")): row
        for row in (source_status.get("intelligence_sources") or [])
        if isinstance(row, dict) and row.get("id")
    }
    merged_intel = []
    for row in ROUND1_INTELLIGENCE_SOURCES:
        item = dict(row)
        prior = existing.get(str(item.get("id") or ""))
        if prior:
            for field in ("accessed_date", "url_verified_date"):
                if prior.get(field):
                    item[field] = prior[field]
        merged_intel.append(item)
    out["intelligence_sources"] = merged_intel
    factual = [dict(row) for row in out.get("factual_sources") or [] if isinstance(row, dict)]
    for row in factual:
        sid = str(row.get("id") or "")
        enrich = FACTUAL_SOURCE_ENRICHMENTS.get(sid)
        if enrich:
            row.update(enrich)
    out["factual_sources"] = factual
    return out


def main() -> int:
    franchise = json.loads(
        (REPO / "data" / "teams" / "franchise-index.json").read_text(encoding="utf-8")
    )
    franchise_ids = [t["team_id"] for t in franchise["teams"]]
    missing = [tid for tid in franchise_ids if tid not in ALL_BUILDERS]
    extra = [tid for tid in ALL_BUILDERS if tid not in franchise_ids]
    if missing or extra:
        raise SystemExit(f"Builder coverage mismatch missing={missing} extra={extra}")

    source_path = REPO / "data" / "sources" / "verification-notes.json"
    source_status = json.loads(source_path.read_text(encoding="utf-8"))
    source_status = _sync_round1_sources(source_status)
    source_path.write_text(_dumps(source_status), encoding="utf-8")

    TEAMS_DIR.mkdir(parents=True, exist_ok=True)
    index_teams = []
    for team_id in franchise_ids:
        doc = ALL_BUILDERS[team_id]()
        path = TEAMS_DIR / f"{team_id}.json"
        path.write_text(_dumps(doc), encoding="utf-8")
        ident = doc["identity"]
        index_teams.append(
            {
                "team_id": team_id,
                "team_name": ident["team_name"],
                "conference": ident["conference"],
                "division": ident["division"],
                "research_depth": ident["research_depth"],
                "coverage_status": ident["coverage_status"],
                "starting_state_confidence": ident.get("starting_state_confidence"),
                "timeline_event_count": len(doc.get("timeline_events") or []),
                "human_context_count": len(doc.get("human_context") or []),
                "reaction_count": len(doc.get("reactions") or []),
                "hinge_count": len(doc.get("hinges") or []),
                "story_seed_count": len(doc.get("story_seeds") or []),
                "major_gaps": list(doc.get("major_gaps") or []),
                "path": f"teams/{team_id}.json",
            }
        )

    index = {
        "model_version": "team_intelligence_index_v1",
        "description": (
            "Coverage index for the 2020→2026 Team Intelligence Pack. "
            "Deep = Priority A research; skeleton = Priority B league context. "
            "Story seeds remain inactive until human calibration."
        ),
        "coverage_start": "2020-draft",
        "coverage_end": "2026-offseason",
        "priority_a_round1_count": sum(
            1 for r in index_teams if r["coverage_status"] == "priority_a_round1"
        ),
        "priority_a_scaffold_count": sum(
            1 for r in index_teams if r["coverage_status"] == "priority_a_scaffold"
        ),
        "priority_b_count": sum(
            1 for r in index_teams if r["coverage_status"] == "priority_b_league_context"
        ),
        "teams": index_teams,
    }
    (OUT / "index.json").write_text(_dumps(index), encoding="utf-8")
    print(f"Wrote {len(index_teams)} team records + index to {OUT}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
