"""Priority A deep packs most tied to the current 2020 board pathways."""

from __future__ import annotations

from .common import CLAIM, event, hinge, human, identity, pack, priority, reaction, seed

S = {
    "draft": "nba-2020-draft-results",
    "bref": "basketball-reference-2020-draft",
    "nba": "nba-com-coverage",
    "hub": "team-beat-coverage",
    "espn": "espn-retrospectives",
    "ringer": "the-ringer-retrospectives",
    "yahoo": "yahoo-sports-coverage",
    "maxey_cares": "nba-maxey-effect-community-assist",
    "maxey_heart": "nba-athletic-maxey-heart-and-soul",
    "mvp": "nba-mvp-ladder-jan-2026",
    "brown": "nba-jaylen-brown-trade-sixers",
    "lebron_fit": "nba-lebron-sixers-fit",
    "lebron_sign": "nba-lebron-sixers-signing",
    "lebron_fa": "nba-lebron-free-agency-decision-2026",
    "klay": "nba-klay-thompson-dallas-2024",
    "gsw_hist": "nba-warriors-roster-history",
    "bane_mip": "nba-bane-most-improved",
    "bane_co": "nba-bane-growth-grizzlies-co-star",
    "wcsf": "nba-2022-west-semifinal-2",
    "g5": "nba-grizzlies-warriors-game5-takeaways-2022",
    "gsw_draft": "nba-warriors-2021-draft-profile",
    "myers": "nba-bob-myers-step-down",
    "hali_trade": "ti-haliburton-sabonis-trade-2022",
    "edwards_asc": "ti-edwards-wolves-ascension",
    "lamelo_roy": "ti-lamelo-roy-identity",
    "wiseman": "ti-wiseman-warriors-outcome",
    "towns_gobert": "ti-towns-gobert-trade-2022",
    "bane_route": "ti-bane-draft-night-routing",
    "okc_rebuild": "ti-okc-asset-machine-context",
    "luka_ctx": "ti-luka-mavericks-era-context",
}


def minnesota() -> dict:
    tid = "minnesota-timberwolves"
    return pack(
        identity_doc=identity(
            team_id=tid,
            team_name="Minnesota Timberwolves",
            conference="west",
            division="Northwest",
            research_depth="deep",
            coverage_status="priority_a_deep",
            competitive_phase_2020="rebuilding",
            organizational_direction_2020=(
                "Build a co-star creator beside Karl-Anthony Towns after years of "
                "lottery cycling and backcourt churn."
            ),
            core_players_2020=["name:karl-anthony-towns", "name:dangelo-russell"],
            coach_2020="Ryan Saunders (entering 2020-21; Finch midseason later)",
            decision_makers_2020=["Gersson Rosas"],
            public_roster_priorities=[
                priority(
                    CLAIM["char"],
                    "Hunt a dynamic perimeter creator who can grow beside Towns.",
                    [S["draft"], S["edwards_asc"]],
                )
            ],
            draft_assets_and_constraints="Owned 2020 No. 1 overall pick.",
            immediate_basketball_needs=[
                "Primary on-ball creation",
                "Shot creation pressure on the wing",
                "Long-term co-star upside",
            ],
            team_identity_style={
                **priority(
                    CLAIM["char"],
                    "Elite offensive big without a settled perimeter identity.",
                    [S["edwards_asc"], S["hub"]],
                )
            },
            locker_room_foundation={
                **priority(
                    CLAIM["inf"],
                    "Towns remained the franchise pillar; cultural stability was still forming.",
                    [S["edwards_asc"], S["hub"]],
                    "Low",
                )
            },
            starting_state_confidence="Medium",
            major_gaps=[
                "Deeper local beat archive on Finch/Rosas tension still thin in-pack",
                "Fan-consensus reactions mostly representative, not multi-community sampled",
            ],
        ),
        timeline_events=[
            event(
                event_id="min-2020-draft-edwards-1",
                date="2020-11-18",
                year=2020,
                season_id="2020-21",
                event_type="draft_selection",
                teams=[tid],
                players=["anthony-edwards"],
                description="Minnesota selects Anthony Edwards No. 1 overall.",
                source_ids=[S["draft"], S["bref"]],
                claim_tier=CLAIM["fact"],
                certainty="certain",
                impact_domains=["draft_path", "organizational_identity"],
                downstream_event_ids=["min-edwards-becomes-face", "min-towns-gobert-2022"],
                counterfactual_candidate=True,
                lead_eligibility="inactive_future_lead",
            ),
            event(
                event_id="min-edwards-becomes-face",
                date="2024-05-01",
                year=2024,
                season_id="2023-24",
                event_type="organizational_identity",
                teams=[tid],
                players=["anthony-edwards"],
                description=(
                    "Edwards becomes Minnesota's explosive perimeter identity and "
                    "homegrown face through the early contention climb."
                ),
                source_ids=[S["edwards_asc"], S["espn"]],
                claim_tier=CLAIM["char"],
                certainty="strong_inference",
                required_prior_event_id="min-2020-draft-edwards-1",
                impact_domains=["organizational_identity", "leadership"],
                counterfactual_candidate=True,
                lead_eligibility="inactive_future_lead",
            ),
            event(
                event_id="min-towns-gobert-2022",
                date="2022-07-06",
                year=2022,
                season_id="2022-23",
                event_type="trade",
                teams=[tid, "utah-jazz"],
                players=["name:rudy-gobert"],
                description=(
                    "Minnesota acquires Rudy Gobert, shifting toward a defense-first "
                    "contention construction around Edwards and Towns."
                ),
                source_ids=[S["towns_gobert"], S["nba"]],
                claim_tier=CLAIM["fact"],
                certainty="certain",
                required_prior_event_id="min-2020-draft-edwards-1",
                impact_domains=["contender_window", "team_building"],
                counterfactual_candidate=True,
                lead_eligibility="inactive_support_only",
            ),
        ],
        human_context=[
            human(
                context_id="min-edwards-homegrown-face",
                subject="anthony-edwards",
                start_season="2021-22",
                end_season="2025-26",
                domains=["organizational_identity", "emotional_tone", "fan_connection"],
                source_said=(
                    "Coverage repeatedly frames Edwards as Minnesota's ascending star "
                    "and public face of the climb."
                ),
                multi_source_agreement=(
                    "National and local framing converge on Edwards as the franchise's "
                    "offensive engine and brand centerpiece."
                ),
                brain_inference=(
                    "Removing Edwards' draft path erases the homegrown identity that "
                    "organized Minnesota's contention era narrative."
                ),
                editorial_projection="",
                cannot_safely_conclude=(
                    "Cannot conclude Minnesota fails to contend with a different No. 1 "
                    "or invent Edwards' alternate destination."
                ),
                source_ids=[S["edwards_asc"], S["espn"], S["hub"]],
            )
        ],
        hinges=[
            hinge(
                hinge_id="min-edwards-identity-hinge",
                required_prior_facts=[
                    "Edwards is drafted by Minnesota in 2020",
                    "Edwards remains the franchise's ascending perimeter engine",
                ],
                causal_nodes=[
                    {"event_id": "min-2020-draft-edwards-1", "role": "trigger"},
                    {"event_id": "min-edwards-becomes-face", "role": "identity"},
                    {"event_id": "min-towns-gobert-2022", "role": "construction"},
                ],
                broken_path=(
                    "If Edwards never reaches Minnesota, the historical Edwards-era "
                    "homegrown identity and the defense-first climb around that engine "
                    "do not form in the same way."
                ),
                teams_reached=[tid],
                players_reached=["anthony-edwards", "name:karl-anthony-towns"],
                immediate_team_impact="No. 1 path and perimeter identity rewrite.",
                league_impact="West contention landscape loses Minnesota's historical engine path.",
                long_range_consequence=(
                    "Franchise face, Gobert-era construction logic, and playoff identity "
                    "all require a different organizing star."
                ),
                human_organizational_consequence=(
                    "Homegrown swagger and fan attachment tied to Edwards' rise disappear."
                ),
                source_ids=[S["draft"], S["edwards_asc"], S["towns_gobert"]],
                terminal_claim_tier=CLAIM["inf"],
                confidence="Medium",
                cannot_safely_conclude=(
                    "Do not invent who Minnesota becomes instead, or declare titles erased as fact."
                ),
            )
        ],
        reactions=[
            reaction(
                reaction_id="min-draft-night-edwards-consensus",
                source_ids=[S["draft"], S["espn"], S["ringer"]],
                author_or_person="National draft desks",
                outlet="NBA.com / ESPN / The Ringer retrospectives",
                publication_date="2020-11-18",
                teams=[tid],
                players=["anthony-edwards"],
                event_ids=["min-2020-draft-edwards-1"],
                audience_lane="draft_scouting",
                reaction_timing="draft_night",
                position="Edwards as the clearest athletic shot-creation upside at 1.",
                sentiment="positive_upside",
                confidence="Medium",
                content_modes=["scouting", "opinion"],
                independence_groups=["nba-official", "espn-group", "ringer-group"],
                consensus_label="broad_consensus",
                paraphrase=(
                    "Draft night broadly treated Edwards as the high-upside scoring "
                    "creator Minnesota needed beside Towns."
                ),
                why_it_matters="Sets the expected identity the counterfactual must replace.",
                usage_limitations="Not proof of later stardom; scouting-era characterization.",
            ),
            reaction(
                reaction_id="min-hindsight-edwards-face",
                source_ids=[S["edwards_asc"], S["espn"]],
                author_or_person="Retrospective analysts",
                outlet="ESPN / dedicated Edwards ascent coverage",
                publication_date="2024-06-01",
                teams=[tid],
                players=["anthony-edwards"],
                event_ids=["min-edwards-becomes-face"],
                audience_lane="hindsight_retrospective",
                reaction_timing="multi_year_hindsight",
                position="Edwards became the franchise face faster than many draft-night skeptics expected.",
                sentiment="vindicated_upside",
                confidence="Medium",
                content_modes=["retrospective", "opinion"],
                independence_groups=["edwards-ascent", "espn-group"],
                consensus_label="meaningful_minority",
                paraphrase=(
                    "Hindsight reframes the pick less as raw tools and more as identity founding."
                ),
                why_it_matters="World-vs-nerds gap: athletic upside talk became franchise-era talk.",
                usage_limitations="Hindsight bias risk; keep timed as retrospective.",
            ),
        ],
        story_seeds=[
            seed(
                seed_id="min-seed-homegrown-identity",
                pattern_id="homegrown_identity_disappears",
                summary="Pulling Edwards into another Top 3 slot erases Minnesota's homegrown face path.",
                teams=[tid],
                players=["anthony-edwards"],
                hinge_ids=["min-edwards-identity-hinge"],
                claim_tier=CLAIM["inf"],
                recommended_status="ready_for_calibration",
                evidence_readiness="high",
                cover_worthiness="high_when_edwards_pulled",
            )
        ],
        notes="Deep Priority A — direct No. 1 holder and Maxey/Hali alternate destination pressure.",
    )


