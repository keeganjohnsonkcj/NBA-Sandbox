"""Private-pack integration checks. These need the uncommitted research files."""

import io
import json
import sqlite3
import unittest
from contextlib import closing, redirect_stdout
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch

from nba_library import queries
from nba_library.__main__ import main
from nba_library.build import DATABASE, ROOT, build, open_library
from nba_library.investigations import BANE, HALI, MITCHELL, SUBJECTS
from nba_library.judgment import RAW, TASTE
from nba_library.optional import private_pack
from nba_library.store import file_hash

PRIVATE = private_pack(ROOT)


@unittest.skipUnless(PRIVATE, "Private research pack is not in this checkout")
class LibraryTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tmp = TemporaryDirectory()
        cls.addClassCleanup(cls.tmp.cleanup)
        cls.home = Path(cls.tmp.name)
        cls.file = cls.home / DATABASE
        cls.before = cls.protected()
        cls.initial = build(cls.home)
        cls.db = open_library(cls.file)
        cls.addClassCleanup(cls.db.close)

    @staticmethod
    def protected():
        paths = [ROOT / "dist/index.html", ROOT / "app/export/redraft-lab-2020-demo.html",
                 ROOT / "what_if_app/cases.json", ROOT / "data/generated/redraft2020/top3-scenario-cache.json",
                 ROOT / RAW, ROOT / TASTE, *ROOT.glob("scenarios/*/*.md"), *ROOT.glob("knowledge/**/*.*")]
        return {p: file_hash(p) for p in paths if p.is_file()}

    def record(self, key):
        return queries.show(self.db, key)

    def test_repeat_import_is_a_physical_no_op_and_cold_build_is_equivalent(self):
        before = file_hash(self.file)
        self.assertEqual("built", self.initial["status"])
        result = build(self.home)
        self.assertEqual("unchanged", result["status"])
        self.assertEqual(self.initial["records"], result["records"])
        self.assertEqual(self.initial["fingerprint"], result["fingerprint"])
        self.assertEqual(before, file_hash(self.file))
        with TemporaryDirectory() as clean:
            fresh = build(clean)
            self.assertEqual(self.initial["fingerprint"], fresh["fingerprint"])
        self.assertEqual(self.before, self.protected())
        with self.assertRaises(sqlite3.OperationalError):
            self.db.execute("UPDATE records SET title='oops'")

    def test_complete_2020_draft_not_71_picks(self):
        self.assertEqual(60, queries.search(self.db, kind="pick")["total"])
        row = self.record("pick:NBA:2020:12")
        self.assertEqual(3, len(row["origins"]))
        self.assertEqual(1, len(row["payload"]["selections"]))
        self.assertEqual("player:tyrese-haliburton", row["payload"]["selections"][0]["player"])
        self.assertEqual({"2026-07-30", "2026-09-13"}, {c["retrieved"] for c in row["citations"]})
        self.assertEqual("franchise:boston-celtics", self.record("pick:NBA:2020:30")["payload"]["selections"][0]["team"])
        self.assertIn("memphis", self.record("destination:desmond-bane")["payload"]["eventual_team_id"])

    def test_an_identity_spans_finance_model_and_research_not_just_name_matches(self):
        for value in ("Hali", "Tyrese Haliburton", "tyrese-haliburton"):
            found = queries.search(self.db, entity=value)
            self.assertEqual("player:tyrese-haliburton", found["identity"]["id"])
            self.assertTrue({"archetype", "board", "contract", "trade_hit", "transaction", "case",
                             "review_call", "ledger", "impact", "response", "pick"} <= found["by_kind"].keys())
        for name in ("Anthony Edwards", "Tyrese Maxey", "Desmond Bane", "James Wiseman"):
            self.assertEqual(1, queries.search(self.db, entity=name, kind="board")["total"])
        self.assertEqual(queries.resolve(self.db, "Goran Dragić"), queries.resolve(self.db, "Goran Dragic"))
        self.assertEqual(queries.resolve(self.db, "De'Aaron Fox"), queries.resolve(self.db, "De’Aaron Fox"))
        self.assertEqual(queries.resolve(self.db, "Golden State"), queries.resolve(self.db, "GSW"))
        with self.assertRaisesRegex(ValueError, "Ambiguous"):
            queries.resolve(self.db, "Los Angeles")
        self.assertTrue(queries.gaps(self.db, "identity"))

    def test_seasons_and_research_depth_are_not_assumed_coverage(self):
        cov = queries.coverage(self.db)
        self.assertEqual(30, len(cov["franchises"]))
        self.assertEqual(7, sum(t["research_depth"] == "deep" for t in cov["franchises"]))
        self.assertEqual(6, sum(t["payroll_seasons"] > 0 for t in cov["franchises"]))
        self.assertEqual(150, cov["counts"]["standings"])
        self.assertEqual(30, cov["counts"]["reviewed_standings"])
        self.assertEqual(120, sum(r["provisional"] for r in cov["seasons"]))
        self.assertEqual(0, cov["counts"]["distinct_external_rows"])
        self.assertEqual(72, self.record("standing:NBA:2020-21:golden-state-warriors")["payload"]["games_in_season"])
        for name in ("Sacramento", "Indiana", "Golden State", "Minnesota", "Philadelphia", "Memphis", "Orlando"):
            result = queries.search(self.db, entity=name, kind="standing", season="2020-21")
            self.assertEqual("provisional", result["records"][0]["status"])
        self.assertEqual("reviewed", self.record("standing:NBA:2024-25:indiana-pacers")["status"])
        self.assertTrue(queries.gaps(self.db, "research_gap", "GSW"))

    def test_authored_fact_tier_can_be_an_alternate_world(self):
        node = self.record("chain_node:gsw-drafts-bane-not-wiseman")
        self.assertEqual("fact", node["payload"]["claim_tier"])
        self.assertEqual(("alternate", "rewrite:fact"), (node["layer"], node["tier"]))
        self.assertEqual("model", self.record("impact:anthony-edwards")["layer"])
        self.assertEqual("unknown", self.record("human_context:gsw-bridge-vs-reset:cannot_safely_conclude")["layer"])
        self.assertEqual("editorial", self.record("human_context:gsw-bridge-vs-reset:brain_inference")["layer"])
        self.assertEqual("characterization", self.record("human_context:gsw-bridge-vs-reset:source_said")["layer"])
        self.assertEqual(14, queries.search(self.db, kind="seed", status="inactive")["total"])
        self.assertEqual("mixed_context", self.record("ledger:haliburton:july-2025")["tier"])

    def test_draft_lens_time_and_source_quality(self):
        pre = self.record("profile:james-wiseman:pre_draft_profile")
        post = self.record("profile:james-wiseman:real_world_outcome_summary")
        self.assertNotEqual(pre["perspective"], post["perspective"])
        self.assertEqual("model", pre["layer"])
        hits = queries.search(self.db, "Wiseman", entity="GSW", period="2020", kind="contrast")
        row = self.record(hits["records"][0]["id"])
        self.assertEqual("contemporaneous_disagreement", row["tier"])
        self.assertIn("hindsight_change", row["payload"])
        athletic = next(c for c in row["citations"] if c["source"] == "ti-wiseman-athletic-draft")
        self.assertEqual("verified_paywalled", athletic["metadata"]["url_verification_status"])
        self.assertNotEqual(athletic["metadata"]["publication_date"], athletic["metadata"]["accessed_date"])
        self.assertTrue(queries.gaps(self.db, "unresolved_source"))
        self.assertEqual("needs_specific_source", self.record("timeline:tor-siakam-exit-era")["status"])

    def test_source_cross_references_and_old_verification_are_not_fresh_evidence(self):
        audit = self.record("verification:url-audit")
        self.assertEqual("historical_snapshot", audit["status"])
        self.assertTrue(audit["payload"]["replaced_or_removed_urls"])
        source = self.record("source:ti-sabonis-trade-nba")
        matches = queries.search(self.db, source=source["payload"]["id"])
        self.assertEqual(matches["total"], queries.search(self.db, source=source["payload"]["url"])["total"])
        self.assertIn("timeline", matches["by_kind"])
        self.assertEqual(1, matches["by_kind"]["transaction"])

    def test_historical_path_and_hypothetical_effect_are_independent(self):
        trace = queries.trace(self.db, "haliburton-sabonis-2022")
        path = {e["later"]: e for e in trace["downstream"]}
        first, second = path["transaction:huerter-2022"], path["transaction:fox-lavine-2025"]
        self.assertEqual(("Justin Holiday", "Kevin Huerter"), (first["asset"], second["asset"]))
        self.assertEqual(first["later"], second["earlier"])
        self.assertEqual("sourced_context", path["transaction:siakam-2024"]["relation"])
        for key in (first["later"], second["later"]):
            txn = self.record(key)
            self.assertEqual("history", txn["layer"])
            self.assertTrue(txn["citations"][0]["url"].startswith("https://www.nba.com/"))
            self.assertEqual("alternate", self.record(path[key]["evidence"])["layer"])
        self.assertEqual("2026-12-11", self.record("ledger:haliburton:feb-8-2022")["evidence_cutoff"])
        self.assertTrue(any("2027" in i["detail"] for i in trace["start"]["issues"]))
        self.assertEqual(1, queries.search(self.db, entity="Hali", kind="transaction")["total"])

    def test_bane_basis_and_two_actual_rights_paths(self):
        row = self.record("transaction:bane-2025")
        self.assertEqual("2024-25", row["season"])
        self.assertEqual(8, len(row["movements"]))
        self.assertTrue(any("Top-two" in r["terms"] for r in row["movements"]))
        self.assertEqual("2025-26", self.record("trade_hit:bane-2025:desmond-bane")["season"])
        result = self.record("comparison:bane-2025:MEM")
        from tools.cap_calculator import transaction_comparison
        raw = json.loads((ROOT / "knowledge/transactions/step5-cap-events.json").read_text())
        self.assertEqual(transaction_comparison(raw["bane-2025"], "MEM"), result["payload"])
        self.assertEqual(("derived", "listed_contracts_not_legality"), (result["layer"], result["tier"]))
        edges = queries.trace(self.db, "bane-2025")["downstream"]
        self.assertEqual(2, sum(e["later"] == "transaction:coward-2025" for e in edges))
        self.assertIn("transaction:okorie-lopez-2026", {e["later"] for e in edges})
        self.assertEqual("sourced_context", next(e["relation"] for e in edges if "morant" in e["later"]))
        self.assertEqual(5, queries.search(self.db, entity=BANE, kind="asset_path")["total"])

    def test_dates_basis_missing_and_inapplicable_never_conflated(self):
        self.assertEqual("unknown", self.record("room:IND:2022-23")["payload"]["apron"]["status"])
        self.assertEqual("not_applicable", self.record("room:IND:2022-23")["payload"]["first_apron"]["status"])
        self.assertIsNone(self.record("contract:myles-turner:original_before_renegotiation:2022-23")["payload"]["cap_hit"])
        self.assertEqual(2, queries.search(self.db, kind="contract", entity="Sabonis", season="2023-24")["total"])
        self.assertTrue(queries.gaps(self.db, "basis", "Sabonis"))
        self.assertTrue(self.record("transaction:wiseman-indiana-2024")["issues"])
        self.assertEqual("2026-02-01", self.record("timeline:phi-jaylen-brown-2026")["period"])
        self.assertTrue(any("2026-07-06" in r["detail"] for r in queries.gaps(self.db, "conflict", "PHI")))

    def test_saved_investigations_keep_approval_and_source_documents(self):
        from what_if_app.cases import Catalog
        catalog = Catalog()
        for slug in SUBJECTS:
            saved = catalog.load(slug)
            row = self.record("case:" + slug)
            self.assertEqual(saved["status"], row["status"])
            self.assertEqual(saved["digest"], row["payload"]["digest"])
            for name, text in saved["documents"].items():
                self.assertEqual(text, self.record(f"document:scenarios/{slug}/{name}.md")["payload"])
            self.assertEqual("alternate", self.record("branch:" + slug + ":premise")["layer"])
        self.assertIn("Haliburton", self.record("case:" + HALI)["title"])
        self.assertEqual(42, queries.search(self.db, kind="review_call", status="open")["total"])
        self.assertEqual(queries.search(self.db, kind="ledger")["total"], queries.search(self.db, kind="branch_read")["total"])
        self.assertEqual("private_prototype", self.record("case:" + MITCHELL)["status"])
        self.assertEqual(2, len(self.record("transaction:mitchell-2017")["citations"]))
        self.assertEqual(2, len(queries.trace(self.db, "lowry-2021")["downstream"]))
        self.assertEqual("conditional_hard_dependency", queries.trace(self.db, "wiseman-indiana-2024")["downstream"][0]["relation"])

    def test_keegan_and_derived_material_are_not_interchangeable(self):
        self.assertEqual((ROOT / RAW).read_text(), self.record("document:" + RAW)["payload"])
        for i in range(1, 9):
            key = f"ti-calib-v111-s{i}"
            raw = self.record("response:" + key)
            self.assertIn(raw["payload"], (ROOT / RAW).read_text())
            self.assertEqual("Keegan", raw["attribution"])
            self.assertEqual("derived", self.record("calibration:" + key)["layer"])
            if i in (6, 7):
                self.assertEqual("paste_warning", raw["status"])
            if i in (2, 8):
                self.assertEqual("invalid_prompt_qualitative_only", raw["status"])
        self.assertEqual("personal", self.record("annotation:7")["layer"])
        self.assertIn(self.record("annotation:7")["payload"], (ROOT / TASTE).read_text())
        self.assertEqual("editorial", self.record("proposal:7")["layer"])
        self.assertEqual("inactive", self.record("preference:maxey-lebron-over-edwards-reassignment-v1")["status"])
        self.assertEqual("AI_review", self.record("evaluation:C01")["tier"])
        self.assertEqual("alternate", self.record("hero:gold-a")["layer"])

    def test_historical_examples_are_not_a_claim_of_era_coverage(self):
        self.assertEqual("cited_excerpt", self.record("transaction:gasol-2008")["status"])
        self.assertEqual("transaction:holiday-2020", queries.trace(self.db, "harden-2012")["downstream"][0]["later"])
        self.assertEqual(0, queries.search(self.db, kind="standing", season="2007-08")["total"])
        self.assertEqual(0, self.db.execute("""SELECT count(*) FROM origins JOIN resources USING(path)
                                             WHERE treatment='excluded'""").fetchone()[0])
        for path in ("data/generated/redraft2020/top3-scenario-cache.json", "dist/index.html"):
            self.assertEqual("excluded", self.db.execute("SELECT treatment FROM resources WHERE path=?", (path,)).fetchone()[0])

    def test_cli_json_and_missing_inputs_do_not_mutate(self):
        stream = io.StringIO()
        with redirect_stdout(stream):
            result = main(["--home", str(self.home), "about", "Hali", "--kind", "pick", "--json"])
        self.assertEqual(0, result)
        self.assertEqual("pick:NBA:2020:12", json.loads(stream.getvalue())["records"][0]["id"])
        with TemporaryDirectory() as other:
            with self.assertRaises(ValueError):
                open_library(Path(other) / DATABASE)
            self.assertFalse((Path(other) / DATABASE).exists())


