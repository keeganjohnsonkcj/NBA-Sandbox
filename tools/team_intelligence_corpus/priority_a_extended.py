"""Additional Priority A deep packs tied to 2020–26 dependencies."""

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
    "brown": "nba-jaylen-brown-trade-sixers",
    "lebron_sign": "nba-lebron-sixers-signing",
    "klay": "nba-klay-thompson-dallas-2024",
    "bane_route": "ti-bane-draft-night-routing",
    "wiseman": "ti-wiseman-warriors-outcome",
    "lavine": "ti-bulls-lavine-era-context",
    "cavs": "ti-cavs-mobley-allen-core",
    "trae": "ti-hawks-trae-window",
    "cade": "ti-pistons-cade-rebuild",
    "knicks": "ti-knicks-brunson-rise",
    "wiz": "ti-wizards-beal-era-end",
    "spurs": "ti-spurs-wembanyama-reset",
    "celtics": "ti-celtics-banner-window",
    "magic": "ti-magic-paulo-franz-rise",
    "blazers": "ti-blazers-dame-exit",
    "lakers": "ti-lakers-lebron-ad-era",
    "mavs": "ti-luka-mavericks-era-context",
}


def _base_id(
    team_id: str,
    team_name: str,
    conference: str,
    division: str,
    phase: str,
    direction: str,
    cores: list,
    coach: str,
    fos: list,
    needs: list,
    style: str,
    gaps: list,
    priority_text: str,
    draft_assets: str,
    style_sources: list,
):
    return identity(
        team_id=team_id,
        team_name=team_name,
        conference=conference,
        division=division,
        research_depth="deep",
        coverage_status="priority_a_deep",
        competitive_phase_2020=phase,
        organizational_direction_2020=direction,
        core_players_2020=cores,
        coach_2020=coach,
        decision_makers_2020=fos,
        public_roster_priorities=[priority(CLAIM["char"], priority_text, style_sources)],
        draft_assets_and_constraints=draft_assets,
        immediate_basketball_needs=needs,
        team_identity_style={**priority(CLAIM["char"], style, style_sources)},
        locker_room_foundation={
            **priority(CLAIM["inf"], "See human_context rows for time-scoped culture notes.", style_sources, "Low")
        },
        starting_state_confidence="Medium",
        major_gaps=gaps,
    )


def chicago() -> dict:
    tid = "chicago-bulls"
    return pack(
        identity_doc=_base_id(
            tid, "Chicago Bulls", "east", "Central", "retooling",
            "Convert veteran talent into a real East playoff identity after lottery years.",
            ["name:zach-lavine", "name:coby-white"], "Billy Donovan",
            ["Artūras Karnišovas", "name:marc-eusebio-era-context"],
            ["Two-way wing", "Defensive identity", "Halfcourt creation"],
            "Star-scoring Bulls searching for complementary two-way culture.",
            ["Deeper local FO sourcing on Lonzo/Caruso culture still needed"],
            "Add defense and connect Lavine-era offense to winning habits.",
            "No Top 3 pick; league-context and East competition dependencies.",
            [S["lavine"], S["hub"]],
        ),
        timeline_events=[
            event(
                event_id="chi-2021-lavine-vucevic-window",
                date="2021-03-25", year=2021, season_id="2020-21",
                event_type="trade", teams=[tid], players=["name:nikola-vucevic", "name:zach-lavine"],
                description="Chicago loads up around Lavine with Vucevic acquisition, declaring a playoff window.",
                source_ids=[S["lavine"], S["nba"]], claim_tier=CLAIM["fact"], certainty="certain",
                impact_domains=["contender_window", "front_office_direction"],
                counterfactual_candidate=True, lead_eligibility="inactive_support_only",
            ),
            event(
                event_id="chi-window-stalls",
                date="2024-04-15", year=2024, season_id="2023-24",
                event_type="rebuild_decision", teams=[tid], players=["name:zach-lavine"],
                description="Bulls East window stalls into retool/reset pressure rather than sustained contention.",
                source_ids=[S["lavine"], S["espn"]], claim_tier=CLAIM["char"], certainty="strong_inference",
                required_prior_event_id="chi-2021-lavine-vucevic-window",
                impact_domains=["rebuild_duration", "front_office_direction"],
                counterfactual_candidate=True, lead_eligibility="inactive_support_only",
            ),
        ],
        human_context=[
            human(
                context_id="chi-defense-culture-gap", subject=tid,
                start_season="2021-22", end_season="2023-24",
                domains=["team_culture", "organizational_identity"],
                source_said="Coverage repeatedly cites defensive/connective gaps around Lavine-era Bulls.",
                multi_source_agreement="Talent existed; winning habits and two-way identity lagged.",
                brain_inference="Quiet boards that alter East wing/guard scarcity can change Bulls pressure without a Top 3 tie.",
                editorial_projection="",
                cannot_safely_conclude="Cannot invent specific Bulls draft steals outside curated board.",
                source_ids=[S["lavine"], S["espn"], S["hub"]],
            )
        ],
        hinges=[
            hinge(
                hinge_id="chi-east-window-pressure-hinge",
                required_prior_facts=["Bulls declare playoff window around Lavine-era core"],
                causal_nodes=[
                    {"event_id": "chi-2021-lavine-vucevic-window", "role": "all_in_lite"},
                    {"event_id": "chi-window-stalls", "role": "stall"},
                ],
                broken_path="League boards that reshape East creation scarcity change the competitive oxygen around Chicago's stalled window.",
                teams_reached=[tid], players_reached=["name:zach-lavine"],
                immediate_team_impact="Window credibility and trade leverage pressure shift.",
                league_impact="East mid-tier competitive map changes.",
                long_range_consequence="Retool timing and asset strategy diverge.",
                human_organizational_consequence="Fan impatience / FO heat narratives change with East landscape.",
                source_ids=[S["lavine"], S["espn"]],
                terminal_claim_tier=CLAIM["inf"], confidence="Low",
                cannot_safely_conclude="Low confidence as lead; better as conference rabbit hole.",
                lead_eligibility="inactive_support_only",
            )
        ],
        reactions=[
            reaction(
                reaction_id="chi-window-skepticism",
                source_ids=[S["lavine"], S["ringer"], S["espn"]],
                author_or_person="National analysts", outlet="The Ringer / ESPN",
                publication_date="2022-10-01", teams=[tid], players=["name:zach-lavine"],
                event_ids=["chi-2021-lavine-vucevic-window"],
                audience_lane="national_analysis", reaction_timing="one_season_reassessment",
                position="Skeptical that Lavine-era construction was a true contender core.",
                sentiment="skeptical", confidence="Medium",
                content_modes=["opinion"], independence_groups=["lavine-era", "ringer-group", "espn-group"],
                consensus_label="meaningful_minority",
                paraphrase="Many analysts treated Chicago as play-in talented rather than built to last.",
                why_it_matters="World vs nerds: local hope vs national ceiling skepticism.",
                usage_limitations="Not a fan-consensus claim.",
            )
        ],
        story_seeds=[
            seed(
                seed_id="chi-seed-window-stall", pattern_id="rebuild_recession_continues",
                summary="East landscape shifts prolong Chicago's stalled-window pressure.",
                teams=[tid], players=["name:zach-lavine"],
                hinge_ids=["chi-east-window-pressure-hinge"], claim_tier=CLAIM["inf"],
                recommended_status="needs_research", evidence_readiness="medium",
                cover_worthiness="supporting",
            )
        ],
    )