def golden_state() -> dict:
    tid = "golden-state-warriors"
    return pack(
        identity_doc=identity(
            team_id=tid,
            team_name="Golden State Warriors",
            conference="west",
            division="Pacific",
            research_depth="deep",
            coverage_status="priority_a_deep",
            competitive_phase_2020="closing-window",
            organizational_direction_2020=(
                "Re-arm a championship core after the injury-wrecked 2019-20 freefall "
                "without fully resetting the Curry timeline."
            ),
            core_players_2020=[
                "name:stephen-curry",
                "name:klay-thompson",
                "name:draymond-green",
            ],
            coach_2020="Steve Kerr",
            decision_makers_2020=["Bob Myers", "Joe Lacob"],
            public_roster_priorities=[
                priority(
                    CLAIM["char"],
                    "Add a long-horizon big/wing who can age into the next window without seizing Curry's ball.",
                    [S["gsw_draft"], S["wiseman"]],
                )
            ],
            draft_assets_and_constraints="Owned 2020 No. 2 overall pick.",
            immediate_basketball_needs=[
                "Future rim protection / finishing",
                "Two-way size",
                "Bridge pieces that do not demand Day-1 creation",
            ],
            team_identity_style={
                **priority(
                    CLAIM["char"],
                    "Motion offense, star gravity, championship standards, limited rookie on-ball runway.",
                    [S["gsw_hist"], S["gsw_draft"]],
                )
            },
            locker_room_foundation={
                **priority(
                    CLAIM["char"],
                    "Veteran championship core still defined the culture; rookies fit around it.",
                    [S["gsw_hist"], S["hub"]],
                )
            },
            starting_state_confidence="Medium",
            major_gaps=[
                "Myers departure causal weight remains intentionally low-confidence",
                "Butler/Porzingis rescue-chain local beat depth still thin",
            ],
        ),
        timeline_events=[
            event(
                event_id="gsw-2020-draft-wiseman-2",
                date="2020-11-18",
                year=2020,
                season_id="2020-21",
                event_type="draft_selection",
                teams=[tid],
                players=["james-wiseman"],
                description="Golden State selects James Wiseman No. 2 overall.",
                source_ids=[S["draft"], S["bref"]],
                claim_tier=CLAIM["fact"],
                certainty="certain",
                impact_domains=["draft_path"],
                downstream_event_ids=["gsw-wiseman-path-fails", "gsw-2022-title"],
                counterfactual_candidate=True,
                lead_eligibility="inactive_future_lead",
            ),
            event(
                event_id="gsw-wiseman-path-fails",
                date="2023-02-09",
                year=2023,
                season_id="2022-23",
                event_type="roster_outcome",
                teams=[tid, "detroit-pistons"],
                players=["james-wiseman"],
                description=(
                    "Wiseman's Warriors tenure ends without becoming the intended "
                    "succession big; later moves elsewhere."
                ),
                source_ids=[S["wiseman"], S["nba"]],
                claim_tier=CLAIM["fact"],
                certainty="certain",
                required_prior_event_id="gsw-2020-draft-wiseman-2",
                impact_domains=["failed_pick", "team_building"],
                counterfactual_candidate=True,
                lead_eligibility="inactive_support_only",
            ),
            event(
                event_id="gsw-2022-title",
                date="2022-06-16",
                year=2022,
                season_id="2021-22",
                event_type="championship",
                teams=[tid],
                players=["name:stephen-curry"],
                description="Golden State wins the 2022 NBA championship.",
                source_ids=[S["nba"], S["wcsf"]],
                claim_tier=CLAIM["fact"],
                certainty="certain",
                impact_domains=["contender_window", "legacy"],
                counterfactual_candidate=False,
                lead_eligibility="support_only",
            ),
            event(
                event_id="gsw-klay-leaves-2024",
                date="2024-07-01",
                year=2024,
                season_id="2024-25",
                event_type="star_departure",
                teams=[tid, "dallas-mavericks"],
                players=["name:klay-thompson"],
                description="Klay Thompson departs Golden State for Dallas.",
                source_ids=[S["klay"], S["gsw_hist"]],
                claim_tier=CLAIM["fact"],
                certainty="certain",
                impact_domains=["closing_window", "roster_calculus"],
                counterfactual_candidate=True,
                lead_eligibility="inactive_support_only",
            ),
            event(
                event_id="gsw-myers-steps-down-2023",
                date="2023-05-30",
                year=2023,
                season_id="2022-23",
                event_type="front_office_change",
                teams=[tid],
                players=[],
                description="Bob Myers steps down as Warriors GM.",
                source_ids=[S["myers"]],
                claim_tier=CLAIM["fact"],
                certainty="certain",
                impact_domains=["front_office_direction"],
                counterfactual_candidate=False,
                lead_eligibility="support_only",
            ),
        ],
        human_context=[
            human(
                context_id="gsw-succession-anxiety",
                subject="golden-state-warriors",
                start_season="2020-21",
                end_season="2025-26",
                domains=["front_office_confidence", "organizational_identity"],
                source_said=(
                    "Coverage treats the post-2020 pick as part of whether Golden State "
                    "can bridge the Curry era rather than reset it."
                ),
                multi_source_agreement=(
                    "Wiseman is widely remembered as a miss relative to bridge expectations."
                ),
                brain_inference=(
                    "A material Top 3 upgrade at No. 2 changes succession calculus and "
                    "later roster desperation without proving exact replacements."
                ),
                editorial_projection=(
                    "Maxey or Bane at No. 2 could become a bridge narrative rather than a dead end."
                ),
                cannot_safely_conclude=(
                    "Cannot claim Myers stays, Klay stays, or another title as fact."
                ),
                source_ids=[S["wiseman"], S["gsw_draft"], S["klay"], S["myers"]],
                claim_tier=CLAIM["inf"],
            )
        ],
        hinges=[
            hinge(
                hinge_id="gsw-wiseman-miss-to-bridge",
                required_prior_facts=[
                    "Wiseman is the real No. 2 path",
                    "Warriors remain oriented to Curry-era bridging",
                ],
                causal_nodes=[
                    {"event_id": "gsw-2020-draft-wiseman-2", "role": "trigger"},
                    {"event_id": "gsw-wiseman-path-fails", "role": "failure"},
                    {"event_id": "gsw-klay-leaves-2024", "role": "later_calculus"},
                ],
                broken_path=(
                    "If Golden State drafts a material creator/shooter instead of Wiseman, "
                    "the failed-big succession dead end never occurs in its historical form."
                ),
                teams_reached=[tid],
                players_reached=["james-wiseman", "tyrese-maxey", "desmond-bane"],
                immediate_team_impact="No. 2 becomes a bridge piece rather than a miss.",
                league_impact="Changes West contender construction around aging stars.",
                long_range_consequence=(
                    "Later roster calculus around Klay/Butler/Porzingis eras shifts without "
                    "inventing exact trades."
                ),
                human_organizational_consequence=(
                    "FO credibility and succession anxiety change if the 2020 pick lands."
                ),
                source_ids=[S["draft"], S["wiseman"], S["gsw_hist"], S["klay"]],
                terminal_claim_tier=CLAIM["inf"],
                confidence="Medium",
                cannot_safely_conclude="No guaranteed extra title; no invented replacement trades.",
            )
        ],
        reactions=[
            reaction(
                reaction_id="gsw-draft-night-wiseman-split",
                source_ids=[S["draft"], S["ringer"], S["espn"]],
                author_or_person="Draft media",
                outlet="NBA.com / The Ringer / ESPN",
                publication_date="2020-11-18",
                teams=[tid],
                players=["james-wiseman"],
                event_ids=["gsw-2020-draft-wiseman-2"],
                audience_lane="draft_scouting",
                reaction_timing="draft_night",
                position="Tools big fits Warriors archetypes; some preferred a more ready contributor.",
                sentiment="mixed",
                confidence="Medium",
                content_modes=["scouting", "opinion"],
                independence_groups=["nba-official", "ringer-group", "espn-group"],
                consensus_label="contested",
                paraphrase=(
                    "Draft night split between archetype fit optimism and readiness skepticism."
                ),
                why_it_matters="Classic world-vs-nerds: scheme fit vs available-creation critiques.",
                usage_limitations="Do not flatten into unanimous approval or doom.",
            )
        ],
        story_seeds=[
            seed(
                seed_id="gsw-seed-succession-bridge",
                pattern_id="dynasty_succession_bridge_appears",
                summary="Maxey/Bane at No. 2 converts Wiseman miss into a Curry-era bridge narrative.",
                teams=[tid],
                players=["tyrese-maxey", "desmond-bane", "james-wiseman"],
                hinge_ids=["gsw-wiseman-miss-to-bridge"],
                claim_tier=CLAIM["inf"],
                recommended_status="ready_for_calibration",
                evidence_readiness="high",
                cover_worthiness="high_as_rabbit_or_secondary_lead",
            )
        ],
    )


