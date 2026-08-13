"""Scaffold Priority A packs for non-Round1 teams awaiting Round 2 research."""

from __future__ import annotations

from typing import Callable, Dict, List

from .common import CLAIM, event, identity, pack, priority, reaction

S_DRAFT = "nba-2020-draft-results"
S_BREF = "basketball-reference-2020-draft"

SCAFFOLD_DIMS = {
    "schema_completeness": "complete",
    "factual_timeline_depth": "thin",
    "human_organizational_depth": "thin",
    "reaction_diversity": "thin",
    "source_specificity": "moderate",
    "causal_hinge_readiness": "thin",
    "calibration_readiness": "not_ready",
}


def _scaffold(
    *,
    team_id: str,
    team_name: str,
    conference: str,
    division: str,
    phase: str,
    direction: str,
    cores: List[str],
    coach: str,
    fos: List[str],
    needs: List[str],
    style: str,
    draft_assets: str,
    events: List[dict],
    reaction_note: str,
) -> dict:
    gaps = [
        "Awaiting Round 2 research — scaffold only",
        "Human context, hinges, and multi-source reactions not yet authored",
        "Do not use as lead evidence until deep pack replaces this scaffold",
    ]
    return pack(
        identity_doc=identity(
            team_id=team_id,
            team_name=team_name,
            conference=conference,
            division=division,
            research_depth="scaffold",
            coverage_status="priority_a_scaffold",
            competitive_phase_2020=phase,
            organizational_direction_2020=direction,
            core_players_2020=cores,
            coach_2020=coach,
            decision_makers_2020=fos,
            public_roster_priorities=[
                priority(CLAIM["char"], direction, [S_DRAFT], "Low")
            ],
            draft_assets_and_constraints=draft_assets,
            immediate_basketball_needs=needs,
            team_identity_style={**priority(CLAIM["char"], style, [S_DRAFT], "Low")},
            locker_room_foundation={
                **priority(
                    CLAIM["inf"],
                    "Scaffold coverage only — organizational culture not yet researched.",
                    [S_DRAFT],
                    "Low",
                )
            },
            starting_state_confidence="Low",
            major_gaps=gaps,
        ),
        timeline_events=events,
        human_context=[],
        hinges=[],
        reactions=[
            reaction(
                reaction_id=f"{team_id}-scaffold-placeholder",
                source_ids=[S_DRAFT, S_BREF],
                author_or_person="Draft-record baseline",
                outlet="NBA.com / Basketball-Reference",
                publication_date="2020-11-18",
                teams=[team_id],
                players=[],
                event_ids=[events[0]["event_id"]] if events else [],
                audience_lane="draft_scouting",
                reaction_timing="draft_night",
                position=reaction_note,
                sentiment="neutral_context",
                confidence="Low",
                content_modes=["scouting"],
                consensus_label="representative_anecdote",
                paraphrase=reaction_note,
                why_it_matters="Placeholder until Round 2 reaction research.",
                usage_limitations="Scaffold only — not lead support.",
            )
        ],
        story_seeds=[],
        major_gaps=gaps,
        coverage_dimensions=SCAFFOLD_DIMS,
        notes="Priority A scaffold — awaiting Round 2 deep research.",
    )