def cleveland() -> dict:
    tid = "cleveland-cavaliers"
    return pack(
        identity_doc=_base_id(
            tid, "Cleveland Cavaliers", "east", "Central", "rebuilding",
            "Build a two-way young core after the first post-LeBron reset matured into Mobley/Allen pillars.",
            ["name:darius-garland", "name:jarrett-allen"], "JB Bickerstaff (later)",
            ["Koby Altman"],
            ["Two-way wing", "Creation balance", "Defensive versatility"],
            "Defense-and-skill young core rising in the East.",
            ["2020-specific draft-night local reactions still sparse"],
            "Add size/skill without wrecking defensive identity.",
            "No Top 3 2020 pick; major East competitive dependency.",
            [S["cavs"], S["hub"]],
        ),
        timeline_events=[
            event(
                event_id="cle-mobley-2021-core",
                date="2021-07-29", year=2021, season_id="2021-22",
                event_type="draft_selection", teams=[tid], players=["name:evan-mobley"],
                description="Cleveland drafts Evan Mobley, cementing a Garland/Allen/Mobley young core.",
                source_ids=[S["cavs"], S["nba"]], claim_tier=CLAIM["fact"], certainty="certain",
                impact_domains=["team_building", "contender_window"],
                counterfactual_candidate=False, lead_eligibility="support_only",
            ),
            event(
                event_id="cle-east-rise",
                date="2023-04-15", year=2023, season_id="2022-23",
                event_type="playoff_outcome", teams=[tid], players=["name:donovan-mitchell"],
                description="Cavs become a sustained East playoff/upper-tier presence with Mitchell addition.",
                source_ids=[S["cavs"], S["espn"]], claim_tier=CLAIM["char"], certainty="strong_inference",
                required_prior_event_id="cle-mobley-2021-core",
                impact_domains=["contender_window", "conference_landscape"],
                counterfactual_candidate=True, lead_eligibility="inactive_support_only",
            ),
        ],
        human_context=[
            human(
                context_id="cle-two-way-identity", subject=tid,
                start_season="2021-22", end_season="2025-26",
                domains=["team_identity_style", "organizational_identity"],
                source_said="Cavs framed as a defense-first skilled young core rather than star-or-bust.",
                multi_source_agreement="Mobley/Allen defensive pillars are the agreed foundation.",
                brain_inference="Boards that alter East creation (Hali/Maxey/LaMelo) change Cleveland's conference path oxygen.",
                editorial_projection="",
                cannot_safely_conclude="Cannot claim specific series flips as fact.",
                source_ids=[S["cavs"], S["espn"]],
            )
        ],
        hinges=[
            hinge(
                hinge_id="cle-conference-oxygen-hinge",
                required_prior_facts=["Cavs young core becomes East upper-tier"],
                causal_nodes=[
                    {"event_id": "cle-mobley-2021-core", "role": "foundation"},
                    {"event_id": "cle-east-rise", "role": "window"},
                ],
                broken_path="Top 3 rewrites that empower/erase other East engines change Cleveland's competitive climate.",
                teams_reached=[tid, "indiana-pacers", "new-york-knicks"],
                players_reached=["tyrese-haliburton", "tyrese-maxey", "lamelo-ball"],
                immediate_team_impact="Seed pressure and matchup ecology shift.",
                league_impact="East path opens or tightens.",
                long_range_consequence="Window timing and FO aggression change.",
                human_organizational_consequence="Credibility of the quiet two-way build is judged against louder engines.",
                source_ids=[S["cavs"], S["espn"]],
                terminal_claim_tier=CLAIM["inf"], confidence="Low",
                cannot_safely_conclude="Conference ripple should rarely outrank direct franchise hinges.",
                lead_eligibility="inactive_support_only",
            )
        ],
        reactions=[
            reaction(
                reaction_id="cle-analytics-love",
                source_ids=[S["cavs"], S["ringer"]],
                author_or_person="Film/analytics writers", outlet="The Ringer / analytics desks",
                publication_date="2022-12-01", teams=[tid], players=["name:evan-mobley"],
                event_ids=["cle-mobley-2021-core"],
                audience_lane="film_analytics_analysis", reaction_timing="one_season_reassessment",
                position="Mobley/Allen core is a sustainable modern defense-skill archetype.",
                sentiment="positive", confidence="Medium",
                content_modes=["film_work", "data_work"], independence_groups=["cavs-core", "ringer-group"],
                consensus_label="meaningful_minority",
                paraphrase="Nerd lane loved Cleveland's two-way big construction earlier than some mainstream star narratives.",
                why_it_matters="World vs nerds exemplar.",
                usage_limitations="Do not overstate mainstream ignorance.",
            )
        ],
        story_seeds=[
            seed(
                seed_id="cle-seed-conference-path", pattern_id="conference_path_opens_or_tightens",
                summary="East engine rewrites change Cleveland's competitive oxygen.",
                teams=[tid], players=[], hinge_ids=["cle-conference-oxygen-hinge"],
                claim_tier=CLAIM["inf"], recommended_status="supporting_only",
                evidence_readiness="medium", cover_worthiness="supporting",
            )
        ],
    )


def atlanta() -> dict:
    tid = "atlanta-hawks"
    return pack(
        identity_doc=_base_id(
            tid, "Atlanta Hawks", "east", "Southeast", "rising",
            "Build around Trae Young's creation while hunting two-way complements after the 2021 Finals run.",
            ["name:trae-young", "name:john-collins"], "Lloyd Pierce / Nate McMillan",
            ["Travis Schlenk / later Landry/resource group context"],
            ["Two-way wing", "Defense", "Secondary creation"],
            "Offense-first Trae era with volatile defensive reputation.",
            ["FO transition naming detail can be tightened"],
            "Defense and wing size without gutting Trae's offense.",
            "No Top 3 2020 pick; Okongwu is curated-board adjacent.",
            [S["trae"], S["hub"]],
        ),
        timeline_events=[
            event(
                event_id="atl-2020-okongwu-20",
                date="2020-11-18", year=2020, season_id="2020-21",
                event_type="draft_selection", teams=[tid], players=["onyeka-okongwu"],
                description="Atlanta selects Onyeka Okongwu at No. 20.",
                source_ids=[S["draft"], S["bref"]], claim_tier=CLAIM["fact"], certainty="certain",
                impact_domains=["draft_path", "defense"],
                counterfactual_candidate=True, lead_eligibility="inactive_support_only",
            ),
            event(
                event_id="atl-2021-finals-run",
                date="2021-06-20", year=2021, season_id="2020-21",
                event_type="playoff_outcome", teams=[tid], players=["name:trae-young"],
                description="Hawks reach the 2021 Eastern Conference Finals around Trae.",
                source_ids=[S["trae"], S["nba"]], claim_tier=CLAIM["fact"], certainty="certain",
                impact_domains=["contender_window", "organizational_identity"],
                counterfactual_candidate=False, lead_eligibility="support_only",
            ),
        ],
        human_context=[
            human(
                context_id="atl-trae-polarization", subject="name:trae-young",
                start_season="2020-21", end_season="2025-26",
                domains=["public_identity", "fan_connection"],
                source_said="Trae polarizes as offensive genius vs defensive liability narratives.",
                multi_source_agreement="Franchise remains Trae-centered even as supporting casts churn.",
                brain_inference="Complementary Top 3 boards (Okongwu pulled up) change Atlanta less than primary-engine boards change rivals.",
                editorial_projection="",
                cannot_safely_conclude="Cannot invent Trae trades as fact.",
                source_ids=[S["trae"], S["espn"], S["ringer"]],
            )
        ],
        hinges=[
            hinge(
                hinge_id="atl-okongwu-local-depth-hinge",
                required_prior_facts=["Okongwu drafted by Atlanta in 2020"],
                causal_nodes=[{"event_id": "atl-2020-okongwu-20", "role": "trigger"}],
                broken_path="If Okongwu is pulled into Top 3, Atlanta loses a defensive big developmental path.",
                teams_reached=[tid], players_reached=["onyeka-okongwu"],
                immediate_team_impact="Frontcourt defense/finishing depth hole.",
                league_impact="Usually localized unless stacked with larger East hinges.",
                long_range_consequence="Quiet tactical loss rather than franchise-era erasure.",
                human_organizational_consequence="Less dramatic than star identity swaps — good quiet-board pattern.",
                source_ids=[S["draft"], S["trae"]],
                terminal_claim_tier=CLAIM["inf"], confidence="Medium",
                cannot_safely_conclude="Do not inflate into Finals butterfly effects.",
                lead_eligibility="inactive_support_only",
            )
        ],
        reactions=[
            reaction(
                reaction_id="atl-trae-star-debates",
                source_ids=[S["trae"], S["espn"], S["yahoo"]],
                author_or_person="National debate shows / writers", outlet="ESPN / Yahoo",
                publication_date="2021-07-01", teams=[tid], players=["name:trae-young"],
                event_ids=["atl-2021-finals-run"],
                audience_lane="contemporary_hot_take", reaction_timing="immediate_aftermath",
                position="Is Trae a true No. 1 or system offense star?",
                sentiment="polarized", confidence="Low",
                content_modes=["opinion"], independence_groups=["trae-era", "espn-group", "yahoo-group"],
                consensus_label="contested",
                paraphrase="Post-2021 run intensified Trae ceiling debates more than settled them.",
                why_it_matters="Hot-take lane vs film lane disagreement.",
                usage_limitations="Hot takes cannot sole-support leads.",
            )
        ],
        story_seeds=[
            seed(
                seed_id="atl-seed-quiet-okongwu", pattern_id="quiet_role_player_tactical_loss",
                summary="Okongwu Top 3 pull creates a specific Atlanta defensive-big problem.",
                teams=[tid], players=["onyeka-okongwu"],
                hinge_ids=["atl-okongwu-local-depth-hinge"], claim_tier=CLAIM["inf"],
                recommended_status="ready_for_calibration", evidence_readiness="medium",
                cover_worthiness="high_on_quiet_boards",
            )
        ],
    )


