"""Team Intelligence Pack v1.1.1 — sources, WVN integrity, calibration, audits."""

from __future__ import annotations

import json
import sys
import tempfile
import unittest
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[2]
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

from logic.redraft2020.data_pack import load_data_pack
from logic.redraft2020.team_intelligence import (
    ROUND1_TEAM_IDS,
    analysis_independence_groups,
    assert_no_network_dependency,
    build_coverage_audit,
    build_source_audit,
    default_calibration_packet_path,
    false_loss_claims_for_board,
    load_normalized_calibration,
    load_pack,
    parse_calibration_board_tables,
    source_has_nerd_evidence_lane,
    url_specificity,
    validate_board_semantics,
    validate_calibration_packet,
    validate_intelligence_sources,
    validate_normalized_calibration,
    validate_pack,
    validate_source_audit,
)


class TeamIntelligencePackTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.data_pack = load_data_pack()
        cls.pack = load_pack(cls.data_pack.root)
        cls.registry = {
            **{
                str(r["id"]): r
                for r in (cls.data_pack.source_status.get("factual_sources") or [])
                if r.get("id")
            },
            **{
                str(r["id"]): r
                for r in (cls.data_pack.source_status.get("intelligence_sources") or [])
                if r.get("id")
            },
        }

    def test_pack_validates_clean(self) -> None:
        errors = validate_pack(
            self.pack,
            franchise_ids=list(self.data_pack.franchise_by_id),
            source_status=self.data_pack.source_status,
            known_player_ids=list(self.data_pack.curated_players),
        )
        self.assertEqual(errors, [])

    def test_no_network_dependency(self) -> None:
        self.assertEqual(assert_no_network_dependency(self.pack), [])

    def test_depth_split_preserved(self) -> None:
        depths = {
            tid: (doc.get("identity") or {}).get("research_depth")
            for tid, doc in self.pack["teams"].items()
        }
        self.assertEqual(sum(1 for d in depths.values() if d == "deep"), 7)
        self.assertEqual(sum(1 for d in depths.values() if d == "scaffold"), 12)
        self.assertEqual(sum(1 for d in depths.values() if d == "skeleton"), 11)
        self.assertEqual(sum(1 for d in depths.values() if d == "researched"), 0)
        for tid in ROUND1_TEAM_IDS:
            self.assertEqual(depths[tid], "deep", tid)

    def test_intelligence_sources_have_verification_fields(self) -> None:
        errors = validate_intelligence_sources(self.data_pack.source_status)
        self.assertEqual(errors, [])
        intel = self.data_pack.source_status.get("intelligence_sources") or []
        self.assertGreaterEqual(len(intel), 30)
        broken_lead = [
            r["id"]
            for r in intel
            if r.get("url_verification_status") == "broken" and r.get("may_support_lead")
        ]
        self.assertEqual(broken_lead, [])

    def test_source_audit_offline_fresh(self) -> None:
        audit = build_source_audit(self.data_pack.source_status)
        self.assertEqual(audit["model_version"], "team_intelligence_source_audit_v1_1_1")
        self.assertEqual(audit["totals"]["broken"], 0)
        self.assertEqual(audit["totals"]["unverified"], 0)
        source_dates = {
            str(row.get("url_verified_date") or "")
            for row in audit["sources"]
            if row.get("url_verified_date")
        }
        self.assertTrue(source_dates)
        self.assertEqual(audit["verified_date"], max(source_dates))
        self.assertEqual(audit["exact_verified_source_count"], 35)
        errors = validate_source_audit(
            audit,
            self.data_pack.source_status,
            today=str(audit["verified_date"]),
        )
        self.assertEqual(errors, [])

    def test_source_audit_freshness_rules(self) -> None:
        from datetime import date, timedelta

        audit = build_source_audit(self.data_pack.source_status)
        verified = date.fromisoformat(str(audit["verified_date"]))

        # Current audit passes with an injected "today" matching verification.
        self.assertEqual(
            validate_source_audit(
                audit, self.data_pack.source_status, today=verified.isoformat()
            ),
            [],
        )

        # Older than 45 days fails.
        stale_today = (verified + timedelta(days=46)).isoformat()
        stale_errors = validate_source_audit(
            audit, self.data_pack.source_status, today=stale_today
        )
        self.assertTrue(any("stale" in e for e in stale_errors), stale_errors)

        # Future-dated audit fails (negative age).
        future_errors = validate_source_audit(
            audit, self.data_pack.source_status, today=(verified - timedelta(days=1)).isoformat()
        )
        self.assertTrue(any("future" in e for e in future_errors), future_errors)

        # Injected dates keep the checks deterministic even if wall-clock today differs.
        self.assertNotEqual(stale_today, verified.isoformat())
        self.assertEqual(
            validate_source_audit(
                audit, self.data_pack.source_status, today=verified.isoformat()
            ),
            [],
        )

    def test_no_broad_consensus_without_three_derived(self) -> None:
        for team_id, doc in self.pack["teams"].items():
            for reaction in doc.get("reactions") or []:
                if reaction.get("consensus_label") != "broad_consensus":
                    continue
                derived = analysis_independence_groups(
                    reaction.get("source_ids") or [], self.registry
                )
                self.assertGreaterEqual(len(derived), 3, f"{team_id}/{reaction.get('reaction_id')}")

    def test_world_versus_nerds_findings_integrity(self) -> None:
        wvn = (self.pack.get("meta") or {}).get("world_versus_nerds") or {}
        findings = [r for r in (wvn.get("rows") or []) if r.get("status") == "finding"]
        self.assertGreaterEqual(len(findings), 4)
        for row in findings:
            mainstream = set(row.get("mainstream_source_ids") or [])
            nerd = set(row.get("film_analytics_or_scouting_source_ids") or [])
            self.assertTrue(mainstream)
            self.assertTrue(nerd)
            self.assertFalse(mainstream & nerd, row.get("contrast_id"))
            self.assertTrue(
                any(source_has_nerd_evidence_lane(self.registry.get(sid) or {}) for sid in nerd),
                row.get("contrast_id"),
            )
            self.assertTrue(row.get("contrast_kind"), row.get("contrast_id"))
        maxey = next(
            r
            for r in (wvn.get("rows") or [])
            if r.get("contrast_id") == "wvn-maxey-scorer-steal-vs-organizational-foundation"
        )
        self.assertEqual(maxey.get("status"), "research_hypothesis")
        edwards = next(
            r
            for r in (wvn.get("rows") or [])
            if r.get("contrast_id") == "wvn-edwards-athlete-vs-creation-identity"
        )
        self.assertEqual(edwards.get("contrast_kind"), "time_shift")

    def test_story_seeds_inactive(self) -> None:
        for team_id, doc in self.pack["teams"].items():
            for seed in doc.get("story_seeds") or []:
                self.assertEqual(seed.get("status"), "inactive", team_id)
                self.assertIs(seed.get("may_lead"), False, team_id)

    def test_calibration_packet_v111(self) -> None:
        path = default_calibration_packet_path(REPO_ROOT)
        errors = validate_calibration_packet(path)
        self.assertEqual(errors, [])
        text = path.read_text(encoding="utf-8")
        self.assertIn("2026 LeBron", text)
        self.assertNotIn("Haliburton / Maxey / Bane", text)
        self.assertNotIn("Haliburton / Bane / Maxey", text)
        self.assertNotIn("**Board:**", text)
        scenarios = parse_calibration_board_tables(text)
        self.assertEqual(len(scenarios), 8)
        self.assertEqual(validate_board_semantics(scenarios), [])

    def test_normalized_calibration_and_invalid_scenarios(self) -> None:
        doc = load_normalized_calibration(REPO_ROOT)
        self.assertEqual(validate_normalized_calibration(doc), [])
        by_id = {r["scenario_id"]: r for r in doc["scenarios"]}
        self.assertEqual(by_id["ti-calib-v111-s2"]["status"], "invalid_prompt_qualitative_only")
        self.assertEqual(by_id["ti-calib-v111-s8"]["status"], "invalid_prompt_qualitative_only")
        self.assertIsNone(by_id["ti-calib-v111-s2"]["ranking"])
        self.assertIsNone(by_id["ti-calib-v111-s8"]["ranking"])
        self.assertFalse(by_id["ti-calib-v111-s2"]["fixture_eligible"])
        self.assertFalse(by_id["ti-calib-v111-s8"]["fixture_eligible"])
        # Scenario 7: hero only, no fabricated full ranking.
        self.assertEqual(by_id["ti-calib-v111-s7"]["hero_option"], "D")
        self.assertIsNone(by_id["ti-calib-v111-s7"]["ranking"])

    def test_invalid_scenario_2_false_loss_semantics(self) -> None:
        # Edwards unchanged at Minnesota #1 — cannot claim Minnesota loses Edwards.
        picks = [
            {
                "pick_number": 1,
                "drafting_team": "Minnesota",
                "alternate_token": "edwards",
                "alternate_player_id": "anthony-edwards",
                "historical_player_id": "anthony-edwards",
                "changed": False,
            },
            {
                "pick_number": 2,
                "drafting_team": "Golden State",
                "alternate_token": "okongwu",
                "alternate_player_id": "onyeka-okongwu",
                "historical_player_id": "james-wiseman",
                "changed": True,
            },
            {
                "pick_number": 3,
                "drafting_team": "Charlotte",
                "alternate_token": "vassell",
                "alternate_player_id": "devin-vassell",
                "historical_player_id": "lamelo-ball",
                "changed": True,
            },
        ]
        claims = false_loss_claims_for_board(
            picks,
            [
                "Minnesota never begins the Edwards-era homegrown franchise-face identity.",
                "Atlanta loses Okongwu developmental path.",
            ],
        )
        self.assertTrue(any("edwards" in c.lower() for c in claims), claims)
        self.assertTrue(any("Minnesota" in c for c in claims), claims)

    def test_invalid_scenario_8_false_loss_semantics(self) -> None:
        # Wiseman/Ball unchanged — cannot claim GSW/CHA lose those paths as alternates.
        picks = [
            {
                "pick_number": 1,
                "drafting_team": "Minnesota",
                "alternate_token": "maxey",
                "alternate_player_id": "tyrese-maxey",
                "historical_player_id": "anthony-edwards",
                "changed": True,
            },
            {
                "pick_number": 2,
                "drafting_team": "Golden State",
                "alternate_token": "wiseman",
                "alternate_player_id": "james-wiseman",
                "historical_player_id": "james-wiseman",
                "changed": False,
            },
            {
                "pick_number": 3,
                "drafting_team": "Charlotte",
                "alternate_token": "ball",
                "alternate_player_id": "lamelo-ball",
                "historical_player_id": "lamelo-ball",
                "changed": False,
            },
        ]
        claims = false_loss_claims_for_board(
            picks,
            [
                "Golden State loses Wiseman bridge failure as an alternate-timeline cover.",
                "Charlotte loses Ball identity path as competing public-face story.",
            ],
        )
        self.assertGreaterEqual(len(claims), 1, claims)

    def test_calibration_fixtures_expected_leads(self) -> None:
        from logic.redraft2020.displacement import build_displacement_section
        from logic.redraft2020.lead_story import build_lead_story
        from logic.redraft2020.pipeline import build_draft_diff_from_scenario
        from logic.redraft2020.win_delta import build_standings_delta_section

        fixtures_path = (
            REPO_ROOT
            / "data"
            / "teams"
            / "intelligence"
            / "calibration"
            / "fixtures-v1.1.1.json"
        )
        fixtures = json.loads(fixtures_path.read_text(encoding="utf-8"))
        pack = self.data_pack

        def lead_for(selections):
            sc = {
                "scenario_id": "fixture",
                "selections": selections,
            }
            diff = build_draft_diff_from_scenario(sc)
            story = build_lead_story(
                diff,
                pack,
                build_standings_delta_section(diff, pack),
                build_displacement_section(diff, pack),
            )
            return (story.get("lead") or {}).get("candidate_id") or ""

        gold = fixtures["gold_a_locked"]
        self.assertIn(gold["expected_lead_contains"], lead_for(gold["selections"]))

        for row in fixtures["fixtures"]:
            expected = row.get("expected_lead_contains")
            if expected is None:
                # Research-gated: no hard lead assertion beyond not inventing Avdija lead.
                cid = lead_for(row["selections"])
                self.assertNotIn("avdija-washington-portland-afterlife", cid)
                continue
            cid = lead_for(row["selections"])
            self.assertIn(expected, cid, row["scenario_id"])

    def test_coverage_audit_shape(self) -> None:
        audit = build_coverage_audit(self.pack)
        self.assertEqual(audit["team_count"], 30)
        self.assertEqual(audit.get("priority_a_round1_deep_count"), 7)
        self.assertIn("coverage_dimensions", audit["teams"][0])

    def test_url_specificity_helper(self) -> None:
        self.assertEqual(
            url_specificity("https://www.nba.com/news/warriors-trade-james-wiseman-pistons"),
            "specific_article",
        )

    def test_temp_dir_validation_does_not_mutate_repo(self) -> None:
        audit = build_coverage_audit(self.pack)
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "audit.json"
            path.write_text(json.dumps(audit), encoding="utf-8")
            self.assertTrue(path.exists())
        again = load_pack(self.data_pack.root)
        self.assertEqual(len(again["teams"]), 30)


if __name__ == "__main__":
    unittest.main()