def chicago() -> dict:
    tid = "chicago-bulls"
    return _scaffold(
        team_id=tid, team_name="Chicago Bulls", conference="east", division="Central",
        phase="retooling", direction="Convert veteran talent into a real East playoff identity.",
        cores=["name:zach-lavine", "name:coby-white"], coach="Billy Donovan",
        fos=["Artūras Karnišovas"], needs=["Two-way wing", "Defensive identity"],
        style="Star-scoring Bulls searching for complementary two-way culture.",
        draft_assets="No 2020 Top 3 pick.",
        events=[
            event(
                event_id="chi-2020-draft-patrick-williams-4", date="2020-11-18", year=2020, season_id="2020-21",
                event_type="draft_selection", teams=[tid], players=["patrick-williams"],
                description="Chicago selects Patrick Williams at No. 4 overall.",
                source_ids=[S_DRAFT, S_BREF], claim_tier=CLAIM["fact"], certainty="certain",
                impact_domains=["draft_path"], lead_eligibility="support_only",
            ),
            event(
                event_id="chi-2021-vucevic-trade", date="2021-03-25", year=2021, season_id="2020-21",
                event_type="trade", teams=[tid], players=["name:nikola-vucevic", "name:zach-lavine"],
                description="Bulls acquire Vucevic, signaling a Lavine-centered playoff push.",
                source_ids=[S_DRAFT], claim_tier=CLAIM["fact"], certainty="certain",
                required_prior_event_id="chi-2020-draft-patrick-williams-4",
                impact_domains=["contender_window"], lead_eligibility="inactive_support_only",
            ),
        ],
        reaction_note="Scaffold: Bulls entered 2020-21 retooling around Lavine with lottery-adjacent youth.",
    )


def cleveland() -> dict:
    tid = "cleveland-cavaliers"
    return _scaffold(
        team_id=tid, team_name="Cleveland Cavaliers", conference="east", division="Central",
        phase="rebuilding", direction="Continue post-LeBron rebuild with defensive young core.",
        cores=["name:collin-sexton", "name:darius-garland"], coach="J.B. Bickerstaff",
        fos=["Koby Altman"], needs=["Wing defense", "Frontcourt"], style="Young defensive rebuild.",
        draft_assets="Owned 2020 No. 5 pick (Okoro).",
        events=[
            event(
                event_id="cle-2020-draft-okoro-5", date="2020-11-18", year=2020, season_id="2020-21",
                event_type="draft_selection", teams=[tid], players=["isaac-okoro"],
                description="Cleveland selects Isaac Okoro at No. 5 overall.",
                source_ids=[S_DRAFT, S_BREF], claim_tier=CLAIM["fact"], certainty="certain",
                impact_domains=["draft_path"], lead_eligibility="support_only",
            ),
        ],
        reaction_note="Scaffold: Cavs prioritized defensive wing profile at No. 5.",
    )


def atlanta() -> dict:
    tid = "atlanta-hawks"
    return _scaffold(
        team_id=tid, team_name="Atlanta Hawks", conference="east", division="Southeast",
        phase="retooling", direction="Build around Trae Young after lottery years.",
        cores=["name:trae-young", "name:john-collins"], coach="Lloyd Pierce (2020-21)",
        fos=["Travis Schlenk"], needs=["Defense", "Wing depth"], style="Trae-centered offense.",
        draft_assets="Owned 2020 No. 6 pick (Okongwu).",
        events=[
            event(
                event_id="atl-2020-draft-okongwu-6", date="2020-11-18", year=2020, season_id="2020-21",
                event_type="draft_selection", teams=[tid], players=["onyeka-okongwu"],
                description="Atlanta selects Onyeka Okongwu at No. 6 overall.",
                source_ids=[S_DRAFT, S_BREF], claim_tier=CLAIM["fact"], certainty="certain",
                impact_domains=["draft_path"], lead_eligibility="support_only",
            ),
            event(
                event_id="atl-2021-ecf-run", date="2021-06-01", year=2021, season_id="2020-21",
                event_type="playoff_outcome", teams=[tid], players=["name:trae-young"],
                description="Hawks reach 2021 Eastern Conference Finals.",
                source_ids=[S_DRAFT], claim_tier=CLAIM["fact"], certainty="certain",
                required_prior_event_id="atl-2020-draft-okongwu-6",
                impact_domains=["contender_window"], lead_eligibility="support_only",
            ),
        ],
        reaction_note="Scaffold: Trae-era Hawks exceeded expectations with 2021 ECF run.",
    )


