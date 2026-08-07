"""
Starter script: query Sports Reference via sportsipy across NBA / NFL / NCAAB.

RATE LIMIT (critical)
---------------------
Sports Reference caps automated traffic at ~20 requests per minute.
Exceeding that can get your IP temporarily banned.

This script enforces a 4–5 second pause *between every network-backed call*
via ``rate_limited()`` / ``pause_between_requests()``. At 5 seconds you stay
around 12 requests/min — comfortably under the 20/min ceiling.

What counts as a "request"?
  - Teams(), Schedule(), Boxscore(), Roster() each hit sports-reference.com
  - Roster(slim=False) fetches the roster page *plus* one page per player
  - Schedule.dataframe_extended / Game.boxscore fetch one page per game

Always sleep between those constructors/properties — never burst them in a loop.
"""

from __future__ import annotations

import random
import time
from typing import Callable, Iterable, List, Optional, TypeVar

import pandas as pd

from sportsipy.nba.boxscore import Boxscore as NbaBoxscore
from sportsipy.nba.roster import Roster as NbaRoster
from sportsipy.nba.teams import Teams as NbaTeams
from sportsipy.ncaab.schedule import Schedule as NcaabSchedule
from sportsipy.nfl.teams import Teams as NflTeams

# ---------------------------------------------------------------------------
# Rate-limit configuration
# ---------------------------------------------------------------------------
# 20 requests/minute ⇒ absolute floor of 3.0s between calls.
# 4.0–5.0s keeps you ~12–15 req/min with headroom for retries / page weight.
MIN_DELAY_SECONDS = 4.0
MAX_DELAY_SECONDS = 5.0

T = TypeVar("T")


def pause_between_requests(
    min_seconds: float = MIN_DELAY_SECONDS,
    max_seconds: float = MAX_DELAY_SECONDS,
) -> float:
    """
    Force a 4–5 second delay before the next Sports Reference hit.

    Call this *before every* sportsipy constructor or property that triggers
    an HTTP fetch (Teams, Schedule, Boxscore, Roster, player pages, etc.).

    A small random jitter makes traffic look less robotic than a fixed sleep.
    Returns the actual sleep duration for logging.
    """
    delay = random.uniform(min_seconds, max_seconds)
    print(f"  … rate-limit pause {delay:.2f}s (stay under 20 req/min)")
    time.sleep(delay)
    return delay


def rate_limited(fn: Callable[[], T], label: str = "") -> T:
    """
    Wrapper: pause, then run ``fn`` (which should perform one sportsipy fetch).

    Usage::

        teams = rate_limited(lambda: NbaTeams(), label="NBA Teams()")
    """
    if label:
        print(f"\n→ Fetching: {label}")
    pause_between_requests()
    return fn()


def rate_limited_loop(items: Iterable[T], label: str = "") -> Iterable[T]:
    """
    Yield items one-by-one, sleeping between iterations.

    Use when each loop body issues its own Sports Reference request::

        for game in rate_limited_loop(schedule, label="boxscores"):
            box = NbaBoxscore(game.boxscore_index)  # HTTP
            ...
    """
    first = True
    for item in items:
        if not first:
            if label:
                print(f"  … next item in loop: {label}")
            pause_between_requests()
        first = False
        yield item


# ---------------------------------------------------------------------------
# League examples
# ---------------------------------------------------------------------------


def example_nba_teams() -> List[tuple]:
    """
    NBA: list all teams for the current / most recent season.
    Prints each team's name and abbreviation.
    """
    # NbaTeams() → 1 HTTP request (league season page)
    teams = rate_limited(lambda: NbaTeams(), label="NBA Teams() — most recent season")

    rows = []
    print("\nNBA teams (name / abbreviation)")
    print("-" * 40)
    for team in teams:
        # Iterating Teams does not issue extra HTTP calls; data is already loaded.
        print(f"  {team.name:30s}  {team.abbreviation}")
        rows.append((team.name, team.abbreviation))
    print(f"\nTotal teams: {len(rows)}")
    return rows


def example_nfl_team_record(abbr: str = "DET") -> None:
    """
    NFL: pull one team's seasonal info (default: Detroit Lions) and print record.
    """
    # NflTeams() → 1 HTTP request; teams(abbr) looks up the already-loaded object
    teams = rate_limited(lambda: NflTeams(), label=f"NFL Teams() — lookup {abbr}")
    lions = teams(abbr)

    print(f"\nNFL team summary — {lions.name} ({lions.abbreviation})")
    print("-" * 40)
    print(f"  Wins:            {lions.wins}")
    print(f"  Losses:          {lions.losses}")
    print(f"  Win percentage:  {lions.win_percentage}")
    # Optional: full season stats as a one-row DataFrame
    print("\n  Season stats DataFrame:")
    print(lions.dataframe.to_string())