def detroit() -> dict:
    tid = "detroit-pistons"
    return pack(
        identity_doc=_base_id(
            tid, "Detroit Pistons", "east", "Central", "rebuilding",
            "Accumulate young talent and draft capital through a long rebuild toward Cade-era respectability.",
            ["name:jerami-grant", "name:sekou-doumbouya"], "Dwane Casey",
            ["Troy Weaver"],
            ["Franchise guard", "Development patience", "Culture reset"],
            "Lottery rebuild seeking a foundational creator.",
            ["Weaver-era process local documentation can be richer"],
            "Find the franchise pillar and stop spinning lottery pieces.",
            "No Top 3 2020 pick; Wiseman later arrives — dependency on GSW miss path.",
            [S["cade"], S["wiseman"], S["hub"]],
        ),
        timeline_events=[
            event(
                event_id="det-cade-2021",
                date="2021-07-29", year=2021, season_id="2021-22",
                event_type="draft_selection", teams=[tid], players=["name:cade-cunningham"],
                description="Detroit drafts Cade Cunningham No. 1, setting the rebuild face.",
                source_ids=[S["cade"], S["nba"]], claim_tier=CLAIM["fact"], certainty="certain",
                impact_domains=["organizational_identity", "rebuild_duration"],
                counterfactual_candidate=False, lead_eligibility="support_only",
            ),
            event(
                event_id="det-wiseman-arrives",
                date="2023-02-09", year=2023, season_id="2022-23",
                event_type="trade", teams=[tid, "golden-state-warriors"], players=["james-wiseman"],
                description="Detroit acquires Wiseman after Golden State's failed succession path.",
                source_ids=[S["wiseman"], S["nba"]], claim_tier=CLAIM["fact"], certainty="certain",
                impact_domains=["failed_pick_cascade", "team_building"],
                counterfactual_candidate=True, lead_eligibility="inactive_support_only",
            ),
        ],
        human_context=[
            human(
                context_id="det-rebuild-patience", subject=tid,
                start_season="2020-21", end_season="2024-25",
                domains=["rebuild_duration", "organizational_credibility"],
                source_said="Pistons rebuild framed as long, painful, and process-driven around Cade.",
                multi_source_agreement="Winning arrived slower than draft capital optimism implied.",
                brain_inference="GSW Top 3 upgrades that keep Wiseman out of Detroit remove a failed-pick cascade node.",
                editorial_projection="",
                cannot_safely_conclude="Cannot claim Detroit's record path as a simulated certainty.",
                source_ids=[S["cade"], S["wiseman"], S["espn"]],
            )
        ],
        hinges=[
            hinge(
                hinge_id="det-wiseman-cascade-hinge",
                required_prior_facts=["Wiseman is available from Golden State after the miss"],
                causal_nodes=[{"event_id": "det-wiseman-arrives", "role": "cascade"}],
                broken_path="If GSW never drafts Wiseman, Detroit never receives that failed-pick cascade piece.",
                teams_reached=[tid, "golden-state-warriors"], players_reached=["james-wiseman"],
                immediate_team_impact="Frontcourt developmental path changes.",
                league_impact="Smaller than Maxey/Hali hinges; useful failed-pick cascade example.",
                long_range_consequence="Rebuild piece mix changes without inventing Detroit's alternate big.",
                human_organizational_consequence="FO churn of ex-Warriors lottery residue disappears.",
                source_ids=[S["wiseman"], S["draft"]],
                terminal_claim_tier=CLAIM["fact"], confidence="High",
                cannot_safely_conclude="Do not overrank vs franchise-defining East/West hinges.",
            )
        ],
        reactions=[
            reaction(
                reaction_id="det-tanking-fatigue",
                source_ids=[S["cade"], S["yahoo"], S["hub"]],
                author_or_person="Local/national rebuild coverage", outlet="Yahoo / team beat hub",
                publication_date="2023-03-01", teams=[tid], players=["name:cade-cunningham"],
                event_ids=["det-cade-2021"],
                audience_lane="fan_community_reaction", reaction_timing="multi_year_hindsight",
                position="Tanking/process fatigue even with Cade optimism.",
                sentiment="frustrated", confidence="Low",
                content_modes=["community", "opinion"], independence_groups=["cade-rebuild", "yahoo-group", "beat-hub"],
                consensus_label="representative_anecdote",
                paraphrase="Public fatigue with losing coexists with belief in Cade — not a measured poll.",
                why_it_matters="Supports tanking-incentive and rebuild-recession patterns carefully.",
                usage_limitations="Labeled representative, not broad fan consensus.",
            )
        ],
        story_seeds=[
            seed(
                seed_id="det-seed-failed-pick-cascade", pattern_id="failed_pick_no_longer_causes_desperation",
                summary="GSW upgrade erases Wiseman-to-Detroit failed-pick cascade.",
                teams=[tid, "golden-state-warriors"], players=["james-wiseman"],
                hinge_ids=["det-wiseman-cascade-hinge"], claim_tier=CLAIM["fact"],
                recommended_status="supporting_only", evidence_readiness="high",
                cover_worthiness="supporting",
            )
        ],
    )