def detroit() -> dict:
    tid = "detroit-pistons"
    return _scaffold(
        team_id=tid, team_name="Detroit Pistons", conference="east", division="Central",
        phase="rebuilding", direction="Long rebuild toward Cade Cunningham era.",
        cores=["name:blake-griffin"], coach="Dwane Casey",
        fos=["Troy Weaver"], needs=["Franchise guard", "Shooting"], style="Lottery rebuild.",
        draft_assets="No 2020 Top 3 pick; later Cade at No. 1 (2021).",
        events=[
            event(
                event_id="det-2020-draft-hayes-7", date="2020-11-18", year=2020, season_id="2020-21",
                event_type="draft_selection", teams=[tid], players=["killian-hayes"],
                description="Detroit selects Killian Hayes at No. 7 overall.",
                source_ids=[S_DRAFT, S_BREF], claim_tier=CLAIM["fact"], certainty="certain",
                impact_domains=["draft_path"], lead_eligibility="support_only",
            ),
        ],
        reaction_note="Scaffold: Pistons entered extended rebuild cycle in 2020.",
    )


def new_york() -> dict:
    tid = "new-york-knicks"
    return _scaffold(
        team_id=tid, team_name="New York Knicks", conference="east", division="Atlantic",
        phase="retooling", direction="Escape long playoff drought with defensive identity.",
        cores=["name:julius-randle", "name:rj-barrett"], coach="Tom Thibodeau (2020-21)",
        fos=["Leon Rose"], needs=["Playmaking", "Shooting"], style="Thibs defense-first retool.",
        draft_assets="Owned 2020 No. 8 pick (Toppin).",
        events=[
            event(
                event_id="nyk-2020-draft-toppin-8", date="2020-11-18", year=2020, season_id="2020-21",
                event_type="draft_selection", teams=[tid], players=["obi-toppin"],
                description="New York selects Obi Toppin at No. 8 overall.",
                source_ids=[S_DRAFT, S_BREF], claim_tier=CLAIM["fact"], certainty="certain",
                impact_domains=["draft_path"], lead_eligibility="support_only",
            ),
        ],
        reaction_note="Scaffold: Knicks sought win-now boost with Thibs hire and lottery pick.",
    )


def washington() -> dict:
    tid = "washington-wizards"
    return _scaffold(
        team_id=tid, team_name="Washington Wizards", conference="east", division="Southeast",
        phase="stalled", direction="Remain competitive around Bradley Beal.",
        cores=["name:bradley-beal", "name:russell-westbrook"], coach="Scott Brooks",
        fos=["Tommy Sheppard"], needs=["Defense", "Depth"], style="Star guard-led play-in team.",
        draft_assets="Owned 2020 No. 9 pick (Avdija).",
        events=[
            event(
                event_id="was-2020-draft-avdija-9", date="2020-11-18", year=2020, season_id="2020-21",
                event_type="draft_selection", teams=[tid], players=["deni-avdija"],
                description="Washington selects Deni Avdija at No. 9 overall.",
                source_ids=[S_DRAFT, S_BREF], claim_tier=CLAIM["fact"], certainty="certain",
                impact_domains=["draft_path"], lead_eligibility="support_only",
            ),
        ],
        reaction_note="Scaffold: Wizards stayed in Beal window with Westbrook pairing incoming.",
    )


def san_antonio() -> dict:
    tid = "san-antonio-spurs"
    return _scaffold(
        team_id=tid, team_name="San Antonio Spurs", conference="west", division="Southwest",
        phase="rebuilding", direction="Transition from DeRozan/Aldridge era to youth movement.",
        cores=["name:dejounte-murray", "name:derrick-white"], coach="Gregg Popovich",
        fos=["RC Buford", "Brian Wright"], needs=["Star talent", "Shooting"], style="Popovich developmental rebuild.",
        draft_assets="Owned 2020 No. 11 pick (Vassell).",
        events=[
            event(
                event_id="sas-2020-draft-vassell-11", date="2020-11-18", year=2020, season_id="2020-21",
                event_type="draft_selection", teams=[tid], players=["devin-vassell"],
                description="San Antonio selects Devin Vassell at No. 11 overall.",
                source_ids=[S_DRAFT, S_BREF], claim_tier=CLAIM["fact"], certainty="certain",
                impact_domains=["draft_path"], lead_eligibility="support_only",
            ),
        ],
        reaction_note="Scaffold: Spurs began post-prime star era youth transition.",
    )