class RevisionTests(unittest.TestCase):
    def test_update_retains_previous_interpretation_and_lost_source_requires_confirmation(self):
        with TemporaryDirectory() as temp:
            home = Path(temp)
            extra = home / "starter"
            extra.mkdir()
            note = extra / "AGENTIFY-GUIDE.md"
            note.write_text("original note")
            build(home, starter=extra, previous=home)
            note.write_text("revised note")
            build(home, starter=extra, previous=home)
            dbfile = home / DATABASE
            with closing(open_library(dbfile)) as db:
                key = "document:@starter/AGENTIFY-GUIDE.md"
                self.assertEqual("revised note", queries.show(db, key)["payload"])
                self.assertEqual("original note", queries.versions(db, key)[0]["record"]["payload"])
                self.assertEqual(1, db.execute("SELECT COUNT(*) FROM versions").fetchone()[0])
            before = file_hash(dbfile)
            with self.assertRaisesRegex(ValueError, "Missing previously indexed inputs"):
                build(home, starter=home, previous=home)
            self.assertEqual(before, file_hash(dbfile))

    def test_failed_publish_and_foreign_database_are_safe(self):
        with TemporaryDirectory() as temp:
            home = Path(temp)
            dbfile = home / DATABASE
            with closing(sqlite3.connect(dbfile)) as foreign:
                foreign.execute("CREATE TABLE other(value TEXT)")
            before = file_hash(dbfile)
            with self.assertRaisesRegex(ValueError, "unrelated"):
                build(home)
            self.assertEqual(before, file_hash(dbfile))
        with TemporaryDirectory() as temp:
            home = Path(temp)
            build(home, starter=home)
            before = file_hash(home / DATABASE)
            (home / "AGENTIFY-GUIDE.md").write_text("New input")
            with patch("nba_library.build.os.replace", side_effect=OSError("publish interrupted")):
                with self.assertRaisesRegex(OSError, "publish interrupted"):
                    build(home, starter=home)
            self.assertEqual(before, file_hash(home / DATABASE))