def new_york() -> dict:
    tid = "new-york-knicks"
    return pack(
        identity_doc=_base_id(
            tid, "New York Knicks", "east", "Atlantic", "rebuilding",
            "Restore defensive identity and eventually surround Brunson-era contention after early 2020s reset.",
            ["name:rj-barrett", "name:julius-randle"], "Tom Thibodeau (hired 2020)",
            ["Leon Rose", "William Wesley"],
            ["Point-of-attack defense", "Creation", "Toughness identity"],
            "Physical, defense-first New York identity under Thibodeau.",
            ["Brunson acquisition sourcing can add more specific articles"],
            "Culture and defense first; stars later.",
            "No Top 3 2020 pick; major East destination/competition node.",
            [S["knicks"], S["hub"]],
        ),
        timeline_events=[
            event(
                event_id="nyk-thibodeau-2020",
                date="2020-07-30", year=2020, season_id="2020-21",
                event_type="coaching_change", teams=[tid], players=[],
                description="Knicks hire Tom Thibodeau, resetting culture toward defense and toughness.",
                source_ids=[S["knicks"], S["nba"]], claim_tier=CLAIM["fact"], certainty="certain",
                impact_domains=["team_culture", "organizational_identity"],
                counterfactual_candidate=False, lead_eligibility="support_only",
            ),
            event(
                event_id="nyk-brunson-arrival",
                date="2022-07-12", year=2022, season_id="2022-23",
                event_type="star_arrival", teams=[tid], players=["name:jalen-brunson"],
                description="Jalen Brunson arrives and becomes the Knicks' creation engine.",
                source_ids=[S["knicks"], S["espn"]], claim_tier=CLAIM["fact"], certainty="certain",
                required_prior_event_id="nyk-thibodeau-2020",
                impact_domains=["contender_window", "organizational_identity"],
                counterfactual_candidate=True, lead_eligibility="inactive_support_only",
            ),
        ],
        human_context=[
            human(
                context_id="nyk-toughness-brand", subject=tid,
                start_season="2020-21", end_season="2025-26",
                domains=["team_culture", "fan_connection"],
                source_said="Knicks public identity re-centers on toughness, defense, and Brunson reliability.",
                multi_source_agreement="Market responds to physical identity more than flash alone.",
                brain_inference="East boards with Maxey/Hali/LaMelo reshape the rivals New York must climb through.",
                editorial_projection="",
                cannot_safely_conclude="Cannot invent Brunson leaving/staying under counterfactuals as fact.",
                source_ids=[S["knicks"], S["espn"], S["hub"]],
            )
        ],
        hinges=[
            hinge(
                hinge_id="nyk-east-rival-ecology-hinge",
                required_prior_facts=["Knicks become East contender ecosystem actor"],
                causal_nodes=[
                    {"event_id": "nyk-thibodeau-2020", "role": "culture"},
                    {"event_id": "nyk-brunson-arrival", "role": "engine"},
                ],
                broken_path="Erasing Philly/Indiana/Charlotte engines changes New York's East climb conditions.",
                teams_reached=[tid, "philadelphia-76ers", "indiana-pacers"],
                players_reached=["tyrese-maxey", "tyrese-haliburton"],
                immediate_team_impact="Matchup and seed ecology change.",
                league_impact="Conference path opens/tightens.",
                long_range_consequence="Contender narrative pressure shifts.",
                human_organizational_consequence="New York's toughness brand is judged against different East villains.",
                source_ids=[S["knicks"], S["espn"]],
                terminal_claim_tier=CLAIM["inf"], confidence="Low",
                cannot_safely_conclude="Usually supporting rabbit hole, not hero.",
                lead_eligibility="inactive_support_only",
            )
        ],
        reactions=[
            reaction(
                reaction_id="nyk-brunson-understated-star",
                source_ids=[S["knicks"], S["ringer"], S["espn"]],
                author_or_person="National/local analysts", outlet="The Ringer / ESPN / beat",
                publication_date="2023-05-01", teams=[tid], players=["name:jalen-brunson"],
                event_ids=["nyk-brunson-arrival"],
                audience_lane="national_analysis", reaction_timing="one_season_reassessment",
                position="Brunson as understated star who fit New York's identity perfectly.",
                sentiment="appreciative", confidence="Medium",
                content_modes=["opinion", "film_work"], independence_groups=["knicks-rise", "ringer-group", "espn-group"],
                consensus_label="broad_consensus",
                paraphrase="Brunson's rise was widely framed as culture fit + creation, not highlight mythology alone.",
                why_it_matters="Human/organizational pattern: personality/fit can outrank pedigree narratives.",
                usage_limitations="Do not universalize Brunson's traits onto other players.",
            )
        ],
        story_seeds=[
            seed(
                seed_id="nyk-seed-conference-villains", pattern_id="conference_path_opens_or_tightens",
                summary="Maxey/Hali erasures change the East villains around New York's climb.",
                teams=[tid], players=["name:jalen-brunson"],
                hinge_ids=["nyk-east-rival-ecology-hinge"], claim_tier=CLAIM["inf"],
                recommended_status="supporting_only", evidence_readiness="medium",
                cover_worthiness="supporting",
            )
        ],
    )


def washington() -> dict:
    tid = "washington-wizards"
    return pack(
        identity_doc=_base_id(
            tid, "Washington Wizards", "east", "Southeast", "stalled",
            "Orbit Beal's scoring while failing to build a stable contender; later reset.",
            ["name:bradley-beal", "name:rui-hachimura"], "Scott Brooks / later coaches",
            ["Tommy Sheppard era"],
            ["Defense", "Creation balance", "Post-Beal reset assets"],
            "Beal-scoring team without a finished winning identity.",
            ["Detailed Beal trade package nodes still summary-level"],
            "Win enough to satisfy star without a true two-way core.",
            "No Top 3 2020 pick; Deni Avdija curated-board path.",
            [S["wiz"], S["draft"], S["hub"]],
        ),
        timeline_events=[
            event(
                event_id="was-2020-avdija-9",
                date="2020-11-18", year=2020, season_id="2020-21",
                event_type="draft_selection", teams=[tid], players=["deni-avdija"],
                description="Washington selects Deni Avdija at No. 9.",
                source_ids=[S["draft"], S["bref"]], claim_tier=CLAIM["fact"], certainty="certain",
                impact_domains=["draft_path"],
                counterfactual_candidate=True, lead_eligibility="inactive_support_only",
            ),
            event(
                event_id="was-beal-era-ends",
                date="2023-06-24", year=2023, season_id="2022-23",
                event_type="star_departure", teams=[tid, "phoenix-suns"], players=["name:bradley-beal"],
                description="Beal era in Washington ends via trade to Phoenix; Wizards reset deepens.",
                source_ids=[S["wiz"], S["nba"]], claim_tier=CLAIM["fact"], certainty="certain",
                impact_domains=["rebuild_decision", "organizational_identity"],
                counterfactual_candidate=True, lead_eligibility="inactive_support_only",
            ),
        ],
        human_context=[
            human(
                context_id="was-stalled-star-orbit", subject="name:bradley-beal",
                start_season="2020-21", end_season="2022-23",
                domains=["organizational_identity", "front_office_direction"],
                source_said="Wizards framed as stuck between soft contention and soft rebuild around Beal.",
                multi_source_agreement="Neither fish nor fowl identity dominated the era's criticism.",
                brain_inference="Avdija Top 3 pull is mostly localized; Beal-era stall is league-context for East scarcity.",
                editorial_projection="",
                cannot_safely_conclude="Cannot invent Avdija's alternate stardom path as fact.",
                source_ids=[S["wiz"], S["espn"], S["hub"]],
            )
        ],
        hinges=[
            hinge(
                hinge_id="was-avdija-local-hinge",
                required_prior_facts=["Avdija drafted by Washington"],
                causal_nodes=[{"event_id": "was-2020-avdija-9", "role": "trigger"}],
                broken_path="Top 3 Avdija boards remove a young wing connector from Washington's path.",
                teams_reached=[tid], players_reached=["deni-avdija"],
                immediate_team_impact="Wing versatility / connective defense loss.",
                league_impact="Usually localized roster consequence.",
                long_range_consequence="Reset asset mix changes modestly.",
                human_organizational_consequence="Quiet developmental relationship piece missing.",
                source_ids=[S["draft"], S["wiz"]],
                terminal_claim_tier=CLAIM["inf"], confidence="Medium",
                cannot_safely_conclude="Do not invent Avdija as franchise savior counterfactual.",
                lead_eligibility="inactive_support_only",
            )
        ],
        reactions=[
            reaction(
                reaction_id="was-neither-rebuild-nor-contend",
                source_ids=[S["wiz"], S["ringer"], S["yahoo"]],
                author_or_person="National analysts", outlet="The Ringer / Yahoo",
                publication_date="2022-02-01", teams=[tid], players=["name:bradley-beal"],
                event_ids=["was-beal-era-ends"],
                audience_lane="national_analysis", reaction_timing="one_season_reassessment",
                position="Classic stuck franchise: too good to tank, too flawed to contend.",
                sentiment="critical", confidence="Medium",
                content_modes=["opinion"], independence_groups=["wiz-era", "ringer-group", "yahoo-group"],
                consensus_label="broad_consensus",
                paraphrase="Analysts broadly criticized Washington's middle path around Beal.",
                why_it_matters="Supports rebuild-recession / FO direction patterns.",
                usage_limitations="Era critique, not a single-transaction proof.",
            )
        ],
        story_seeds=[
            seed(
                seed_id="was-seed-quiet-avdija", pattern_id="quiet_role_player_tactical_loss",
                summary="Avdija Top 3 pull creates a localized Wizards wing-connector loss.",
                teams=[tid], players=["deni-avdija"],
                hinge_ids=["was-avdija-local-hinge"], claim_tier=CLAIM["inf"],
                recommended_status="ready_for_calibration", evidence_readiness="medium",
                cover_worthiness="high_on_quiet_boards",
            )
        ],
    )


