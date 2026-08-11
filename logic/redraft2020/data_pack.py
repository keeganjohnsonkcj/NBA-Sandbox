"""Load the static Redraft Lab: 2020 / NBA Sandbox data pack from local JSON."""

from __future__ import annotations

import json
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any, Dict, List, Optional


def default_data_root() -> Path:
    """Repo `data/` directory (static pack only — no live APIs)."""
    return Path(__file__).resolve().parents[2] / "data"


@dataclass
class DataPack:
    root: Path
    picks: List[Dict[str, Any]]
    reality_by_pick: Dict[int, Dict[str, Any]]
    curated_players: Dict[str, Dict[str, Any]]
    top3_teams: Dict[str, Dict[str, Any]]
    pack_meta: Dict[str, Any]
    franchise_by_id: Dict[str, Dict[str, Any]] = field(default_factory=dict)
    standings_by_season: Dict[str, Dict[str, Any]] = field(default_factory=dict)
    standings_meta: Dict[str, Any] = field(default_factory=dict)
    source_status: Dict[str, Any] = field(default_factory=dict)
    # Static knowledge layer — hand-authored model inputs, never live data.
    player_impact: Dict[str, Dict[str, Any]] = field(default_factory=dict)
    displacement: Dict[str, Dict[str, Any]] = field(default_factory=dict)
    team_fit_tags: Dict[str, Dict[str, Any]] = field(default_factory=dict)
    team_timelines: Dict[str, Dict[str, Any]] = field(default_factory=dict)
    standings_thresholds: Dict[str, Any] = field(default_factory=dict)
    draft_consensus: Dict[str, Any] = field(default_factory=dict)
    # Basketball Brain v1 — archetypes + team environments (explanation only).
    player_archetypes: Dict[str, Dict[str, Any]] = field(default_factory=dict)
    team_environments: Dict[str, Dict[str, Any]] = field(default_factory=dict)
    # Historical dependency graph for Lead Story Selector (erased-event candidates).
    historical_ripples: List[Dict[str, Any]] = field(default_factory=list)
    historical_ripples_by_player: Dict[str, List[Dict[str, Any]]] = field(
        default_factory=dict
    )
    # Results Brain v2 — time-scoped characterizations + dated editorial chains.
    editorial_context: List[Dict[str, Any]] = field(default_factory=list)
    editorial_context_by_player: Dict[str, List[Dict[str, Any]]] = field(
        default_factory=dict
    )
    editorial_context_by_team: Dict[str, List[Dict[str, Any]]] = field(
        default_factory=dict
    )
    editorial_context_by_domain: Dict[str, List[Dict[str, Any]]] = field(
        default_factory=dict
    )
    editorial_event_chains: List[Dict[str, Any]] = field(default_factory=list)
    editorial_event_chains_by_player: Dict[str, List[Dict[str, Any]]] = field(
        default_factory=dict
    )
    editorial_consequence_horizon: Dict[str, Any] = field(default_factory=dict)

    @property
    def curated_player_ids(self) -> set:
        return set(self.curated_players.keys())

    def team_name_for(self, team_id: str) -> str:
        for source in (self.top3_teams, self.franchise_by_id):
            row = source.get(team_id)
            if row and row.get("team_name"):
                return row["team_name"]
        return team_id

    def pick_slot(self, pick_number: int) -> Dict[str, Any]:
        for row in self.picks:
            if row["pick_number"] == pick_number:
                return row
        raise KeyError(f"No pick slot for {pick_number}")

    def reality(self, pick_number: int) -> Dict[str, Any]:
        return self.reality_by_pick[pick_number]

    def player_name(self, player_id: str) -> str:
        if player_id in self.curated_players:
            return self.curated_players[player_id]["name"]
        for row in self.reality_by_pick.values():
            if row["player_id"] == player_id:
                return row["player_name"]
        return player_id

    def conference_for(self, team_id: str) -> str:
        row = self.franchise_by_id.get(team_id) or {}
        conf = row.get("conference")
        if conf not in {"east", "west"}:
            raise KeyError(f"Missing conference for team_id={team_id}")
        return conf

    def standings_for(self, season_id: str) -> Dict[str, Any]:
        if season_id not in self.standings_by_season:
            raise KeyError(f"Missing standings for season {season_id}")
        return self.standings_by_season[season_id]


def _read_json(path: Path) -> Any:
    with path.open(encoding="utf-8") as f:
        return json.load(f)


def _read_optional(path: Path) -> Any:
    """Knowledge-layer files are additive: a missing file degrades, never crashes."""
    return _read_json(path) if path.exists() else None


def _index_by(rows: Any, key: str) -> Dict[str, Dict[str, Any]]:
    return {row[key]: row for row in (rows or []) if isinstance(row, dict) and row.get(key)}