def charlotte() -> dict:
    tid = "charlotte-hornets"
    return pack(
        identity_doc=identity(
            team_id=tid,
            team_name="Charlotte Hornets",
            conference="east",
            division="Southeast",
            research_depth="deep",
            coverage_status="priority_a_deep",
            competitive_phase_2020="retooling",
            organizational_direction_2020=(
                "Find a franchise initiator and public identity for a young East roster."
            ),
            core_players_2020=["name:terry-rozier", "name:pj-washington", "name:gordon-hayward"],
            coach_2020="James Borrego",
            decision_makers_2020=["Mitch Kupchak"],
            public_roster_priorities=[
                priority(
                    CLAIM["char"],
                    "Draft an offensive hub who can organize pace-and-space basketball.",
                    [S["lamelo_roy"], S["draft"]],
                )
            ],
            draft_assets_and_constraints="Owned 2020 No. 3 overall pick.",
            immediate_basketball_needs=["Lead creation", "Brand centerpiece", "Pick-and-roll engine"],
            team_identity_style={
                **priority(
                    CLAIM["char"],
                    "Searching for a modern identity rather than defending a finished one.",
                    [S["lamelo_roy"], S["hub"]],
                )
            },
            locker_room_foundation={
                **priority(
                    CLAIM["inf"],
                    "Young roster with room for a featured teenager to become the voice.",
                    [S["lamelo_roy"]],
                    "Low",
                )
            },
            starting_state_confidence="Medium",
            major_gaps=["Availability/injury narrative needs tighter medical-sourced limits"],
        ),
        timeline_events=[
            event(
                event_id="cha-2020-draft-lamelo-3",
                date="2020-11-18",
                year=2020,
                season_id="2020-21",
                event_type="draft_selection",
                teams=[tid],
                players=["lamelo-ball"],
                description="Charlotte selects LaMelo Ball No. 3 overall.",
                source_ids=[S["draft"], S["bref"]],
                claim_tier=CLAIM["fact"],
                certainty="certain",
                impact_domains=["draft_path", "organizational_identity"],
                downstream_event_ids=["cha-lamelo-roy-identity"],
                counterfactual_candidate=True,
                lead_eligibility="inactive_future_lead",
            ),
            event(
                event_id="cha-lamelo-roy-identity",
                date="2021-06-15",
                year=2021,
                season_id="2020-21",
                event_type="award_identity",
                teams=[tid],
                players=["lamelo-ball"],
                description=(
                    "LaMelo wins Rookie of the Year and becomes Charlotte's offensive "
                    "and cultural centerpiece."
                ),
                source_ids=[S["lamelo_roy"], S["nba"]],
                claim_tier=CLAIM["fact"],
                certainty="certain",
                required_prior_event_id="cha-2020-draft-lamelo-3",
                impact_domains=["organizational_identity", "player_personality"],
                counterfactual_candidate=True,
                lead_eligibility="inactive_future_lead",
            ),
        ],
        human_context=[
            human(
                context_id="cha-lamelo-public-identity",
                subject="lamelo-ball",
                start_season="2020-21",
                end_season="2025-26",
                domains=["organizational_identity", "fan_connection", "emotional_tone"],
                source_said=(
                    "LaMelo is framed as Charlotte's style engine and face-of-franchise guard."
                ),
                multi_source_agreement=(
                    "Even when wins lag, identity coverage remains LaMelo-centered."
                ),
                brain_inference=(
                    "A Maxey-at-3 board swaps Charlotte into a scoring-creation identity "
                    "and erases the LaMelo-centered brand path in Charlotte."
                ),
                editorial_projection="",
                cannot_safely_conclude="Cannot invent LaMelo's alternate destination or Charlotte titles.",
                source_ids=[S["lamelo_roy"], S["hub"], S["espn"]],
            )
        ],
        hinges=[
            hinge(
                hinge_id="cha-lamelo-identity-hinge",
                required_prior_facts=["LaMelo drafted by Charlotte at No. 3"],
                causal_nodes=[
                    {"event_id": "cha-2020-draft-lamelo-3", "role": "trigger"},
                    {"event_id": "cha-lamelo-roy-identity", "role": "identity"},
                ],
                broken_path="No LaMelo path in Charlotte means no LaMelo-era Hornets identity.",
                teams_reached=[tid],
                players_reached=["lamelo-ball", "tyrese-maxey"],
                immediate_team_impact="Offensive hub and brand centerpiece change.",
                league_impact="East lottery identity narratives rewrite.",
                long_range_consequence="Later roster building no longer orbits LaMelo availability/style.",
                human_organizational_consequence="Public personality of the franchise changes.",
                source_ids=[S["draft"], S["lamelo_roy"]],
                terminal_claim_tier=CLAIM["inf"],
                confidence="Medium",
                cannot_safely_conclude="Do not invent alternate Charlotte stars outside Top 3.",
            )
        ],
        reactions=[
            reaction(
                reaction_id="cha-lamelo-draft-excitement",
                source_ids=[S["lamelo_roy"], S["draft"], S["yahoo"]],
                author_or_person="Draft / entertainment media",
                outlet="NBA.com / Yahoo / ROY coverage",
                publication_date="2020-11-18",
                teams=[tid],
                players=["lamelo-ball"],
                event_ids=["cha-2020-draft-lamelo-3"],
                audience_lane="national_analysis",
                reaction_timing="draft_night",
                position="Highest-upside initiator and cultural event at 3.",
                sentiment="excited",
                confidence="Medium",
                content_modes=["opinion", "scouting"],
                independence_groups=["lamelo-roy", "nba-official", "yahoo-group"],
                consensus_label="broad_consensus",
                paraphrase="LaMelo was widely treated as the entertainment/creation prize of the tier.",
                why_it_matters="Shows identity stakes beyond pure fit sheets.",
                usage_limitations="Entertainment consensus ≠ winning consensus.",
            )
        ],
        story_seeds=[
            seed(
                seed_id="cha-seed-identity-swap",
                pattern_id="player_personality_changes_public_identity",
                summary="Maxey at 3 replaces LaMelo-centered Hornets public identity.",
                teams=[tid],
                players=["lamelo-ball", "tyrese-maxey"],
                hinge_ids=["cha-lamelo-identity-hinge"],
                claim_tier=CLAIM["inf"],
                recommended_status="ready_for_calibration",
                evidence_readiness="medium",
                cover_worthiness="high_on_charlotte_boards",
            )
        ],
    )