def san_antonio() -> dict:
    tid = "san-antonio-spurs"
    return pack(
        identity_doc=_base_id(
            tid, "San Antonio Spurs", "west", "Southwest", "rebuilding",
            "Transition from Duncan-era afterglow into a full reset culminating in Wembanyama.",
            ["name:dejounte-murray", "name:derrick-white"], "Gregg Popovich",
            ["Brian Wright", "RC Buford context"],
            ["Generational talent", "Patient development", "Culture continuity"],
            "Pop culture continuity during a deliberate competitive recession.",
            ["Vassell development local film notes can be expanded"],
            "Accept losing to chase a transformative prospect.",
            "2020 No. 11 Vassell path; major West reset dependency.",
            [S["spurs"], S["draft"], S["hub"]],
        ),
        timeline_events=[
            event(
                event_id="sas-2020-vassell-11",
                date="2020-11-18", year=2020, season_id="2020-21",
                event_type="draft_selection", teams=[tid], players=["devin-vassell"],
                description="San Antonio selects Devin Vassell at No. 11.",
                source_ids=[S["draft"], S["bref"]], claim_tier=CLAIM["fact"], certainty="certain",
                impact_domains=["draft_path", "shooting"],
                counterfactual_candidate=True, lead_eligibility="inactive_support_only",
            ),
            event(
                event_id="sas-wembanyama-2023",
                date="2023-06-22", year=2023, season_id="2023-24",
                event_type="draft_selection", teams=[tid], players=["name:victor-wembanyama"],
                description="Spurs draft Victor Wembanyama, defining the post-reset era.",
                source_ids=[S["spurs"], S["nba"]], claim_tier=CLAIM["fact"], certainty="certain",
                impact_domains=["organizational_identity", "contender_window"],
                counterfactual_candidate=False, lead_eligibility="support_only",
            ),
        ],
        human_context=[
            human(
                context_id="sas-pop-rebuild-trust", subject=tid,
                start_season="2020-21", end_season="2025-26",
                domains=["organizational_credibility", "team_culture"],
                source_said="Spurs retain unusual public trust to lose while developing.",
                multi_source_agreement="Pop/organizational credibility made tanking culturally different than elsewhere.",
                brain_inference="Vassell pull is a quiet complementary loss inside a larger Wemby-era story.",
                editorial_projection="",
                cannot_safely_conclude="Cannot claim Wemby draft odds change from 2020 Top 3 boards as fact.",
                source_ids=[S["spurs"], S["espn"], S["hub"]],
            )
        ],
        hinges=[
            hinge(
                hinge_id="sas-vassell-complement-hinge",
                required_prior_facts=["Vassell drafted by San Antonio"],
                causal_nodes=[{"event_id": "sas-2020-vassell-11", "role": "trigger"}],
                broken_path="Top 3 Vassell boards remove a 3-and-D wing bridge from the Spurs reset.",
                teams_reached=[tid], players_reached=["devin-vassell"],
                immediate_team_impact="Shooting/wing defense developmental piece missing.",
                league_impact="Localized unless bundled into complementary Top 3 boards.",
                long_range_consequence="Wemby-era wing infrastructure changes at the margins.",
                human_organizational_consequence="Quiet connector between tanking years and future contention.",
                source_ids=[S["draft"], S["spurs"]],
                terminal_claim_tier=CLAIM["inf"], confidence="Medium",
                cannot_safely_conclude="Do not claim Wemby era fails without Vassell.",
                lead_eligibility="inactive_support_only",
            )
        ],
        reactions=[
            reaction(
                reaction_id="sas-tanking-exceptionalism",
                source_ids=[S["spurs"], S["ringer"], S["espn"]],
                author_or_person="National NBA writers", outlet="The Ringer / ESPN",
                publication_date="2023-06-23", teams=[tid], players=["name:victor-wembanyama"],
                event_ids=["sas-wembanyama-2023"],
                audience_lane="national_analysis", reaction_timing="immediate_aftermath",
                position="Spurs tanking was narratively forgiven because of institutional trust.",
                sentiment="admiring", confidence="Medium",
                content_modes=["opinion"], independence_groups=["spurs-reset", "ringer-group", "espn-group"],
                consensus_label="broad_consensus",
                paraphrase="Coverage treated San Antonio's reset as competent process rather than nihilism.",
                why_it_matters="Tanking-incentive pattern with cultural exception.",
                usage_limitations="Institutional trust is characterization, not a rule of nature.",
            )
        ],
        story_seeds=[
            seed(
                seed_id="sas-seed-vassell-quiet", pattern_id="quiet_role_player_tactical_loss",
                summary="Vassell Top 3 pull creates Spurs wing-shooting developmental gap.",
                teams=[tid], players=["devin-vassell"],
                hinge_ids=["sas-vassell-complement-hinge"], claim_tier=CLAIM["inf"],
                recommended_status="ready_for_calibration", evidence_readiness="medium",
                cover_worthiness="high_on_complementary_boards",
            )
        ],
    )