def load_data_pack(data_root: Optional[Path] = None) -> DataPack:
    root = Path(data_root) if data_root else default_data_root()
    picks_doc = _read_json(root / "drafts" / "2020" / "picks.json")
    reality_doc = _read_json(root / "reality" / "2020" / "actual-draft.json")
    board_doc = _read_json(root / "players" / "2020" / "curated-board.json")
    teams_doc = _read_json(root / "teams" / "2020" / "top3-context.json")
    meta_path = root / "pack-meta.json"
    pack_meta = _read_json(meta_path) if meta_path.exists() else {}
    source_path = root / "sources" / "verification-notes.json"
    source_status = _read_json(source_path) if source_path.exists() else {}

    franchise_doc = _read_json(root / "teams" / "franchise-index.json")
    franchise_by_id = {t["team_id"]: t for t in franchise_doc["teams"]}

    standings_meta = {}
    standings_by_season: Dict[str, Dict[str, Any]] = {}
    seasons_path = root / "standings" / "seasons.json"
    if seasons_path.exists():
        standings_meta = _read_json(seasons_path)
        for season_id in standings_meta.get("horizon_seasons") or []:
            standings_by_season[season_id] = _read_json(
                root / "standings" / f"{season_id}.json"
            )

    reality_by_pick = {int(row["pick_number"]): row for row in reality_doc["picks"]}
    curated_players = {row["player_id"]: row for row in board_doc["players"]}
    top3_teams = {row["team_id"]: row for row in teams_doc["teams"]}

    impact_doc = _read_optional(root / "players" / "2020" / "impact-model.json") or {}
    displacement_doc = _read_optional(root / "players" / "2020" / "displacement.json") or {}
    fit_doc = _read_optional(root / "teams" / "2020" / "fit-tags.json") or {}
    timeline_doc = _read_optional(root / "teams" / "timeline-context.json") or {}
    consensus_doc = _read_optional(root / "drafts" / "2020" / "consensus.json") or {}
    archetypes_doc = _read_optional(root / "players" / "2020" / "archetypes.json") or {}
    environments_doc = _read_optional(root / "teams" / "2020" / "environments.json") or {}
    ripples_doc = _read_optional(root / "players" / "2020" / "historical-ripples.json") or {}
    historical_ripples = [
        row
        for row in (ripples_doc.get("events") or [])
        if isinstance(row, dict) and row.get("event_id") and row.get("player_id")
    ]
    historical_ripples_by_player: Dict[str, List[Dict[str, Any]]] = {}
    for row in historical_ripples:
        historical_ripples_by_player.setdefault(str(row["player_id"]), []).append(row)

    context_doc = _read_optional(root / "players" / "2020" / "editorial-context.json") or {}
    editorial_context = [
        row
        for row in (context_doc.get("records") or [])
        if isinstance(row, dict) and row.get("context_id")
    ]
    editorial_context_by_player: Dict[str, List[Dict[str, Any]]] = {}
    editorial_context_by_team: Dict[str, List[Dict[str, Any]]] = {}
    editorial_context_by_domain: Dict[str, List[Dict[str, Any]]] = {}
    for row in editorial_context:
        subject_type = str(row.get("subject_type") or "")
        subject_id = str(row.get("subject_id") or "")
        if subject_type == "player" and subject_id:
            editorial_context_by_player.setdefault(subject_id, []).append(row)
        for team_id in row.get("teams") or []:
            if team_id:
                editorial_context_by_team.setdefault(str(team_id), []).append(row)
        for domain in row.get("impact_domains") or []:
            if domain:
                editorial_context_by_domain.setdefault(str(domain), []).append(row)

    chains_doc = (
        _read_optional(root / "players" / "2020" / "editorial-event-chains.json") or {}
    )
    editorial_consequence_horizon = dict(chains_doc.get("editorial_horizon") or {})
    editorial_event_chains = [
        row
        for row in (chains_doc.get("chains") or [])
        if isinstance(row, dict) and row.get("chain_id") and row.get("trigger_player_id")
    ]
    from .editorial_brain import validate_editorial_event_chains

    chain_errors = validate_editorial_event_chains(editorial_event_chains)
    if chain_errors:
        raise ValueError(
            "editorial-event-chains failed chronology/public-copy validation:\n- "
            + "\n- ".join(chain_errors[:20])
        )
    editorial_event_chains_by_player: Dict[str, List[Dict[str, Any]]] = {}
    for row in editorial_event_chains:
        editorial_event_chains_by_player.setdefault(
            str(row["trigger_player_id"]), []
        ).append(row)

    thresholds_doc = _read_optional(root / "standings" / "thresholds.json") or {}
    if thresholds_doc:
        thresholds_doc = dict(thresholds_doc)
        thresholds_doc["seasons_by_id"] = {
            row["season_id"]: row
            for row in thresholds_doc.get("seasons") or []
            if row.get("season_id")
        }

    return DataPack(
        root=root,
        picks=list(picks_doc["picks"]),
        reality_by_pick=reality_by_pick,
        curated_players=curated_players,
        top3_teams=top3_teams,
        pack_meta=pack_meta,
        franchise_by_id=franchise_by_id,
        standings_by_season=standings_by_season,
        standings_meta=standings_meta,
        source_status=source_status,
        player_impact=_index_by(impact_doc.get("players"), "player_id"),
        displacement=_index_by(displacement_doc.get("players"), "player_id"),
        team_fit_tags=_index_by(fit_doc.get("teams"), "team_id"),
        team_timelines=_index_by(timeline_doc.get("teams"), "team_id"),
        standings_thresholds=thresholds_doc,
        draft_consensus=consensus_doc,
        player_archetypes=_index_by(archetypes_doc.get("players"), "player_id"),
        team_environments=_index_by(environments_doc.get("teams"), "team_id"),
        historical_ripples=historical_ripples,
        historical_ripples_by_player=historical_ripples_by_player,
        editorial_context=editorial_context,
        editorial_context_by_player=editorial_context_by_player,
        editorial_context_by_team=editorial_context_by_team,
        editorial_context_by_domain=editorial_context_by_domain,
        editorial_event_chains=editorial_event_chains,
        editorial_event_chains_by_player=editorial_event_chains_by_player,
        editorial_consequence_horizon=editorial_consequence_horizon,
    )