def boston() -> dict:
    tid = "boston-celtics"
    return _scaffold(
        team_id=tid, team_name="Boston Celtics", conference="east", division="Atlantic",
        phase="contending", direction="Extend Tatum/Brown contention window.",
        cores=["name:jayson-tatum", "name:jaylen-brown"], coach="Brad Stevens (2020-21)",
        fos=["Danny Ainge (2020-21)"], needs=["Playmaking", "Bench scoring"], style="Two-wing contender.",
        draft_assets="Selected at 14 and 30 in 2020 (via conveyance).",
        events=[
            event(
                event_id="bos-2020-draft-14-30", date="2020-11-18", year=2020, season_id="2020-21",
                event_type="draft_selection", teams=[tid], players=["aaron-nesmith", "name:payton-pritchard-era-context"],
                description="Boston selects at Nos. 14 and 30 in 2020 draft.",
                source_ids=[S_DRAFT, S_BREF], claim_tier=CLAIM["fact"], certainty="certain",
                impact_domains=["draft_path"], lead_eligibility="support_only",
            ),
            event(
                event_id="bos-2024-title", date="2024-06-17", year=2024, season_id="2023-24",
                event_type="championship", teams=[tid], players=["name:jayson-tatum", "name:jaylen-brown"],
                description="Boston wins 2024 NBA championship.",
                source_ids=[S_DRAFT], claim_tier=CLAIM["fact"], certainty="certain",
                required_prior_event_id="bos-2020-draft-14-30",
                impact_domains=["legacy"], lead_eligibility="support_only",
            ),
        ],
        reaction_note="Scaffold: Tatum/Brown core remained East contender through mid-2020s.",
    )


def orlando() -> dict:
    tid = "orlando-magic"
    return _scaffold(
        team_id=tid, team_name="Orlando Magic", conference="east", division="Southeast",
        phase="rebuilding", direction="Full rebuild after prior star era.",
        cores=["name:nikola-vucevic", "name:aaron-gordon"], coach="Steve Clifford",
        fos=["John Hammond"], needs=["Franchise creator", "Shooting"], style="Post-star teardown rebuild.",
        draft_assets="Owned 2020 No. 15 pick (Anthony).",
        events=[
            event(
                event_id="orl-2020-draft-cole-anthony-15", date="2020-11-18", year=2020, season_id="2020-21",
                event_type="draft_selection", teams=[tid], players=["cole-anthony"],
                description="Orlando selects Cole Anthony at No. 15 overall.",
                source_ids=[S_DRAFT, S_BREF], claim_tier=CLAIM["fact"], certainty="certain",
                impact_domains=["draft_path"], lead_eligibility="support_only",
            ),
        ],
        reaction_note="Scaffold: Magic entered full rebuild with lottery guard investment.",
    )


def portland() -> dict:
    tid = "portland-trail-blazers"
    return _scaffold(
        team_id=tid, team_name="Portland Trail Blazers", conference="west", division="Northwest",
        phase="contending", direction="Maximize Damian Lillard window.",
        cores=["name:damian-lillard", "name:cj-mccollum"], coach="Terry Stotts",
        fos=["Neil Olshey"], needs=["Defense", "Wing depth"], style="Lillard-led offense.",
        draft_assets="No 2020 first-round pick in lottery tier.",
        events=[
            event(
                event_id="por-2021-playoff-exit", date="2021-06-01", year=2021, season_id="2020-21",
                event_type="playoff_outcome", teams=[tid], players=["name:damian-lillard"],
                description="Blazers exit 2021 playoffs; Lillard window pressure continues.",
                source_ids=[S_DRAFT], claim_tier=CLAIM["fact"], certainty="certain",
                impact_domains=["contender_window"], lead_eligibility="support_only",
            ),
        ],
        reaction_note="Scaffold: Portland remained Lillard-centric contender under pressure.",
    )