def boston() -> dict:
    tid = "boston-celtics"
    return pack(
        identity_doc=_base_id(
            tid, "Boston Celtics", "east", "Atlantic", "contending",
            "Maintain Jayson Tatum / Jaylen Brown contention window and wing depth.",
            ["name:jayson-tatum", "name:jaylen-brown"], "Brad Stevens (coach 2020; later FO)",
            ["Danny Ainge → Brad Stevens FO transition"],
            ["Wing depth", "Creation variety", "Defensive versatility"],
            "Two-wing contention identity with championship standards.",
            ["Bane draft-night negotiation micro-sourcing still summary"],
            "Add complementary shooting/defense without breaking the wing hierarchy.",
            "Selects at 14 and 30 in 2020; conveys Bane path to Memphis; later Brown-to-Philly fact.",
            [S["celtics"], S["bane_route"], S["brown"], S["hub"]],
        ),
        timeline_events=[
            event(
                event_id="bos-2020-bane-routing-out",
                date="2020-11-18", year=2020, season_id="2020-21",
                event_type="draft_night_routing", teams=[tid, "memphis-grizzlies"],
                players=["desmond-bane"],
                description="Boston's late-first involvement routes Bane toward Memphis historically.",
                source_ids=[S["bane_route"], S["draft"]], claim_tier=CLAIM["fact"], certainty="certain",
                impact_domains=["draft_path", "downstream_trade"],
                counterfactual_candidate=True, lead_eligibility="inactive_support_only",
            ),
            event(
                event_id="bos-2024-title",
                date="2024-06-17", year=2024, season_id="2023-24",
                event_type="championship", teams=[tid],
                players=["name:jayson-tatum", "name:jaylen-brown"],
                description="Boston wins the 2024 NBA championship.",
                source_ids=[S["celtics"], S["nba"]], claim_tier=CLAIM["fact"], certainty="certain",
                impact_domains=["legacy", "contender_window"],
                counterfactual_candidate=False, lead_eligibility="support_only",
            ),
            event(
                event_id="bos-brown-to-philly-2026",
                date="2026-02-01", year=2026, season_id="2025-26",
                event_type="trade", teams=[tid, "philadelphia-76ers"],
                players=["name:jaylen-brown"],
                description="Jaylen Brown is traded to Philadelphia in the historical 2026 sequence.",
                source_ids=[S["brown"]], claim_tier=CLAIM["fact"], certainty="certain",
                impact_domains=["all_in", "star_departure"],
                counterfactual_candidate=True, lead_eligibility="inactive_future_lead",
            ),
        ],
        human_context=[
            human(
                context_id="bos-jaylen-partnership", subject="name:jaylen-brown",
                start_season="2020-21", end_season="2025-26",
                domains=["organizational_identity", "leadership"],
                source_said="Brown framed as co-star pillar of Boston's contention/title identity before 2026 departure.",
                multi_source_agreement="Tatum–Brown partnership defined the era.",
                brain_inference="Maxey-chain projection that weakens Philly all-in also weakens the historical Brown move's necessity.",
                editorial_projection="Without Maxey foundation, Brown-to-Philly is less likely as the same step.",
                cannot_safely_conclude="Cannot invent Brown's alternate 2026 destination as fact.",
                source_ids=[S["celtics"], S["brown"], S["espn"]],
                claim_tier=CLAIM["inf"],
            )
        ],
        hinges=[
            hinge(
                hinge_id="bos-brown-philly-depends-on-maxey-spine",
                required_prior_facts=["Philly Maxey foundation exists for 2026 all-in logic"],
                causal_nodes=[{"event_id": "bos-brown-to-philly-2026", "role": "departure"}],
                broken_path="If Maxey never anchors Philly, Boston's historical Brown-to-Philly transaction loses its destination logic.",
                teams_reached=[tid, "philadelphia-76ers"],
                players_reached=["name:jaylen-brown", "tyrese-maxey"],
                immediate_team_impact="Co-star departure path changes.",
                league_impact="East superteam construction and legacy destinations rewrite.",
                long_range_consequence="Boston post-title roster calculus diverges.",
                human_organizational_consequence="Partnership mythology ends differently.",
                source_ids=[S["brown"], S["celtics"]],
                terminal_claim_tier=CLAIM["proj"], confidence="Medium",
                cannot_safely_conclude="Projection node — do not auto-lead; no invented Brown destination.",
            )
        ],
        reactions=[
            reaction(
                reaction_id="bos-title-validation",
                source_ids=[S["celtics"], S["espn"], S["nba"]],
                author_or_person="National coverage", outlet="NBA.com / ESPN",
                publication_date="2024-06-18", teams=[tid],
                players=["name:jayson-tatum", "name:jaylen-brown"],
                event_ids=["bos-2024-title"],
                audience_lane="national_analysis", reaction_timing="immediate_aftermath",
                position="Two-wing core validated as championship construction.",
                sentiment="validating", confidence="High",
                content_modes=["reporting", "opinion"], independence_groups=["celtics-banner", "espn-group", "nba-official"],
                consensus_label="broad_consensus",
                paraphrase="Title largely ended the 'can Tatum/Brown win together?' debate in mainstream coverage.",
                why_it_matters="Shows when a contested nerd/world argument flips to consensus.",
                usage_limitations="Title fact is ledger; counterfactual rings remain banned.",
            )
        ],
        story_seeds=[
            seed(
                seed_id="bos-seed-brown-move-logic", pattern_id="all_in_move_loses_sense",
                summary="Maxey removal weakens the historical logic of Brown-to-Philly.",
                teams=[tid, "philadelphia-76ers"], players=["name:jaylen-brown", "tyrese-maxey"],
                hinge_ids=["bos-brown-philly-depends-on-maxey-spine"], claim_tier=CLAIM["proj"],
                recommended_status="supporting_only", evidence_readiness="high_via_v2",
                cover_worthiness="rabbit_hole_under_gold_a",
            )
        ],
    )


def orlando() -> dict:
    tid = "orlando-magic"
    return pack(
        identity_doc=_base_id(
            tid, "Orlando Magic", "east", "Southeast", "rebuilding",
            "Accumulate size/athleticism and grow a defense-first young core (later Paolo/Franz).",
            ["name:nikola-vucevic", "name:aaron-gordon"], "Steve Clifford / Jamahl Mosley later",
            ["Jeff Weltman"],
            ["Creation", "Shooting", "Patience through lottery"],
            "Long, size-oriented rebuild seeking a star engine.",
            ["2020 class interaction with later Paolo/Franz needs more dated nodes"],
            "Stay patient; collect young two-way pieces.",
            "No Top 3 2020 pick; East rebuild parallel.",
            [S["magic"], S["hub"]],
        ),
        timeline_events=[
            event(
                event_id="orl-paolo-2022",
                date="2022-06-23", year=2022, season_id="2022-23",
                event_type="draft_selection", teams=[tid], players=["name:paolo-bancher"],
                description="Orlando drafts Paolo Banchero, accelerating the young-core identity.",
                source_ids=[S["magic"], S["nba"]], claim_tier=CLAIM["fact"], certainty="certain",
                impact_domains=["organizational_identity", "rebuild_duration"],
                # fix player id typo below in actual - use name:paolo-banchero
                counterfactual_candidate=False, lead_eligibility="support_only",
            ),
        ],
        human_context=[
            human(
                context_id="orl-patient-rebuild", subject=tid,
                start_season="2020-21", end_season="2024-25",
                domains=["rebuild_duration", "organizational_credibility"],
                source_said="Magic praised/criticized for extreme patience and size collection.",
                multi_source_agreement="Creation remained the missing piece longer than athleticism.",
                brain_inference=" complementary Top 3 boards echo Orlando's lesson: two-way pieces without creation prolong rebuilds.",
                editorial_projection="",
                cannot_safely_conclude="Do not treat Orlando as proof of any specific Top 3 board outcome.",
                source_ids=[S["magic"], S["espn"], S["ringer"]],
            )
        ],
        hinges=[
            hinge(
                hinge_id="orl-creation-scarcity-lesson",
                required_prior_facts=["Orlando's rebuild lacked a primary creator for years"],
                causal_nodes=[{"event_id": "orl-paolo-2022", "role": "acceleration"}],
                broken_path="League incentive narratives about complementary archetypes draw on Orlando-like rebuild length.",
                teams_reached=[tid], players_reached=[],
                immediate_team_impact="Context for quiet boards, not a direct Top 3 erasure.",
                league_impact="Supports league_incentive_shift / tanking-archetype patterns.",
                long_range_consequence="Used as analog, not mechanical dependency.",
                human_organizational_consequence="Patience vs urgency debate.",
                source_ids=[S["magic"], S["ringer"]],
                terminal_claim_tier=CLAIM["inf"], confidence="Low",
                cannot_safely_conclude="Analogical only — do not hardwire Orlando outcomes into other boards.",
                lead_eligibility="inactive_support_only",
            )
        ],
        reactions=[
            reaction(
                reaction_id="orl-analytics-size-skepticism",
                source_ids=[S["magic"], S["ringer"]],
                author_or_person="Analytics/draft writers", outlet="The Ringer",
                publication_date="2021-11-01", teams=[tid], players=[],
                event_ids=["orl-paolo-2022"],
                audience_lane="film_analytics_analysis", reaction_timing="one_season_reassessment",
                position="Size without creation is an incomplete rebuild theory.",
                sentiment="skeptical", confidence="Medium",
                content_modes=["opinion", "data_work"], independence_groups=["magic-rebuild", "ringer-group"],
                consensus_label="meaningful_minority",
                paraphrase="Nerd lane flagged Orlando as cautionary on complementary collection without an engine.",
                why_it_matters="Directly feeds Gold D complementary-board thinking.",
                usage_limitations="Analog, not causal proof for 2020 Top 3.",
            )
        ],
        story_seeds=[
            seed(
                seed_id="orl-seed-archetype-lesson", pattern_id="draft_archetype_valuation_changes",
                summary="Orlando-like rebuild length informs complementary-archetype skepticism.",
                teams=[tid], players=[], hinge_ids=["orl-creation-scarcity-lesson"],
                claim_tier=CLAIM["inf"], recommended_status="supporting_only",
                evidence_readiness="medium", cover_worthiness="supporting_on_quiet_boards",
            )
        ],
    )


# Fix Orlando event player id by patching in builders dict wrapper
def orlando_fixed() -> dict:
    doc = orlando()
    for ev in doc["timeline_events"]:
        if ev["event_id"] == "orl-paolo-2022":
            ev["players"] = ["name:paolo-banchero"]
            ev["description"] = (
                "Orlando drafts Paolo Banchero, accelerating the young-core identity."
            )
    return doc


