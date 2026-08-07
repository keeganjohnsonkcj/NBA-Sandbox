"""
Starter script: look up Stephen Curry + Golden State Warriors,
fetch career stats and the active Warriors roster via nba_api.
"""

from __future__ import annotations

import time
from typing import Tuple

import pandas as pd
import requests
from nba_api.stats.endpoints import commonteamroster, playercareerstats
from nba_api.stats.library.http import NBAStatsHTTP
from nba_api.stats.static import players, teams

# ---------------------------------------------------------------------------
# Error prevention: realistic browser headers
# stats.nba.com often blocks default Python / bare requests User-Agents.
# Configure a shared session once so every endpoint call uses these headers.
# ---------------------------------------------------------------------------
NBA_HEADERS = {
    "Host": "stats.nba.com",
    "User-Agent": (
        "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) "
        "AppleWebKit/537.36 (KHTML, like Gecko) "
        "Chrome/131.0.0.0 Safari/537.36"
    ),
    "Accept": "application/json, text/plain, */*",
    "Accept-Language": "en-US,en;q=0.9",
    "Accept-Encoding": "gzip, deflate, br",
    "Connection": "keep-alive",
    "Origin": "https://www.nba.com",
    "Referer": "https://www.nba.com/",
    "Pragma": "no-cache",
    "Cache-Control": "no-cache",
    "Sec-Ch-Ua": '"Google Chrome";v="131", "Chromium";v="131", "Not_A Brand";v="24"',
    "Sec-Ch-Ua-Mobile": "?0",
    "Sec-Ch-Ua-Platform": '"macOS"',
    "Sec-Fetch-Dest": "empty",
    "Sec-Fetch-Mode": "cors",
    "Sec-Fetch-Site": "same-site",
}

# Seconds to wait between live API calls when looping (tune as needed).
REQUEST_DELAY_SECONDS = 0.6


def configure_nba_session() -> None:
    """Attach browser-like headers to nba_api's shared HTTP session."""
    session = requests.Session()
    session.headers.update(NBA_HEADERS)
    NBAStatsHTTP.set_session(session)


def lookup_ids() -> Tuple[int, int]:
    """Resolve Player ID and Team ID from nba_api static dictionaries (no HTTP)."""
    curry_matches = players.find_players_by_full_name("Stephen Curry")
    if not curry_matches:
        raise RuntimeError("Could not find player: Stephen Curry")

    warriors_matches = teams.find_teams_by_full_name("Golden State Warriors")
    if not warriors_matches:
        raise RuntimeError("Could not find team: Golden State Warriors")

    player_id = curry_matches[0]["id"]
    team_id = warriors_matches[0]["id"]
    print(f"Stephen Curry Player ID: {player_id}")
    print(f"Golden State Warriors Team ID: {team_id}")
    return player_id, team_id


def fetch_curry_career_summary(player_id: int) -> pd.DataFrame:
    """Career regular-season totals by season: SEASON_ID, GP, PTS."""
    career = playercareerstats.PlayerCareerStats(
        player_id=player_id,
        headers=NBA_HEADERS,
        timeout=60,
    )
    # Season-by-season regular season totals
    season_totals = career.get_data_frames()[0]

    summary = season_totals[["SEASON_ID", "GP", "PTS"]].copy()
    summary = summary.rename(
        columns={
            "SEASON_ID": "season",
            "GP": "games_played",
            "PTS": "points",
        }
    )
    return summary


def fetch_warriors_roster(team_id: int, season: str = "2025-26") -> pd.DataFrame:
    """Active roster for the given team / season."""
    roster = commonteamroster.CommonTeamRoster(
        team_id=team_id,
        season=season,
        # league_id_nullable='00' avoids empty / KeyError responses on recent seasons
        league_id_nullable="00",
        headers=NBA_HEADERS,
        timeout=60,
    )
    return roster.get_data_frames()[0]


def main() -> None:
    configure_nba_session()

    player_id, team_id = lookup_ids()

    # --- Live API call #1: career stats ------------------------------------
    # If you expand this into a loop over many players, sleep *between* calls:
    #   time.sleep(REQUEST_DELAY_SECONDS)
    career_df = fetch_curry_career_summary(player_id)
    print("\nStephen Curry — career regular-season totals by season")
    print(career_df.to_string(index=False))
    print(
        f"\nCareer totals → "
        f"games: {int(career_df['games_played'].sum())}, "
        f"points: {int(career_df['points'].sum())}, "
        f"seasons: {len(career_df)}"
    )

    # --- Rate-limit placeholder between sequential live requests -----------
    # NBA's firewall is sensitive to burst traffic. Keep a short pause when
    # chaining endpoints, and always pause inside any for-loop over IDs:
    #
    #   for player_id in player_ids:
    #       fetch_...(player_id)
    #       time.sleep(REQUEST_DELAY_SECONDS)  # 0.5–1.0s is a safe starting point
    #
    time.sleep(REQUEST_DELAY_SECONDS)

    # --- Live API call #2: Warriors roster ---------------------------------
    roster_df = fetch_warriors_roster(team_id)
    print("\nGolden State Warriors — active roster")
    print(roster_df.to_string(index=False))


if __name__ == "__main__":
    main()