def example_ncaab_schedule(team_slug: str = "purdue") -> None:
    """
    NCAAB: pull a college team's schedule and loop through game dates.

    College abbreviations are lowercase school slugs (e.g. 'purdue', 'duke',
    'kansas') — not the 3-letter codes used by NBA/NFL.
    """
    # Schedule(...) → 1 HTTP request for the season schedule page
    schedule = rate_limited(
        lambda: NcaabSchedule(team_slug),
        label=f"NCAAB Schedule('{team_slug}')",
    )

    print(f"\nNCAAB schedule dates — {team_slug}")
    print("-" * 40)
    # Looping the Schedule iterates in-memory Game objects (no extra HTTP).
    # If you later call game.boxscore or schedule.dataframe_extended, THAT
    # triggers one request per game — wrap those with rate_limited_loop().
    for i, game in enumerate(schedule, start=1):
        print(f"  {i:3d}. {game.date}")
    print(f"\nTotal games listed: {i}")


# ---------------------------------------------------------------------------
# Data export → Pandas DataFrame
# ---------------------------------------------------------------------------


def export_boxscore_dataframe(boxscore_uri: str = "201710310LAL") -> Optional[pd.DataFrame]:
    """
    Fetch an NBA game boxscore and return it as a Pandas DataFrame.

    ``boxscore_uri`` format is typically YYYYMMDD0AAA (date + home abbr),
    e.g. '201710310LAL' for Lakers home game on 2017-10-31.
    Find URIs from a Schedule's ``boxscore_index`` / ``dataframe`` column.
    """
    game = rate_limited(
        lambda: NbaBoxscore(boxscore_uri),
        label=f"NBA Boxscore('{boxscore_uri}')",
    )
    df = game.dataframe
    if df is None:
        print("  No boxscore DataFrame returned (game may be missing / unparsed).")
        return None

    print(f"\nBoxscore DataFrame — {boxscore_uri}")
    print("-" * 40)
    # Wide frame: show a small, readable slice of common columns if present
    preferred = [
        c
        for c in (
            "away_name",
            "home_name",
            "away_points",
            "home_points",
            "away_field_goal_percentage",
            "home_field_goal_percentage",
            "away_assists",
            "home_assists",
        )
        if c in df.columns
    ]
    view = df[preferred] if preferred else df
    print(view.to_string())
    print(f"\n  Full frame shape: {df.shape[0]} row(s) × {df.shape[1]} columns")
    return df


def export_roster_dataframe(
    team_abbr: str = "GSW",
    year: Optional[str] = None,
) -> pd.DataFrame:
    """
    Fetch an NBA roster and convert it to a Pandas DataFrame.

    Uses ``slim=True`` so sportsipy only scrapes the team roster page once
    (names + player IDs). ``slim=False`` would request every player's page —
    for a 15–18 man roster that is 16–19 HTTP hits; you MUST pause between
    those if you expand this example.
    """
    roster = rate_limited(
        lambda: NbaRoster(team_abbr, year=year, slim=True),
        label=f"NBA Roster('{team_abbr}', slim=True)",
    )

    # slim=True → dict {player_id: player_name}
    df = pd.DataFrame(
        [{"player_id": pid, "name": name} for pid, name in roster.players.items()]
    ).sort_values("name").reset_index(drop=True)

    print(f"\nRoster DataFrame — {team_abbr}" + (f" ({year})" if year else " (most recent)"))
    print("-" * 40)
    print(df.to_string(index=False))
    print(f"\n  Coach: {roster.coach}")
    print(f"  Players: {len(df)}")

    # --- Optional pattern for FULL per-player stats (rate-limited) ---------
    # from sportsipy.nba.roster import Player
    #
    # frames = []
    # for player_id in rate_limited_loop(df["player_id"], label="Player pages"):
    #     player = Player(player_id)          # 1 HTTP request each
    #     if player.dataframe is not None:
    #         frames.append(player.dataframe)
    # full_stats = pd.concat(frames) if frames else pd.DataFrame()

    return df


# ---------------------------------------------------------------------------
# Main
# ---------------------------------------------------------------------------


def main() -> None:
    print("=" * 60)
    print("sportsipy starter — Sports Reference examples")
    print(f"Rate limit: sleep {MIN_DELAY_SECONDS}–{MAX_DELAY_SECONDS}s between fetches")
    print("           (Sports Reference max ≈ 20 requests / minute)")
    print("=" * 60)

    # 1) NBA teams
    example_nba_teams()

    # 2) NFL team record
    example_nfl_team_record("DET")

    # 3) NCAAB schedule dates
    example_ncaab_schedule("purdue")

    # 4) Export helpers → DataFrames
    export_boxscore_dataframe("201710310LAL")
    export_roster_dataframe("GSW")

    print("\nDone. Remember: pause 4–5s before every Sports Reference request.")


if __name__ == "__main__":
    main()