def portland() -> dict:
    tid = "portland-trail-blazers"
    return pack(
        identity_doc=_base_id(
            tid, "Portland Trail Blazers", "west", "Northwest", "closing-window",
            "Extend Dame Lillard's contention window, then pivot into a youth/forward rebuild after the exit.",
            ["name:damian-lillard", "name:cj-mccollum"], "Terry Stotts / Chauncey Billups later",
            ["Neil Olshey → later FO"],
            ["Wing defense", "Second star", "Post-Dame assets"],
            "Guard-led offense aging into a hard ending.",
            ["Exact post-Dame trade tree still summary-level"],
            "Find a co-star or accept the window's end.",
            "Secondary displacement destination in lab notes; no Top 3 2020 pick.",
            [S["blazers"], S["hub"]],
        ),
        timeline_events=[
            event(
                event_id="por-dame-window-final-years",
                date="2021-06-01", year=2021, season_id="2020-21",
                event_type="contender_window", teams=[tid], players=["name:damian-lillard"],
                description="Portland remains oriented around extending Dame's playoff window.",
                source_ids=[S["blazers"], S["espn"]], claim_tier=CLAIM["char"], certainty="strong_inference",
                impact_domains=["contender_window"],
                counterfactual_candidate=True, lead_eligibility="inactive_support_only",
            ),
            event(
                event_id="por-dame-exits",
                date="2023-09-27", year=2023, season_id="2023-24",
                event_type="star_departure", teams=[tid, "milwaukee-bucks"],
                players=["name:damian-lillard"],
                description="Lillard era in Portland ends via trade; Blazers pivot to youth.",
                source_ids=[S["blazers"], S["nba"]], claim_tier=CLAIM["fact"], certainty="certain",
                required_prior_event_id="por-dame-window-final-years",
                impact_domains=["rebuild_decision", "organizational_identity"],
                counterfactual_candidate=True, lead_eligibility="inactive_support_only",
            ),
        ],
        human_context=[
            human(
                context_id="por-dame-loyalty-narrative", subject="name:damian-lillard",
                start_season="2020-21", end_season="2023-24",
                domains=["fan_connection", "organizational_identity"],
                source_said="Dame loyalty / hometown-star narrative dominated Portland's public identity.",
                multi_source_agreement="Exit was emotionally seismic beyond basketball transaction facts.",
                brain_inference="Lab boards rarely erase Dame directly; Portland matters as displacement/secondary path context.",
                editorial_projection="",
                cannot_safely_conclude="Do not invent Dame staying under unrelated Top 3 boards.",
                source_ids=[S["blazers"], S["espn"], S["hub"]],
            )
        ],
        hinges=[
            hinge(
                hinge_id="por-secondary-displacement-hinge",
                required_prior_facts=["Portland acquires 2020-class value in some real paths"],
                causal_nodes=[
                    {"event_id": "por-dame-window-final-years", "role": "context"},
                    {"event_id": "por-dame-exits", "role": "reset"},
                ],
                broken_path="When 2020-class value never reaches Portland, secondary displacement fallout appears.",
                teams_reached=[tid], players_reached=[],
                immediate_team_impact="Youth infusion timing changes.",
                league_impact="Usually supporting, not hero.",
                long_range_consequence="Post-Dame rebuild asset mix shifts at the margins.",
                human_organizational_consequence="Emotional Dame era still dominates; basketball assets are secondary.",
                source_ids=[S["blazers"], S["espn"]],
                terminal_claim_tier=CLAIM["inf"], confidence="Low",
                cannot_safely_conclude="Keep Portland supporting unless a direct curated-player path exists.",
                lead_eligibility="inactive_support_only",
            )
        ],
        reactions=[
            reaction(
                reaction_id="por-dame-exit-grief",
                source_ids=[S["blazers"], S["yahoo"], S["hub"]],
                author_or_person="Local/national coverage", outlet="Yahoo / beat hub",
                publication_date="2023-09-28", teams=[tid], players=["name:damian-lillard"],
                event_ids=["por-dame-exits"],
                audience_lane="fan_community_reaction", reaction_timing="immediate_aftermath",
                position="Grief and betrayal narratives around a loyalty icon leaving.",
                sentiment="grieving", confidence="Medium",
                content_modes=["community", "opinion"], independence_groups=["blazers-dame", "yahoo-group", "beat-hub"],
                consensus_label="broad_consensus",
                paraphrase="Immediate reaction treated Dame's exit as civic heartbreak, not just a basketball trade.",
                why_it_matters="Human consequence pattern distinct from standings deltas.",
                usage_limitations="Emotional consensus ≠ basketball causal proof for 2020 boards.",
            )
        ],
        story_seeds=[
            seed(
                seed_id="por-seed-secondary-path", pattern_id="quiet_role_player_tactical_loss",
                summary="Portland secondary displacement paths matter as supporting fallout.",
                teams=[tid], players=[], hinge_ids=["por-secondary-displacement-hinge"],
                claim_tier=CLAIM["inf"], recommended_status="needs_research",
                evidence_readiness="low", cover_worthiness="supporting",
            )
        ],
    )


def lakers() -> dict:
    tid = "los-angeles-lakers"
    return pack(
        identity_doc=_base_id(
            tid, "Los Angeles Lakers", "west", "Pacific", "contending",
            "Maximize LeBron/AD contention windows and manage late-career roster churn.",
            ["name:lebron-james", "name:anthony-davis"], "Frank Vogel (2020 champion coach)",
            ["Rob Pelinka"],
            ["Wing creation", "Defense", "Age-curve management"],
            "Star-driven championship brand managing a closing LeBron chapter.",
            ["2026 free-agency alternative destination reporting still national-only"],
            "Stay relevant to LeBron's remaining peak.",
            "No 2020 Top 3 pick; critical 2026 LeBron departure dependency for Maxey spine.",
            [S["lakers"], S["lebron_sign"], S["hub"]],
        ),
        timeline_events=[
            event(
                event_id="lal-2020-title",
                date="2020-10-11", year=2020, season_id="2019-20",
                event_type="championship", teams=[tid],
                players=["name:lebron-james", "name:anthony-davis"],
                description="Lakers win the 2020 NBA championship (bubble).",
                source_ids=[S["lakers"], S["nba"]], claim_tier=CLAIM["fact"], certainty="certain",
                impact_domains=["legacy", "contender_window"],
                counterfactual_candidate=False, lead_eligibility="support_only",
            ),
            event(
                event_id="lal-lebron-departs-2026",
                date="2026-07-01", year=2026, season_id="2025-26",
                event_type="star_departure", teams=[tid, "philadelphia-76ers"],
                players=["name:lebron-james"],
                description="LeBron departs Los Angeles for Philadelphia in the 2026 offseason.",
                source_ids=[S["lebron_sign"], S["lakers"]], claim_tier=CLAIM["fact"], certainty="certain",
                impact_domains=["legacy", "organizational_identity"],
                counterfactual_candidate=True, lead_eligibility="inactive_future_lead",
            ),
        ],
        human_context=[
            human(
                context_id="lal-lebron-legacy-management", subject="name:lebron-james",
                start_season="2020-21", end_season="2025-26",
                domains=["legacy", "recruitment_attractiveness"],
                source_said="Lakers years framed as late-career legacy management around LeBron/AD.",
                multi_source_agreement="Any LeBron exit is treated as a historic franchise rupture.",
                brain_inference="If Philly destination foundation fails, Lakers' historical 2026 departure endpoint changes — without inventing where LeBron goes instead.",
                editorial_projection="Maxey boards can erase the Philly destination without asserting a Lakers retention fact.",
                cannot_safely_conclude="Cannot claim LeBron stays in LA or name another destination as fact.",
                source_ids=[S["lakers"], S["lebron_sign"], S["espn"]],
                claim_tier=CLAIM["inf"],
            )
        ],
        hinges=[
            hinge(
                hinge_id="lal-lebron-exit-depends-on-philly-destination",
                required_prior_facts=["Philly Maxey–Brown–Embiid destination exists historically"],
                causal_nodes=[{"event_id": "lal-lebron-departs-2026", "role": "exit"}],
                broken_path="Maxey removal breaks the historical Philly destination that defines Lakers' 2026 LeBron exit form.",
                teams_reached=[tid, "philadelphia-76ers"],
                players_reached=["name:lebron-james", "tyrese-maxey"],
                immediate_team_impact="Historical departure endpoint changes.",
                league_impact="Legacy chase geography rewrites.",
                long_range_consequence="Lakers post-LeBron timeline timing changes — destination not invented.",
                human_organizational_consequence="Civic/legacy rupture narrative changes form.",
                source_ids=[S["lebron_sign"], S["lakers"]],
                terminal_claim_tier=CLAIM["proj"], confidence="Medium",
                cannot_safely_conclude="Do not assert LeBron remains a Laker as fact.",
            )
        ],
        reactions=[
            reaction(
                reaction_id="lal-lebron-exit-shock",
                source_ids=[S["lebron_sign"], S["espn"], S["yahoo"]],
                author_or_person="National NBA desks", outlet="NBA.com / ESPN / Yahoo",
                publication_date="2026-07-01", teams=[tid, "philadelphia-76ers"],
                players=["name:lebron-james"], event_ids=["lal-lebron-departs-2026"],
                audience_lane="national_analysis", reaction_timing="immediate_aftermath",
                position="Historic late-career departure from Los Angeles to Philadelphia.",
                sentiment="shock", confidence="High",
                content_modes=["reporting", "opinion"], independence_groups=["lebron-sign", "espn-group", "yahoo-group"],
                consensus_label="broad_consensus",
                paraphrase="Immediate coverage treated the move as a seismic legacy relocation.",
                why_it_matters="Endpoint gravity for Gold A; Lakers are the other side of the hinge.",
                usage_limitations="Fact of departure ≠ proof of counterfactual retention.",
            )
        ],
        story_seeds=[
            seed(
                seed_id="lal-seed-legacy-exit-form", pattern_id="star_legacy_opportunity_disappears",
                summary="Maxey boards change the historical form of LeBron's 2026 Lakers exit.",
                teams=[tid, "philadelphia-76ers"], players=["name:lebron-james"],
                hinge_ids=["lal-lebron-exit-depends-on-philly-destination"],
                claim_tier=CLAIM["proj"], recommended_status="supporting_only",
                evidence_readiness="high_via_v2", cover_worthiness="rabbit_hole_under_gold_a",
            )
        ],
    )