def philadelphia() -> dict:
    tid = "philadelphia-76ers"
    return pack(
        identity_doc=identity(
            team_id=tid,
            team_name="Philadelphia 76ers",
            conference="east",
            division="Atlantic",
            research_depth="deep",
            coverage_status="priority_a_deep",
            competitive_phase_2020="contending",
            organizational_direction_2020=(
                "Surround Joel Embiid with creation and sustain an all-in East contender window."
            ),
            core_players_2020=["name:joel-embiid", "name:ben-simmons"],
            coach_2020="Doc Rivers (2020-21)",
            decision_makers_2020=["Daryl Morey", "name:elton-brand-era-context"],
            public_roster_priorities=[
                priority(
                    CLAIM["char"],
                    "Add guard creation and maintain star-window aggression.",
                    [S["maxey_heart"], S["draft"]],
                )
            ],
            draft_assets_and_constraints="Owned 2020 No. 21 pick (Maxey historical path).",
            immediate_basketball_needs=["Guard creation", "Shooting", "Halfcourt pressure"],
            team_identity_style={
                **priority(
                    CLAIM["char"],
                    "Star-led Process aftermath still hunting a stable complementary engine.",
                    [S["maxey_heart"], S["hub"]],
                )
            },
            locker_room_foundation={
                **priority(
                    CLAIM["char"],
                    "Embiid-centered; later Maxey becomes emotional/competitive bridge in coverage.",
                    [S["maxey_heart"], S["maxey_cares"]],
                )
            },
            starting_state_confidence="High",
            major_gaps=[
                "Morey/Brown negotiation texture still mostly national",
                "Fan reaction diversity across Philly media still incomplete",
            ],
        ),
        timeline_events=[
            event(
                event_id="phi-2020-draft-maxey-21",
                date="2020-11-18",
                year=2020,
                season_id="2020-21",
                event_type="draft_selection",
                teams=[tid],
                players=["tyrese-maxey"],
                description="Philadelphia selects Tyrese Maxey at No. 21.",
                source_ids=[S["draft"], S["bref"]],
                claim_tier=CLAIM["fact"],
                certainty="certain",
                impact_domains=["draft_path"],
                downstream_event_ids=[
                    "phi-maxey-becomes-foundation",
                    "phi-jaylen-brown-2026",
                    "phi-lebron-2026",
                ],
                counterfactual_candidate=True,
                lead_eligibility="inactive_future_lead",
            ),
            event(
                event_id="phi-maxey-becomes-foundation",
                date="2025-01-15",
                year=2025,
                season_id="2024-25",
                event_type="organizational_identity",
                teams=[tid],
                players=["tyrese-maxey", "name:joel-embiid"],
                description=(
                    "Maxey is characterized as Philadelphia's competitive and emotional "
                    "foundation beside Embiid."
                ),
                source_ids=[S["maxey_heart"], S["maxey_cares"], S["mvp"]],
                claim_tier=CLAIM["char"],
                certainty="strong_inference",
                required_prior_event_id="phi-2020-draft-maxey-21",
                impact_domains=["leadership", "organizational_identity", "recruitment_attractiveness"],
                counterfactual_candidate=True,
                lead_eligibility="inactive_future_lead",
            ),
            event(
                event_id="phi-jaylen-brown-2026",
                date="2026-02-01",
                year=2026,
                season_id="2025-26",
                event_type="trade",
                teams=[tid, "boston-celtics"],
                players=["name:jaylen-brown"],
                description="Philadelphia acquires Jaylen Brown in a historical 2026 all-in step.",
                source_ids=[S["brown"]],
                claim_tier=CLAIM["fact"],
                certainty="certain",
                required_prior_event_id="phi-maxey-becomes-foundation",
                downstream_event_ids=["phi-lebron-2026"],
                impact_domains=["all_in", "front_office_direction"],
                counterfactual_candidate=True,
                lead_eligibility="inactive_future_lead",
            ),
            event(
                event_id="phi-lebron-2026",
                date="2026-07-01",
                year=2026,
                season_id="2025-26",
                event_type="star_arrival",
                teams=[tid, "los-angeles-lakers"],
                players=["name:lebron-james", "tyrese-maxey", "name:jaylen-brown", "name:joel-embiid"],
                description=(
                    "LeBron James joins Philadelphia in the 2026 offseason, landing "
                    "on the Maxey–Brown–Embiid destination form."
                ),
                source_ids=[S["lebron_sign"], S["lebron_fit"], S["lebron_fa"]],
                claim_tier=CLAIM["fact"],
                certainty="certain",
                required_prior_event_id="phi-jaylen-brown-2026",
                impact_domains=["legacy", "recruitment_attractiveness"],
                counterfactual_candidate=True,
                lead_eligibility="inactive_future_lead",
            ),
        ],
        human_context=[
            human(
                context_id="phi-maxey-heart-soul",
                subject="tyrese-maxey",
                start_season="2022-23",
                end_season="2025-26",
                domains=[
                    "leadership",
                    "locker_room",
                    "relationship_building",
                    "recruitment_attractiveness",
                ],
                source_said=(
                    "Reviewed coverage calls Maxey the heart-and-soul / energetic leader "
                    "elevating Philadelphia beside Embiid."
                ),
                multi_source_agreement=(
                    "Official and national characterizations agree Maxey is organizationally "
                    "central, not merely a scorer."
                ),
                brain_inference=(
                    "Without Maxey, Philadelphia is less likely to sustain the same all-in "
                    "credibility that produced the Brown step and LeBron destination."
                ),
                editorial_projection=(
                    "LeBron never joins Philadelphia in 2026 in boards that pull Maxey."
                ),
                cannot_safely_conclude=(
                    "Cannot invent alternate LeBron destinations or declare titles."
                ),
                source_ids=[S["maxey_heart"], S["maxey_cares"], S["mvp"], S["lebron_fit"]],
                claim_tier=CLAIM["char"],
            )
        ],
        hinges=[
            hinge(
                hinge_id="phi-maxey-lebron-destination-hinge",
                required_prior_facts=[
                    "Maxey remains Philadelphia's draft path",
                    "Maxey becomes organizational foundation",
                    "Brown move and LeBron signing occur historically in 2026 sequence",
                ],
                causal_nodes=[
                    {"event_id": "phi-2020-draft-maxey-21", "role": "trigger"},
                    {"event_id": "phi-maxey-becomes-foundation", "role": "culture"},
                    {"event_id": "phi-jaylen-brown-2026", "role": "all_in"},
                    {"event_id": "phi-lebron-2026", "role": "destination"},
                ],
                broken_path=(
                    "Pulling Maxey into the Top 3 erases the historical Sixers destination "
                    "spine that ends with LeBron in 2026."
                ),
                teams_reached=[tid, "los-angeles-lakers", "boston-celtics"],
                players_reached=["tyrese-maxey", "name:lebron-james", "name:jaylen-brown"],
                immediate_team_impact="Late-first steal and cultural foundation removed.",
                league_impact="Legacy destination and East superteam construction rewrite.",
                long_range_consequence="2026 LeBron-to-Philly endpoint never exists in historical form.",
                human_organizational_consequence=(
                    "Process-era credibility and recruitment attractiveness change."
                ),
                source_ids=[
                    S["draft"],
                    S["maxey_heart"],
                    S["maxey_cares"],
                    S["brown"],
                    S["lebron_sign"],
                    S["lebron_fit"],
                ],
                terminal_claim_tier=CLAIM["proj"],
                confidence="Medium",
                cannot_safely_conclude=(
                    "Projection may lead only after calibration/evidence gate; no invented "
                    "alternate destination or rings."
                ),
            )
        ],
        reactions=[
            reaction(
                reaction_id="phi-maxey-heart-soul-coverage",
                source_ids=[S["maxey_heart"], S["maxey_cares"], S["mvp"]],
                author_or_person="NBA.com / The Athletic feature framing",
                outlet="NBA.com",
                publication_date="2025-01-01",
                teams=[tid],
                players=["tyrese-maxey"],
                event_ids=["phi-maxey-becomes-foundation"],
                audience_lane="national_analysis",
                reaction_timing="multi_year_hindsight",
                position="Maxey as heart-and-soul foundation, not just box-score star.",
                sentiment="affirming",
                confidence="Medium",
                content_modes=["opinion", "reporting"],
                independence_groups=["maxey-heart", "maxey-cares", "mvp-ladder"],
                consensus_label="broad_consensus",
                paraphrase=(
                    "By mid-decade, coverage treats Maxey as Philadelphia's emotional and "
                    "competitive stabilizer."
                ),
                why_it_matters="Human layer that statistics miss; key Gold A evidence.",
                usage_limitations="Characterization ≠ universal trait; keep time-scoped.",
            )
        ],
        story_seeds=[
            seed(
                seed_id="phi-seed-lebron-destination",
                pattern_id="future_destination_loses_foundation",
                summary="Maxey removal breaks Philly's 2026 LeBron destination foundation.",
                teams=[tid],
                players=["tyrese-maxey", "name:lebron-james"],
                hinge_ids=["phi-maxey-lebron-destination-hinge"],
                claim_tier=CLAIM["proj"],
                recommended_status="supporting_only",
                evidence_readiness="high_already_live_in_v2",
                cover_worthiness="already_gold_a",
            )
        ],
        notes="Aligns with live Results Brain v2 Maxey chain; new seeds stay inactive duplicates.",
    )


