"""Priority B verified league-context skeletons for remaining teams."""

from __future__ import annotations

from typing import Callable, Dict, List

from .common import CLAIM, event, identity, pack, priority, reaction


S_DRAFT = "nba-2020-draft-results"
S_BREF = "basketball-reference-2020-draft"
S_NBA = "nba-com-coverage"
S_HUB = "team-beat-coverage"
S_ESPN = "espn-retrospectives"
S_TEAMS = "nba-teams"
S_STAND = "nba-2024-25-standings"


def skeleton(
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
    gaps: List[str],
    reaction_note: str,
) -> dict:
    return pack(
        identity_doc=identity(
            team_id=team_id,
            team_name=team_name,
            conference=conference,
            division=division,
            research_depth="skeleton",
            coverage_status="priority_b_league_context",
            competitive_phase_2020=phase,
            organizational_direction_2020=direction,
            core_players_2020=cores,
            coach_2020=coach,
            decision_makers_2020=fos,
            public_roster_priorities=[
                priority(CLAIM["char"], direction, [S_NBA, S_HUB], "Low")
            ],
            draft_assets_and_constraints=draft_assets,
            immediate_basketball_needs=needs,
            team_identity_style={
                **priority(CLAIM["char"], style, [S_NBA, S_HUB], "Low")
            },
            locker_room_foundation={
                **priority(
                    CLAIM["inf"],
                    "Skeleton coverage only — deepen before using as lead evidence.",
                    [S_HUB],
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
                reaction_id=f"{team_id}-skeleton-league-context",
                source_ids=[S_NBA, S_ESPN, S_STAND],
                author_or_person="League-context desks",
                outlet="NBA.com / ESPN / standings baselines",
                publication_date="2024-04-15",
                teams=[team_id],
                players=[],
                event_ids=[events[0]["event_id"]] if events else [],
                audience_lane="national_analysis",
                reaction_timing="multi_year_hindsight",
                position=reaction_note,
                sentiment="neutral_context",
                confidence="Low",
                content_modes=["opinion", "reporting"],
                consensus_label="representative_anecdote",
                paraphrase=reaction_note,
                why_it_matters="Keeps Priority B teams visible for league reactions without fake depth.",
                usage_limitations="Skeleton only — not lead support; not fan consensus.",
            )
        ],
        story_seeds=[],
        major_gaps=gaps,
        notes="Priority B skeleton — verified starting-state / major-event coverage only.",
    )


def brooklyn() -> dict:
    tid = "brooklyn-nets"
    return skeleton(
        team_id=tid,
        team_name="Brooklyn Nets",
        conference="east",
        division="Atlantic",
        phase="contending",
        direction="Maximize Kevin Durant / Kyrie Irving superteam window after 2020-21.",
        cores=["name:kevin-durant", "name:kyrie-irving", "name:james-harden"],
        coach="Steve Nash (hired 2020)",
        fos=["Sean Marks"],
        needs=["Health", "Defense", "Stability"],
        style="Star-heavy offense with volatility around availability and chemistry.",
        draft_assets="No 2020 Top 3 pick; star-acquisition franchise.",
        events=[
            event(
                event_id="bkn-harden-arrival-2021",
                date="2021-01-14",
                year=2021,
                season_id="2020-21",
                event_type="star_arrival",
                teams=[tid, "houston-rockets"],
                players=["name:james-harden"],
                description="Brooklyn acquires James Harden, peaking the KD/Kyrie/Harden experiment.",
                source_ids=[S_NBA, S_ESPN],
                claim_tier=CLAIM["fact"],
                certainty="certain",
                impact_domains=["contender_window"],
                counterfactual_candidate=False,
                lead_eligibility="support_only",
            ),
            event(
                event_id="bkn-superteam-dissolves",
                date="2023-06-30",
                year=2023,
                season_id="2022-23",
                event_type="star_departure",
                teams=[tid],
                players=["name:kevin-durant", "name:kyrie-irving"],
                description="Nets star experiment dissolves via KD/Kyrie departures; franchise resets.",
                source_ids=[S_NBA, S_ESPN],
                claim_tier=CLAIM["fact"],
                certainty="certain",
                required_prior_event_id="bkn-harden-arrival-2021",
                impact_domains=["rebuild_decision", "organizational_identity"],
                counterfactual_candidate=True,
                lead_eligibility="inactive_support_only",
            ),
        ],
        gaps=[
            "Deep chemistry/reporting archive not yet ingested",
            "Fan-community reaction sampling unavailable",
            "No hinges authored pending Priority A completion",
        ],
        reaction_note="Nets superteam remembered as talent-max, stability-min cautionary tale.",
    )


def miami() -> dict:
    tid = "miami-heat"
    return skeleton(
        team_id=tid,
        team_name="Miami Heat",
        conference="east",
        division="Southeast",
        phase="contending",
        direction="Extend Heat Culture contention around Jimmy Butler with development outliers.",
        cores=["name:jimmy-butler", "name:bam-adebayo"],
        coach="Erik Spoelstra",
        fos=["Pat Riley", "Andy Elisburg"],
        needs=["Creation", "Shooting", "Wing depth"],
        style="Defense, toughness, and developmental overperformance identity.",
        draft_assets="No 2020 Top 3 pick.",
        events=[
            event(
                event_id="mia-2020-finals",
                date="2020-10-11",
                year=2020,
                season_id="2019-20",
                event_type="playoff_outcome",
                teams=[tid],
                players=["name:jimmy-butler"],
                description="Heat reach the 2020 NBA Finals.",
                source_ids=[S_NBA, S_ESPN],
                claim_tier=CLAIM["fact"],
                certainty="certain",
                impact_domains=["contender_window", "organizational_identity"],
                lead_eligibility="support_only",
            ),
            event(
                event_id="mia-2023-finals",
                date="2023-06-01",
                year=2023,
                season_id="2022-23",
                event_type="playoff_outcome",
                teams=[tid],
                players=["name:jimmy-butler"],
                description="Heat return to the 2023 NBA Finals as a lower-seed culture story.",
                source_ids=[S_NBA, S_ESPN],
                claim_tier=CLAIM["fact"],
                certainty="certain",
                required_prior_event_id="mia-2020-finals",
                impact_domains=["contender_window", "team_culture"],
                lead_eligibility="support_only",
            ),
        ],
        gaps=[
            "Butler departure/2020s endgame not fully dated in-pack",
            "Local beat depth pending intake",
        ],
        reaction_note="Heat Culture punching-above-weight narrative dominates mainstream memory.",
    )


def milwaukee() -> dict:
    tid = "milwaukee-bucks"
    return skeleton(
        team_id=tid,
        team_name="Milwaukee Bucks",
        conference="east",
        division="Central",
        phase="contending",
        direction="Close Giannis Antetokounmpo title window with complementary stars.",
        cores=["name:giannis-antetokounmpo", "name:khris-middleton"],
        coach="Mike Budenholzer (2020)",
        fos=["Jon Horst"],
        needs=["Creation", "Shooting", "Wing defense"],
        style="Giannis-centered contender managing aging complementary pieces.",
        draft_assets="No 2020 Top 3 pick; later Dame acquisition is major East event.",
        events=[
            event(
                event_id="mil-2021-title",
                date="2021-07-20",
                year=2021,
                season_id="2020-21",
                event_type="championship",
                teams=[tid],
                players=["name:giannis-antetokounmpo"],
                description="Milwaukee wins the 2021 NBA championship.",
                source_ids=[S_NBA, S_ESPN],
                claim_tier=CLAIM["fact"],
                certainty="certain",
                impact_domains=["legacy", "contender_window"],
                lead_eligibility="support_only",
            ),
            event(
                event_id="mil-dame-arrival-2023",
                date="2023-09-27",
                year=2023,
                season_id="2023-24",
                event_type="star_arrival",
                teams=[tid, "portland-trail-blazers"],
                players=["name:damian-lillard"],
                description="Bucks acquire Damian Lillard in an all-in extension of the Giannis window.",
                source_ids=[S_NBA, S_ESPN],
                claim_tier=CLAIM["fact"],
                certainty="certain",
                required_prior_event_id="mil-2021-title",
                impact_domains=["all_in", "contender_window"],
                counterfactual_candidate=True,
                lead_eligibility="inactive_support_only",
            ),
        ],
        gaps=[
            "Post-Dame fitness/chemistry reporting not ingested",
            "No causal hinges authored yet",
        ],
        reaction_note="Dame-to-Milwaukee remembered as urgent Giannis-retention all-in.",
    )


def toronto() -> dict:
    tid = "toronto-raptors"
    return skeleton(
        team_id=tid,
        team_name="Toronto Raptors",
        conference="east",
        division="Atlantic",
        phase="retooling",
        direction="Transition from Kawhi title afterglow into Siakam-era competitiveness, then deeper reset.",
        cores=["name:pascal-siakam", "name:fred-vanvleet"],
        coach="Nick Nurse (2020)",
        fos=["Masai Ujiri"],
        needs=["Creation", "Shooting", "Youth infusion"],
        style="Development-heavy, defense-capable roster in transition.",
        draft_assets="No 2020 Top 3 pick.",
        events=[
            event(
                event_id="tor-post-kawhi-retool",
                date="2020-11-18",
                year=2020,
                season_id="2020-21",
                event_type="organizational_direction",
                teams=[tid],
                players=["name:pascal-siakam"],
                description="Raptors enter 2020 draft as a post-Kawhi retool rather than full tank.",
                source_ids=[S_NBA, S_HUB],
                claim_tier=CLAIM["char"],
                certainty="strong_inference",
                impact_domains=["front_office_direction"],
                lead_eligibility="support_only",
            ),
            event(
                event_id="tor-siakam-exit-era",
                date="2024-01-17",
                year=2024,
                season_id="2023-24",
                event_type="star_departure",
                teams=[tid, "indiana-pacers"],
                players=["name:pascal-siakam"],
                description="Siakam departure accelerates Toronto's deeper reset.",
                source_ids=[S_NBA, S_ESPN],
                claim_tier=CLAIM["fact"],
                certainty="certain",
                required_prior_event_id="tor-post-kawhi-retool",
                impact_domains=["rebuild_decision"],
                counterfactual_candidate=True,
                lead_eligibility="inactive_support_only",
            ),
        ],
        gaps=["Canada local beat depth pending", "Fan reaction corpus unavailable"],
        reaction_note="Toronto's 2020s read as controlled retool that eventually accepted a fuller reset.",
    )


def denver() -> dict:
    tid = "denver-nuggets"
    return skeleton(
        team_id=tid,
        team_name="Denver Nuggets",
        conference="west",
        division="Northwest",
        phase="contending",
        direction="Build the Jokic-centered championship core and defend the window.",
        cores=["name:nikola-jokic", "name:jamal-murray"],
        coach="Michael Malone",
        fos=["Calvin Booth / Tim Connelly transition context"],
        needs=["Wing defense", "Bench creation", "Health"],
        style="Jokic gravity offense with two-way complementary roles.",
        draft_assets="No 2020 Top 3 pick.",
        events=[
            event(
                event_id="den-2023-title",
                date="2023-06-12",
                year=2023,
                season_id="2022-23",
                event_type="championship",
                teams=[tid],
                players=["name:nikola-jokic"],
                description="Denver wins the 2023 NBA championship.",
                source_ids=[S_NBA, S_ESPN],
                claim_tier=CLAIM["fact"],
                certainty="certain",
                impact_domains=["legacy", "contender_window"],
                lead_eligibility="support_only",
            )
        ],
        gaps=["Post-title aging curve reporting thin in-pack", "No hinges yet"],
        reaction_note="Jokic era converted many skeptics from 'stat padder' narratives to champion consensus.",
    )


def phoenix() -> dict:
    tid = "phoenix-suns"
    return skeleton(
        team_id=tid,
        team_name="Phoenix Suns",
        conference="west",
        division="Pacific",
        phase="rising",
        direction="Flip from lottery to Booker/CP3 contention, then star-stack aggressively.",
        cores=["name:devin-booker", "name:deandre-ayton"],
        coach="Monty Williams (2020)",
        fos=["James Jones"],
        needs=["Creation", "Defense", "Veteran stability"],
        style="Star offense with aggressive win-now additions.",
        draft_assets="No 2020 Top 3 pick; later KD/Beal stacking is major West context.",
        events=[
            event(
                event_id="phx-2021-finals",
                date="2021-07-20",
                year=2021,
                season_id="2020-21",
                event_type="playoff_outcome",
                teams=[tid],
                players=["name:devin-booker", "name:chris-paul"],
                description="Suns reach the 2021 NBA Finals.",
                source_ids=[S_NBA, S_ESPN],
                claim_tier=CLAIM["fact"],
                certainty="certain",
                impact_domains=["contender_window"],
                lead_eligibility="support_only",
            ),
            event(
                event_id="phx-kd-arrival-2023",
                date="2023-02-09",
                year=2023,
                season_id="2022-23",
                event_type="star_arrival",
                teams=[tid, "brooklyn-nets"],
                players=["name:kevin-durant"],
                description="Phoenix acquires Kevin Durant in a win-now star stack.",
                source_ids=[S_NBA, S_ESPN],
                claim_tier=CLAIM["fact"],
                certainty="certain",
                required_prior_event_id="phx-2021-finals",
                impact_domains=["all_in", "contender_window"],
                counterfactual_candidate=True,
                lead_eligibility="inactive_support_only",
            ),
        ],
        gaps=["Beal fit reporting incomplete", "Ownership/FO conflict nuance pending"],
        reaction_note="Suns 2020s remembered for rapid ascent then aggressive star stacking.",
    )


def houston() -> dict:
    tid = "houston-rockets"
    return skeleton(
        team_id=tid,
        team_name="Houston Rockets",
        conference="west",
        division="Southwest",
        phase="rebuilding",
        direction="Tear down the Harden era into a youth/asset machine, then climb with Sengun/Green/Amen/etc.",
        cores=["name:john-wall", "name:christian-wood"],
        coach="Stephen Silas (2020)",
        fos=["Rafael Stone"],
        needs=["Culture reset", "Youth development", "Defense"],
        style="Lottery-to-rise rebuild after star teardown.",
        draft_assets="No 2020 Top 3 pick; major West tanking context.",
        events=[
            event(
                event_id="hou-harden-exit-2021",
                date="2021-01-14",
                year=2021,
                season_id="2020-21",
                event_type="star_departure",
                teams=[tid, "brooklyn-nets"],
                players=["name:james-harden"],
                description="Harden era ends; Houston pivots into deep rebuild.",
                source_ids=[S_NBA, S_ESPN],
                claim_tier=CLAIM["fact"],
                certainty="certain",
                impact_domains=["rebuild_decision"],
                lead_eligibility="support_only",
            )
        ],
        gaps=["Full young-core timeline not authored", "Local culture reporting pending"],
        reaction_note="Houston became a central example of post-star asset collection in the early 2020s.",
    )


def okc() -> dict:
    tid = "oklahoma-city-thunder"
    return skeleton(
        team_id=tid,
        team_name="Oklahoma City Thunder",
        conference="west",
        division="Northwest",
        phase="rebuilding",
        direction="Convert star exits into an unprecedented draft-capital machine around Shai.",
        cores=["name:shai-gilgeous-alexander", "name:luguentz-dort"],
        coach="Mark Daigneault",
        fos=["Sam Presti"],
        needs=["Patience", "Development", "Future stars"],
        style="Asset-maximizing rebuild with eventual rapid contention climb.",
        draft_assets="No 2020 Top 3 pick; league-leading capital strategy is Priority B context.",
        events=[
            event(
                event_id="okc-asset-machine-2020s",
                date="2020-11-18",
                year=2020,
                season_id="2020-21",
                event_type="organizational_direction",
                teams=[tid],
                players=["name:shai-gilgeous-alexander"],
                description="OKC continues the Presti asset-machine rebuild into the 2020s.",
                source_ids=[S_DRAFT, S_BREF, S_NBA],
                claim_tier=CLAIM["char"],
                certainty="strong_inference",
                impact_domains=["draft_incentives", "rebuild_duration"],
                lead_eligibility="support_only",
            ),
            event(
                event_id="okc-contention-rise",
                date="2024-05-01",
                year=2024,
                season_id="2023-24",
                event_type="contender_window",
                teams=[tid],
                players=["name:shai-gilgeous-alexander"],
                description="Thunder rise into West contention around Shai and accumulated youth.",
                source_ids=[S_DRAFT, S_NBA, S_ESPN],
                claim_tier=CLAIM["char"],
                certainty="strong_inference",
                required_prior_event_id="okc-asset-machine-2020s",
                impact_domains=["contender_window", "copycat_strategy"],
                lead_eligibility="support_only",
            ),
        ],
        gaps=[
            "Pick-protection encyclopedia not stored",
            "Deep hinges for copycat effects pending research",
        ],
        reaction_note="OKC flipped from tanking meme to copycat blueprint in hindsight.",
    )


def clippers() -> dict:
    tid = "la-clippers"
    return skeleton(
        team_id=tid,
        team_name="LA Clippers",
        conference="west",
        division="Pacific",
        phase="contending",
        direction="Close Kawhi/PG title window despite availability volatility.",
        cores=["name:kawhi-leonard", "name:paul-george"],
        coach="Doc Rivers (2020) / Tyronn Lue later",
        fos=["Lawrence Frank"],
        needs=["Health", "Creation depth", "Bench defense"],
        style="Star talent undermined by availability narratives.",
        draft_assets="No 2020 Top 3 pick.",
        events=[
            event(
                event_id="lac-2020-west-finals-window",
                date="2020-09-15",
                year=2020,
                season_id="2019-20",
                event_type="playoff_outcome",
                teams=[tid],
                players=["name:kawhi-leonard", "name:paul-george"],
                description="Clippers enter the 2020s as a championship-or-bust star pairing.",
                source_ids=[S_NBA, S_ESPN],
                claim_tier=CLAIM["char"],
                certainty="strong_inference",
                impact_domains=["contender_window"],
                lead_eligibility="support_only",
            )
        ],
        gaps=["PG departure / Kawhi late-window details pending deeper nodes"],
        reaction_note="Clippers window widely framed as talent-rich and availability-cursed.",
    )


def new_orleans() -> dict:
    tid = "new-orleans-pelicans"
    return skeleton(
        team_id=tid,
        team_name="New Orleans Pelicans",
        conference="west",
        division="Southwest",
        phase="retooling",
        direction="Build around Zion Williamson / Brandon Ingram while managing availability and later resets.",
        cores=["name:zion-williamson", "name:brandon-ingram"],
        coach="Stan Van Gundy (2020)",
        fos=["David Griffin"],
        needs=["Health", "Defense", "Creation stability"],
        style="Upside-heavy roster constrained by availability and fit.",
        draft_assets="No 2020 Top 3 pick.",
        events=[
            event(
                event_id="nop-zion-era-volatility",
                date="2020-11-18",
                year=2020,
                season_id="2020-21",
                event_type="organizational_direction",
                teams=[tid],
                players=["name:zion-williamson"],
                description="Pelicans enter 2020s trying to build a Zion-centered contender path.",
                source_ids=[S_NBA, S_HUB],
                claim_tier=CLAIM["char"],
                certainty="strong_inference",
                impact_domains=["contender_window", "organizational_identity"],
                lead_eligibility="support_only",
            )
        ],
        gaps=["Later Zion departure/reset nodes not fully authored", "Local beat depth pending"],
        reaction_note="Zion era remembered as immense upside with unresolved availability trust.",
    )


def utah() -> dict:
    tid = "utah-jazz"
    return skeleton(
        team_id=tid,
        team_name="Utah Jazz",
        conference="west",
        division="Northwest",
        phase="contending",
        direction="Maximize Mitchell/Gobert window, then pivot into a full teardown/rebuild.",
        cores=["name:donovan-mitchell", "name:rudy-gobert"],
        coach="Quin Snyder (2020)",
        fos=["Justin Zanik / Dennis Lindsey transition context"],
        needs=["Creation variety", "Wing size", "Later draft capital"],
        style="Elite regular-season defense/offense that struggled to finish playoff stories, then reset.",
        draft_assets="No 2020 Top 3 pick; Gobert trade to Minnesota is a lab-relevant hinge elsewhere.",
        events=[
            event(
                event_id="uta-gobert-traded-2022",
                date="2022-07-06",
                year=2022,
                season_id="2022-23",
                event_type="trade",
                teams=[tid, "minnesota-timberwolves"],
                players=["name:rudy-gobert"],
                description="Utah trades Rudy Gobert to Minnesota, beginning the teardown.",
                source_ids=["ti-gobert-trade-nba", S_NBA],
                claim_tier=CLAIM["fact"],
                certainty="certain",
                impact_domains=["rebuild_decision", "downstream_trade"],
                counterfactual_candidate=True,
                lead_eligibility="inactive_support_only",
            )
        ],
        gaps=["Full post-Gobert asset tree not stored", "Local rebuild culture pending"],
        reaction_note="Jazz teardown became a model of selling a high peak for future capital.",
    )


PRIORITY_B_BUILDERS: Dict[str, Callable[[], dict]] = {
    "brooklyn-nets": brooklyn,
    "miami-heat": miami,
    "milwaukee-bucks": milwaukee,
    "toronto-raptors": toronto,
    "denver-nuggets": denver,
    "phoenix-suns": phoenix,
    "houston-rockets": houston,
    "oklahoma-city-thunder": okc,
    "la-clippers": clippers,
    "new-orleans-pelicans": new_orleans,
    "utah-jazz": utah,
}