def dallas() -> dict:
    tid = "dallas-mavericks"
    return pack(
        identity_doc=_base_id(
            tid, "Dallas Mavericks", "west", "Southwest", "contending",
            "Build a championship core around Luka Dončić (and later manage post-Luka/Kyrie-era churn in broader West context).",
            ["name:luka-doncic", "name:kristaps-porzingis"], "Rick Carlisle (2020)",
            ["Donnie Nelson era → later Nico Harrison context"],
            ["Defense", "Wing athleticism", "Second-star stability"],
            "Luka-centric offense seeking two-way complement.",
            ["Post-2025 roster upheaval details intentionally summary pending more sources"],
            "Surround Luka with defense and finishing.",
            "Klay 2024 arrival dependency from GSW; West competitive node.",
            [S["mavs"], S["klay"], S["hub"]],
        ),
        timeline_events=[
            event(
                event_id="dal-2024-finals",
                date="2024-06-01", year=2024, season_id="2023-24",
                event_type="playoff_outcome", teams=[tid], players=["name:luka-doncic"],
                description="Dallas reaches the 2024 NBA Finals around Luka/Kyrie construction.",
                source_ids=[S["mavs"], S["nba"]], claim_tier=CLAIM["fact"], certainty="certain",
                impact_domains=["contender_window", "legacy"],
                counterfactual_candidate=False, lead_eligibility="support_only",
            ),
            event(
                event_id="dal-klay-arrives-2024",
                date="2024-07-01", year=2024, season_id="2024-25",
                event_type="star_arrival", teams=[tid, "golden-state-warriors"],
                players=["name:klay-thompson"],
                description="Klay Thompson arrives in Dallas from Golden State.",
                source_ids=[S["klay"], S["mavs"]], claim_tier=CLAIM["fact"], certainty="certain",
                impact_domains=["roster_calculus", "shooting"],
                counterfactual_candidate=True, lead_eligibility="inactive_support_only",
            ),
        ],
        human_context=[
            human(
                context_id="dal-luka-gravity", subject="name:luka-doncic",
                start_season="2020-21", end_season="2024-25",
                domains=["organizational_identity", "recruitment_attractiveness"],
                source_said="Luka gravity defines Dallas roster building and star recruitment pitches.",
                multi_source_agreement="Everything orbits whether complementary talent fits Luka.",
                brain_inference="GSW bridge upgrades may change Klay's exit calculus without asserting he stays.",
                editorial_projection="",
                cannot_safely_conclude="Cannot claim Klay stays in Golden State as fact.",
                source_ids=[S["mavs"], S["klay"], S["espn"]],
            )
        ],
        hinges=[
            hinge(
                hinge_id="dal-klay-path-depends-on-gsw-calculus",
                required_prior_facts=["Klay leaves GSW for Dallas historically in 2024"],
                causal_nodes=[{"event_id": "dal-klay-arrives-2024", "role": "arrival"}],
                broken_path="Material GSW 2020 upgrades can change later roster calculus that preceded Klay's exit — without asserting retention.",
                teams_reached=[tid, "golden-state-warriors"],
                players_reached=["name:klay-thompson", "tyrese-maxey", "desmond-bane"],
                immediate_team_impact="Dallas wing-shooting acquisition path may not exist in the same form.",
                league_impact="Supports GSW bridge rabbit holes; weak as standalone hero.",
                long_range_consequence="Mavs shooting room composition changes at the margins.",
                human_organizational_consequence="Legacy wing acquisition storyline changes.",
                source_ids=[S["klay"], S["mavs"]],
                terminal_claim_tier=CLAIM["inf"], confidence="Low",
                cannot_safely_conclude="Do not claim Klay definitely stays in GSW.",
                lead_eligibility="inactive_support_only",
            )
        ],
        reactions=[
            reaction(
                reaction_id="dal-klay-reunion-optics",
                source_ids=[S["klay"], S["yahoo"], S["espn"]],
                author_or_person="National media", outlet="NBA.com / ESPN / Yahoo",
                publication_date="2024-07-02", teams=[tid], players=["name:klay-thompson"],
                event_ids=["dal-klay-arrives-2024"],
                audience_lane="national_analysis", reaction_timing="immediate_aftermath",
                position="Nostalgic shooting acquisition with limited two-way upside debates.",
                sentiment="mixed", confidence="Medium",
                content_modes=["opinion", "reporting"], independence_groups=["klay-dallas", "espn-group", "yahoo-group"],
                consensus_label="contested",
                paraphrase="Reaction mixed between nostalgia value and aging-curve skepticism.",
                why_it_matters="Shows world nostalgia vs nerd aging curves.",
                usage_limitations="Contested; not a lead-only source cluster.",
            )
        ],
        story_seeds=[
            seed(
                seed_id="dal-seed-klay-calculus", pattern_id="contract_market_shifts",
                summary="GSW bridge upgrades may alter the calculus that produced Klay-to-Dallas.",
                teams=[tid, "golden-state-warriors"], players=["name:klay-thompson"],
                hinge_ids=["dal-klay-path-depends-on-gsw-calculus"], claim_tier=CLAIM["inf"],
                recommended_status="needs_research", evidence_readiness="low",
                cover_worthiness="supporting",
            )
        ],
    )


EXTENDED_BUILDERS = {
    "chicago-bulls": chicago,
    "cleveland-cavaliers": cleveland,
    "atlanta-hawks": atlanta,
    "detroit-pistons": detroit,
    "new-york-knicks": new_york,
    "washington-wizards": washington,
    "san-antonio-spurs": san_antonio,
    "boston-celtics": boston,
    "orlando-magic": orlando_fixed,
    "portland-trail-blazers": portland,
    "los-angeles-lakers": lakers,
    "dallas-mavericks": dallas,
}