def sacramento() -> dict:
    tid = "sacramento-kings"
    return pack(
        identity_doc=identity(
            team_id=tid,
            team_name="Sacramento Kings",
            conference="west",
            division="Pacific",
            research_depth="deep",
            coverage_status="priority_a_deep",
            competitive_phase_2020="stalled",
            organizational_direction_2020="End lottery cycling by stabilizing creation and frontcourt balance.",
            core_players_2020=["name:deaaron-fox", "name:buddy-hield"],
            coach_2020="Luke Walton (2020-21)",
            decision_makers_2020=["Monte McNair"],
            public_roster_priorities=[
                priority(
                    CLAIM["char"],
                    "Add creation/shooting balance around Fox.",
                    [S["hali_trade"], S["draft"]],
                )
            ],
            draft_assets_and_constraints="Owned 2020 No. 12 pick (Haliburton path).",
            immediate_basketball_needs=["Secondary creation", "Shooting", "Two-way guard value"],
            team_identity_style={
                **priority(
                    CLAIM["char"],
                    "Long-running lottery franchise hunting a stable complementary engine.",
                    [S["hali_trade"], S["hub"]],
                )
            },
            locker_room_foundation={
                **priority(
                    CLAIM["inf"],
                    "Fox as face; culture still unsettled entering 2020.",
                    [S["hub"]],
                    "Low",
                )
            },
            starting_state_confidence="Medium",
            major_gaps=["Local drought-narrative primary sources still thin"],
        ),
        timeline_events=[
            event(
                event_id="sac-2020-draft-haliburton-12",
                date="2020-11-18",
                year=2020,
                season_id="2020-21",
                event_type="draft_selection",
                teams=[tid],
                players=["tyrese-haliburton"],
                description="Sacramento selects Tyrese Haliburton at No. 12.",
                source_ids=[S["draft"], S["bref"]],
                claim_tier=CLAIM["fact"],
                certainty="certain",
                impact_domains=["draft_path"],
                downstream_event_ids=["sac-hali-sabonis-trade-2022"],
                counterfactual_candidate=True,
                lead_eligibility="inactive_future_lead",
            ),
            event(
                event_id="sac-hali-sabonis-trade-2022",
                date="2022-02-08",
                year=2022,
                season_id="2021-22",
                event_type="trade",
                teams=[tid, "indiana-pacers"],
                players=["tyrese-haliburton", "name:domantas-sabonis"],
                description=(
                    "Sacramento trades Haliburton to Indiana for Domantas Sabonis "
                    "(historical package identity)."
                ),
                source_ids=[S["hali_trade"], S["nba"]],
                claim_tier=CLAIM["fact"],
                certainty="certain",
                required_prior_event_id="sac-2020-draft-haliburton-12",
                impact_domains=["downstream_trade", "team_building"],
                counterfactual_candidate=True,
                lead_eligibility="inactive_future_lead",
            ),
        ],
        human_context=[
            human(
                context_id="sac-sabonis-recenter",
                subject="name:domantas-sabonis",
                start_season="2021-22",
                end_season="2024-25",
                domains=["organizational_identity", "team_building"],
                source_said="Post-trade coverage reframes Sacramento around Sabonis–Fox pairing.",
                multi_source_agreement="Trade is treated as the hinge ending one construction and starting another.",
                brain_inference="If Haliburton never lands in Sacramento, this exact trade cannot occur.",
                editorial_projection="",
                cannot_safely_conclude="Cannot declare drought ending as certain in counterfactuals.",
                source_ids=[S["hali_trade"], S["nba"]],
                claim_tier=CLAIM["inf"],
            )
        ],
        hinges=[
            hinge(
                hinge_id="sac-hali-sabonis-trade-hinge",
                required_prior_facts=["Haliburton is a Sacramento asset in Feb 2022"],
                causal_nodes=[
                    {"event_id": "sac-2020-draft-haliburton-12", "role": "trigger"},
                    {"event_id": "sac-hali-sabonis-trade-2022", "role": "erasure_point"},
                ],
                broken_path="No Sacramento Haliburton means no Haliburton-for-Sabonis trade in historical form.",
                teams_reached=[tid, "indiana-pacers"],
                players_reached=["tyrese-haliburton", "name:domantas-sabonis"],
                immediate_team_impact="Sacramento loses both the Haliburton path and Sabonis return path.",
                league_impact="Two franchise identities (IND creation; SAC frontcourt) lose their hinge.",
                long_range_consequence="Both West and East constructions diverge from real history.",
                human_organizational_consequence="FO credibility narratives tied to that swing trade rewrite.",
                source_ids=[S["draft"], S["hali_trade"]],
                terminal_claim_tier=CLAIM["fact"],
                confidence="High",
                cannot_safely_conclude="Do not invent replacement trade packages or drought outcomes as fact.",
            )
        ],
        reactions=[
            reaction(
                reaction_id="sac-trade-night-shock",
                source_ids=[S["hali_trade"], S["espn"], S["yahoo"]],
                author_or_person="National NBA desks",
                outlet="NBA transaction coverage / ESPN / Yahoo",
                publication_date="2022-02-08",
                teams=[tid, "indiana-pacers"],
                players=["tyrese-haliburton", "name:domantas-sabonis"],
                event_ids=["sac-hali-sabonis-trade-2022"],
                audience_lane="transaction_reporting",
                reaction_timing="immediate_aftermath",
                position="Shock swap of young creation for established big.",
                sentiment="polarized",
                confidence="Medium",
                content_modes=["reporting", "opinion"],
                independence_groups=["hali-trade", "espn-group", "yahoo-group"],
                consensus_label="contested",
                paraphrase="Immediate reaction split between process skepticism and fit optimism.",
                why_it_matters="Famous trade hinges need contested contemporary reaction, not only hindsight winners.",
                usage_limitations="Aftermath polarity ≠ final truth.",
            )
        ],
        story_seeds=[
            seed(
                seed_id="sac-seed-famous-trade",
                pattern_id="famous_trade_never_possible",
                summary="Pulling Haliburton into Top 3 erases Sabonis trade hinge.",
                teams=[tid, "indiana-pacers"],
                players=["tyrese-haliburton"],
                hinge_ids=["sac-hali-sabonis-trade-hinge"],
                claim_tier=CLAIM["fact"],
                recommended_status="ready_for_calibration",
                evidence_readiness="high",
                cover_worthiness="high",
            )
        ],
    )