def lakers() -> dict:
    tid = "los-angeles-lakers"
    return _scaffold(
        team_id=tid, team_name="Los Angeles Lakers", conference="west", division="Pacific",
        phase="contending", direction="Defend 2020 title with LeBron/AD core.",
        cores=["name:lebron-james", "name:anthony-davis"], coach="Frank Vogel",
        fos=["Rob Pelinka"], needs=["Shooting", "Wing defense"], style="Star duo championship mode.",
        draft_assets="No 2020 Top 3 pick.",
        events=[
            event(
                event_id="lal-2020-title", date="2020-10-11", year=2020, season_id="2019-20",
                event_type="championship", teams=[tid], players=["name:lebron-james"],
                description="Lakers win 2020 NBA championship in Orlando bubble.",
                source_ids=[S_DRAFT], claim_tier=CLAIM["fact"], certainty="certain",
                impact_domains=["legacy"], lead_eligibility="support_only",
            ),
            event(
                event_id="lal-2021-first-round-exit", date="2021-06-01", year=2021, season_id="2020-21",
                event_type="playoff_outcome", teams=[tid], players=["name:lebron-james", "name:anthony-davis"],
                description="Lakers eliminated in 2021 first round after injury-disrupted season.",
                source_ids=[S_DRAFT], claim_tier=CLAIM["fact"], certainty="certain",
                required_prior_event_id="lal-2020-title", impact_domains=["contender_window"],
                lead_eligibility="support_only",
            ),
        ],
        reaction_note="Scaffold: Lakers entered 2020-21 as defending champions.",
    )


def dallas() -> dict:
    tid = "dallas-mavericks"
    return _scaffold(
        team_id=tid, team_name="Dallas Mavericks", conference="west", division="Southwest",
        phase="contending", direction="Build around Luka Dončić playoff ceiling.",
        cores=["name:luka-doncic", "name:kristaps-porzingis"], coach="Rick Carlisle (2020-21)",
        fos=["Donnie Nelson (2020-21)"], needs=["Defense", "Secondary creation"], style="Luka-centric offense.",
        draft_assets="No 2020 Top 3 pick.",
        events=[
            event(
                event_id="dal-2021-playoff-exit", date="2021-06-01", year=2021, season_id="2020-21",
                event_type="playoff_outcome", teams=[tid], players=["name:luka-doncic"],
                description="Mavericks lose first-round series; Luka era contention questions persist.",
                source_ids=[S_DRAFT], claim_tier=CLAIM["fact"], certainty="certain",
                impact_domains=["contender_window"], lead_eligibility="support_only",
            ),
            event(
                event_id="dal-klay-arrival-2024", date="2024-07-01", year=2024, season_id="2024-25",
                event_type="star_arrival", teams=[tid], players=["name:klay-thompson"],
                description="Klay Thompson joins Dallas in 2024 offseason.",
                source_ids=[S_DRAFT], claim_tier=CLAIM["fact"], certainty="certain",
                required_prior_event_id="dal-2021-playoff-exit",
                impact_domains=["roster_calculus"], counterfactual_candidate=True,
                lead_eligibility="inactive_support_only",
            ),
        ],
        reaction_note="Scaffold: Luka-era Dallas orbited star guard gravity and later Klay addition.",
    )


SCAFFOLD_BUILDERS: Dict[str, Callable[[], dict]] = {
    "chicago-bulls": chicago,
    "cleveland-cavaliers": cleveland,
    "atlanta-hawks": atlanta,
    "detroit-pistons": detroit,
    "new-york-knicks": new_york,
    "washington-wizards": washington,
    "san-antonio-spurs": san_antonio,
    "boston-celtics": boston,
    "orlando-magic": orlando,
    "portland-trail-blazers": portland,
    "los-angeles-lakers": lakers,
    "dallas-mavericks": dallas,
}