def indiana() -> dict:
    tid = "indiana-pacers"
    return pack(
        identity_doc=identity(
            team_id=tid,
            team_name="Indiana Pacers",
            conference="east",
            division="Central",
            research_depth="deep",
            coverage_status="priority_a_deep",
            competitive_phase_2020="stalled",
            organizational_direction_2020="Find a lead creator to escape mid-tier East stasis.",
            core_players_2020=["name:domantas-sabonis", "name:malcolm-brogdon"],
            coach_2020="Nate Bjorkgren (2020-21)",
            decision_makers_2020=["Chad Buchanan", "name:kevin-pritchard-era-context"],
            public_roster_priorities=[
                priority(
                    CLAIM["char"],
                    "Acquire primary creation; later rebuild around pace/passing.",
                    [S["hali_trade"], S["espn"]],
                )
            ],
            draft_assets_and_constraints="No Top 3 pick; Haliburton arrives via 2022 trade.",
            immediate_basketball_needs=["Lead creator", "Modern offensive identity"],
            team_identity_style={
                **priority(
                    CLAIM["char"],
                    "Steady East team without a signature offensive engine in 2020.",
                    [S["hali_trade"], S["hub"]],
                )
            },
            locker_room_foundation={
                **priority(
                    CLAIM["inf"],
                    "Professional mid-tier culture awaiting a transformative creator.",
                    [S["hub"]],
                    "Low",
                )
            },
            starting_state_confidence="Medium",
            major_gaps=["Post-trade Carlisle culture local sourcing can be deepened"],
        ),
        timeline_events=[
            event(
                event_id="ind-hali-acquired-2022",
                date="2022-02-08",
                year=2022,
                season_id="2021-22",
                event_type="trade",
                teams=[tid, "sacramento-kings"],
                players=["tyrese-haliburton", "name:domantas-sabonis"],
                description="Indiana acquires Haliburton for Sabonis in the historical swap.",
                source_ids=[S["hali_trade"], S["nba"]],
                claim_tier=CLAIM["fact"],
                certainty="certain",
                impact_domains=["downstream_trade", "organizational_identity"],
                downstream_event_ids=["ind-hali-offense-identity"],
                counterfactual_candidate=True,
                lead_eligibility="inactive_future_lead",
            ),
            event(
                event_id="ind-hali-offense-identity",
                date="2024-05-01",
                year=2024,
                season_id="2023-24",
                event_type="organizational_identity",
                teams=[tid],
                players=["tyrese-haliburton"],
                description=(
                    "Indiana's offense becomes organized around Haliburton's creation "
                    "and pace identity."
                ),
                source_ids=[S["hali_trade"], S["espn"], S["ringer"]],
                claim_tier=CLAIM["char"],
                certainty="strong_inference",
                required_prior_event_id="ind-hali-acquired-2022",
                impact_domains=["organizational_identity", "contender_window"],
                counterfactual_candidate=True,
                lead_eligibility="inactive_future_lead",
            ),
        ],
        human_context=[
            human(
                context_id="ind-hali-passing-identity",
                subject="tyrese-haliburton",
                start_season="2022-23",
                end_season="2025-26",
                domains=["organizational_identity", "emotional_tone"],
                source_said="Haliburton framed as the joyful engine of Indiana's modern offense.",
                multi_source_agreement="Franchise direction becomes Haliburton-centered after the trade.",
                brain_inference="Without the trade path, Indiana never receives that creation engine historically.",
                editorial_projection="",
                cannot_safely_conclude="Cannot invent Indiana's alternate creator acquisition.",
                source_ids=[S["hali_trade"], S["espn"]],
            )
        ],
        hinges=[
            hinge(
                hinge_id="ind-hali-identity-depends-on-trade",
                required_prior_facts=["Haliburton available from Sacramento in 2022"],
                causal_nodes=[
                    {"event_id": "ind-hali-acquired-2022", "role": "trigger"},
                    {"event_id": "ind-hali-offense-identity", "role": "identity"},
                ],
                broken_path="Top 3 Haliburton boards erase Indiana's historical Haliburton identity path.",
                teams_reached=[tid, "sacramento-kings"],
                players_reached=["tyrese-haliburton"],
                immediate_team_impact="Creation engine never arrives via that trade.",
                league_impact="East rising-offense narrative loses its historical organizer.",
                long_range_consequence="Pacers contention construction requires a different hinge.",
                human_organizational_consequence="Public joy/pace identity tied to Hali does not form the same way.",
                source_ids=[S["hali_trade"], S["draft"]],
                terminal_claim_tier=CLAIM["inf"],
                confidence="Medium",
                cannot_safely_conclude="No invented replacement star or Finals claims.",
            )
        ],
        reactions=[
            reaction(
                reaction_id="ind-hindsight-trade-win",
                source_ids=[S["hali_trade"], S["ringer"], S["espn"]],
                author_or_person="Hindsight analysts",
                outlet="The Ringer / ESPN retrospectives",
                publication_date="2024-05-15",
                teams=[tid],
                players=["tyrese-haliburton"],
                event_ids=["ind-hali-offense-identity"],
                audience_lane="hindsight_retrospective",
                reaction_timing="multi_year_hindsight",
                position="Trade ages as franchise-defining win for Indiana.",
                sentiment="vindicated",
                confidence="Medium",
                content_modes=["retrospective", "opinion"],
                independence_groups=["hali-trade", "ringer-group", "espn-group"],
                consensus_label="broad_consensus",
                paraphrase="By 2024, hindsight largely calls the Haliburton acquisition transformative.",
                why_it_matters="Contrast with contested trade-night reaction in Sacramento pack.",
                usage_limitations="Hindsight winner narratives can over-smooth trade-night uncertainty.",
            )
        ],
        story_seeds=[
            seed(
                seed_id="ind-seed-creation-identity",
                pattern_id="homegrown_identity_disappears",
                summary="Haliburton Top 3 pull erases Indiana's post-trade creation identity path.",
                teams=[tid],
                players=["tyrese-haliburton"],
                hinge_ids=["ind-hali-identity-depends-on-trade"],
                claim_tier=CLAIM["inf"],
                recommended_status="ready_for_calibration",
                evidence_readiness="high",
                cover_worthiness="high",
            )
        ],
    )


def memphis() -> dict:
    tid = "memphis-grizzlies"
    return pack(
        identity_doc=identity(
            team_id=tid,
            team_name="Memphis Grizzlies",
            conference="west",
            division="Southwest",
            research_depth="deep",
            coverage_status="priority_a_deep",
            competitive_phase_2020="rising",
            organizational_direction_2020="Add shooting/secondary creation to a young defense-first core.",
            core_players_2020=["name:ja-morant", "name:jaren-jackson-jr"],
            coach_2020="Taylor Jenkins",
            decision_makers_2020=["Zach Kleiman"],
            public_roster_priorities=[
                priority(
                    CLAIM["char"],
                    "Spacing and secondary creation beside Ja / JJJ.",
                    [S["bane_mip"], S["bane_route"]],
                )
            ],
            draft_assets_and_constraints="Receives Bane via 2020 draft-night routing with Boston.",
            immediate_basketball_needs=["Shooting", "Secondary creation", "Wing scoring"],
            team_identity_style={
                **priority(
                    CLAIM["char"],
                    "Young, fast, physical, defense-first rising core.",
                    [S["bane_co"], S["wcsf"]],
                )
            },
            locker_room_foundation={
                **priority(
                    CLAIM["char"],
                    "Ja-centered energy; Bane later becomes low-maintenance co-star presence.",
                    [S["bane_co"], S["bane_mip"]],
                )
            },
            starting_state_confidence="Medium",
            major_gaps=["Post-Bane trade (if modeled later) needs separate dated nodes"],
        ),
        timeline_events=[
            event(
                event_id="mem-bane-routing-2020",
                date="2020-11-18",
                year=2020,
                season_id="2020-21",
                event_type="draft_night_routing",
                teams=[tid, "boston-celtics"],
                players=["desmond-bane"],
                description="Bane reaches Memphis via the historical late-first draft-night path.",
                source_ids=[S["bane_route"], S["draft"], S["bref"]],
                claim_tier=CLAIM["fact"],
                certainty="certain",
                impact_domains=["draft_path"],
                downstream_event_ids=["mem-bane-mip-role", "mem-2022-wcsf-bane"],
                counterfactual_candidate=True,
                lead_eligibility="inactive_future_lead",
            ),
            event(
                event_id="mem-bane-mip-role",
                date="2022-01-15",
                year=2022,
                season_id="2021-22",
                event_type="player_development",
                teams=[tid],
                players=["desmond-bane"],
                description="Bane develops into a most-improved shooting/secondary-creation co-star.",
                source_ids=[S["bane_mip"], S["bane_co"]],
                claim_tier=CLAIM["char"],
                certainty="strong_inference",
                required_prior_event_id="mem-bane-routing-2020",
                impact_domains=["shooting", "secondary_creation", "team_culture"],
                counterfactual_candidate=True,
                lead_eligibility="inactive_future_lead",
            ),
            event(
                event_id="mem-2022-wcsf-bane",
                date="2022-05-01",
                year=2022,
                season_id="2021-22",
                event_type="playoff_series",
                teams=[tid, "golden-state-warriors"],
                players=["desmond-bane"],
                description=(
                    "Bane is a material participant in the 2022 West semifinal vs Golden State."
                ),
                source_ids=[S["wcsf"], S["g5"], S["bane_co"]],
                claim_tier=CLAIM["fact"],
                certainty="certain",
                required_prior_event_id="mem-bane-mip-role",
                impact_domains=["rivalry", "contender_window"],
                counterfactual_candidate=True,
                lead_eligibility="inactive_future_lead",
            ),
        ],
        human_context=[
            human(
                context_id="mem-bane-costar-presence",
                subject="desmond-bane",
                start_season="2021-22",
                end_season="2023-24",
                domains=["team_culture", "secondary_creation"],
                source_said="Bane framed as low-maintenance co-star growth beside Memphis young core.",
                multi_source_agreement="Shooting leap + secondary creation are the agreed value.",
                brain_inference="Removing Bane changes both Memphis spacing and the rivalry personality vs GSW.",
                editorial_projection="",
                cannot_safely_conclude="Cannot declare alternate series winners.",
                source_ids=[S["bane_mip"], S["bane_co"], S["wcsf"]],
            )
        ],
        hinges=[
            hinge(
                hinge_id="mem-bane-rivalry-hinge",
                required_prior_facts=["Bane available for Memphis draft-night path"],
                causal_nodes=[
                    {"event_id": "mem-bane-routing-2020", "role": "trigger"},
                    {"event_id": "mem-bane-mip-role", "role": "development"},
                    {"event_id": "mem-2022-wcsf-bane", "role": "rivalry"},
                ],
                broken_path="Bane Top 3 pull erases Memphis spacing co-star and 2022 rivalry participation form.",
                teams_reached=[tid, "golden-state-warriors", "boston-celtics"],
                players_reached=["desmond-bane"],
                immediate_team_impact="Spacing/secondary creation hole beside Ja/JJJ.",
                league_impact="Warriors–Grizzlies rivalry conditions change.",
                long_range_consequence="Rising-Grizzlies personality loses a defining wing threat.",
                human_organizational_consequence="Quiet co-star glue/professionalism path never arrives.",
                source_ids=[S["bane_route"], S["bane_mip"], S["bane_co"], S["wcsf"], S["g5"]],
                terminal_claim_tier=CLAIM["inf"],
                confidence="Medium",
                cannot_safely_conclude="No alternate series winner; no invented Bane destination beyond Top 3.",
            )
        ],
        reactions=[
            reaction(
                reaction_id="mem-bane-steal-hindsight",
                source_ids=[S["bane_mip"], S["bane_co"], S["ringer"]],
                author_or_person="Retrospective draft analysts",
                outlet="NBA.com / The Ringer",
                publication_date="2022-06-01",
                teams=[tid],
                players=["desmond-bane"],
                event_ids=["mem-bane-mip-role"],
                audience_lane="hindsight_retrospective",
                reaction_timing="multi_year_hindsight",
                position="Late-first steal that changed how wings were valued.",
                sentiment="vindicated",
                confidence="Medium",
                content_modes=["retrospective", "film_work"],
                independence_groups=["bane-mip", "bane-co", "ringer-group"],
                consensus_label="broad_consensus",
                paraphrase="Hindsight treats Bane as a scouting-process parable, not a trivia wing.",
                why_it_matters="Supports late-pick valuation and quiet-role-player patterns.",
                usage_limitations="Steal narrative can inflate inevitability.",
            )
        ],
        story_seeds=[
            seed(
                seed_id="mem-seed-rivalry-conditions",
                pattern_id="rivalry_never_develops_same_conditions",
                summary="Bane removal + GSW upgrade rewrites 2022 rivalry conditions.",
                teams=[tid, "golden-state-warriors"],
                players=["desmond-bane"],
                hinge_ids=["mem-bane-rivalry-hinge"],
                claim_tier=CLAIM["inf"],
                recommended_status="supporting_only",
                evidence_readiness="high_already_live_in_v2",
                cover_worthiness="already_gold_c_adjacent",
            )
        ],
    )


CORE_BUILDERS = {
    "minnesota-timberwolves": minnesota,
    "golden-state-warriors": golden_state,
    "charlotte-hornets": charlotte,
    "philadelphia-76ers": philadelphia,
    "sacramento-kings": sacramento,
    "indiana-pacers": indiana,
    "memphis-grizzlies": memphis,
}
