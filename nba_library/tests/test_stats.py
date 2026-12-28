"""All fixture measurements live in disposable indexes, never in the research collection."""

import csv
import gzip
import json
import unittest
from contextlib import closing
from pathlib import Path
from tempfile import TemporaryDirectory

from nba_library import queries
from nba_library.build import DATABASE, ROOT, build, open_library
from nba_library.optional import present
from nba_library.store import file_hash


class StatisticalImports(unittest.TestCase):
    def setUp(self):
        tmp = TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.home = Path(tmp.name)
        self.folder = self.home / "imports"
        self.folder.mkdir()
        self.dbfile = self.home / DATABASE

    def write(self, key, raw, **opts):
        manifest = {
            "id": key, "provider": "test", "source_url": f"https://example.org/fixtures/{key}",
            "file": raw.name, "retrieved_on": "2026-12-11", "method": "test_method",
            "grain": "player_season", "fields": {"player_id": "p", "season": "season"},
            "defaults": {"league": "NBA", "phase": "regular"},
            "players": {"12": "tyrese-haliburton"},
            "metrics": {"test_metric": {"column": "m", "unit": "test_unit"}},
        }
        manifest.update(opts)
        (self.folder / (key + ".json")).write_text(json.dumps(manifest))

    def test_real_team_csv_round_trip_does_not_verify_a_provisional_season(self):
        raw = self.folder / "season.csv"
        data = json.loads((ROOT / "data/standings/2020-21.json").read_text())
        teams = {}
        with raw.open("w", newline="") as out:
            writer = csv.writer(out)
            writer.writerow(["Tm", "W", "L"])
            for entries in data["conferences"].values():
                for row in entries:
                    code = row["team_id"]
                    teams["NBA:2020-21:" + code] = code
                    writer.writerow([code, row["wins"], row["losses"]])
        self.write("roundtrip", raw, source_url=None, method="season_totals", provider="static-pack",
                   grain="team_season", teams=teams, fields={"team_id": "Tm"},
                   defaults={"phase": "regular", "league": "NBA", "season": "2020-21"},
                   metrics={"wins": {"column": "W", "unit": "games"}, "losses": {"column": "L", "unit": "games"}})
        sha = file_hash(raw)
        initial = build(self.home)
        repeated = build(self.home)
        self.assertEqual("unchanged", repeated["status"])
        self.assertEqual(initial["fingerprint"], repeated["fingerprint"])
        self.assertEqual(sha, file_hash(raw))
        with closing(open_library(self.dbfile)) as db:
            cov = queries.coverage(db)["counts"]
            self.assertEqual((30, 60), (cov["distinct_external_rows"], cov["external_numeric_observations"]))
            expected_team_seasons = 162 if present(ROOT, "knowledge/contracts/team-payrolls.json") else 150
            self.assertEqual(expected_team_seasons, cov["quantitative_team_seasons"])
            standing = queries.show(db, "standing:NBA:2020-21:sacramento-kings")
            self.assertEqual("provisional", standing["status"])
            self.assertEqual(2, sum(r["relation"] == "also_reported_not_verification" for r in standing["links"]))
            self.assertEqual(2, queries.search(db, kind="stat", entity="SAC", status="unverified")["total"])

    def test_equal_values_keep_provenance_conflicting_values_stay_separate(self):
        first = self.folder / "a.csv"
        first.write_text("p,season,m\n12,2020-21,1\n12,2020-21,1.00\n12,2020-21,2\n")
        self.write("a", first, sha256=file_hash(first))
        second = self.folder / "b.jsonl.gz"
        with gzip.open(second, "wt") as f:
            f.write('{"p":"other","season":"2020-21","m":1.0}\n')
        self.write("b", second, provider="second", players={"other": "tyrese-haliburton"})
        self.write("separate", second, provider="second", players={"other": "tyrese-haliburton"}, method="adjusted")
        build(self.home)
        with closing(open_library(self.dbfile)) as db:
            result = queries.search(db, kind="stat", entity="Hali")
            self.assertEqual(3, result["total"])
            disputed = [queries.show(db, r["id"]) for r in result["records"] if r["status"] == "disputed"]
            self.assertEqual(2, len(disputed))
            self.assertTrue(all(r["issues"] for r in disputed))
            same = next(r for r in disputed if r["payload"]["value"] == "1")
            self.assertEqual(3, len(same["origins"]))
            self.assertEqual(2, len(same["citations"]))
            self.assertEqual(1, queries.coverage(db)["counts"]["distinct_external_rows"])
            self.assertEqual(2, queries.coverage(db)["counts"]["external_disputed_values"])
            self.assertEqual("player:tyrese-haliburton", queries.resolve(db, "other")["id"])

    def test_no_name_matching_or_erasing_unavailable_data_in_an_older_era(self):
        raw = self.folder / "person.jsonl"
        raw.write_text(
            '{"p":"one","name":"Test Álex","season":"1968-69","m":"NT"}\n'
            '{"p":"two","name":"Test Alex","season":"1968-69","m":0}\n'
            '{"p":"u","name":"Tyrese Haliburton","season":"1968-69","m":null}\n'
            '{"p":"","name":"Unknown","season":"1968-69","m":1}\n'
            '{"p":"two","name":"Test Alex","season":"1968-72","m":1}\n')
        self.write("aba", raw, defaults={"league": "ABA", "phase": "regular"},
                   players={"one": {"id": "fixture-a", "name": "Test Álex"},
                            "two": {"id": "fixture-b", "name": "Test Alex"}},
                   fields={"player_id": "p", "season": "season", "player_name": "name"},
                   season_context={"ABA:1968-69": {"tracking_notes": "Fixture metric not tracked for all clubs."}},
                   missing={"NT": "not_tracked"})
        build(self.home)
        with closing(open_library(self.dbfile)) as db:
            self.assertEqual(2, queries.search(db, kind="quarantine")["total"])
            self.assertEqual(0, queries.search(db, entity="player:tyrese-haliburton", kind="stat")["total"])
            with self.assertRaisesRegex(ValueError, "Ambiguous"):
                queries.resolve(db, "test alex")
            self.assertEqual(1, queries.search(db, kind="stat", status="unresolved")["total"])
            found = {tuple(r) for r in db.execute("SELECT availability, value FROM observations")}
            self.assertEqual({("unknown", None), ("not_tracked", None), ("observed", "0")}, found)
            decade = queries.coverage(db)["decades"]["ABA:1960s"]
            self.assertEqual(1, decade["external_player_rows"])
            note = queries.search(db, kind="season_note", league="ABA", season="1968-69")
            self.assertEqual("unverified", note["records"][0]["status"])

    def test_old_team_labels_and_provider_code_reuse_are_dated(self):
        raw = self.folder / "historical.csv"
        raw.write_text("lg,yr,abbr,p,m\nBAA,1948-49,T,12,0\nNBA,1950-51,T,12,1\nABA,1969-70,T,12,2\n")
        teams = {"BAA:1948-49:T": {"id": "test-club", "name": "Earlier Club"},
                 "NBA:1950-51:T": {"id": "test-club", "name": "Later Club"},
                 "ABA:1969-70:T": {"id": "different-club", "name": "Other Club"}}
        players = {f"{k[:-1]}12": {"id": "example-" + str(i), "name": "Example " + str(i)}
                   for i, k in enumerate(teams)}
        self.write("old", raw, teams=teams, players=players, grain="player_team_season",
                   fields={"league": "lg", "season": "yr", "team_id": "abbr", "player_id": "p"},
                   defaults={"phase": "postseason"})
        build(self.home)
        with closing(open_library(self.dbfile)) as db:
            self.assertEqual(queries.resolve(db, "Earlier Club"), queries.resolve(db, "Later Club"))
            self.assertNotEqual(queries.resolve(db, "Other Club"), queries.resolve(db, "Later Club"))
            with self.assertRaisesRegex(ValueError, "Ambiguous"):
                queries.resolve(db, "12")
            names = {r[0] for r in db.execute("SELECT team_name FROM team_seasons WHERE franchise='franchise:test-club'")}
            self.assertEqual({"Earlier Club", "Later Club"}, names)
            self.assertEqual(1, queries.search(db, kind="stat", league="BAA")["total"])
            later = queries.search(db, kind="stat", league="NBA")["records"][0]
            self.assertIn("Later Club", later["title"])
            self.assertIn("Later Club", {e["name"] for e in queries.show(db, later["id"])["entities"]})

    def test_fractional_precision_is_not_lost_to_binary_float(self):
        raw = self.folder / "data.jsonl"
        text = "0.123456789012345678901"
        raw.write_text('{"p":"12","season":"2020-21","m":' + text + '}\n')
        self.write("decimal", raw)
        build(self.home)
        with closing(open_library(self.dbfile)) as db:
            self.assertEqual(text, db.execute("SELECT value FROM observations").fetchone()[0])

    def test_malformed_input_fails_with_location_without_taking_down_previous_index(self):
        raw = self.folder / "metrics.csv"
        raw.write_text("p,season,m\n12,2020-21,7\n")
        self.write("accuracy", raw)
        build(self.home)
        before = file_hash(self.dbfile)
        raw.write_text("p,season,m\n12,2020-21,7\n12,2021-22,bad\n")
        with self.assertRaisesRegex(ValueError, "metrics.csv:L3"):
            build(self.home)
        self.assertEqual(before, file_hash(self.dbfile))
        raw.write_text("p,season,m\n12,2020-21,8\n")
        with self.assertRaisesRegex(ValueError, "file changed"):
            build(self.home)
        self.assertEqual(before, file_hash(self.dbfile))
        self.write("accuracy", raw, sha256="mismatch")
        with self.assertRaisesRegex(ValueError, "hash mismatch"):
            build(self.home)
        self.assertEqual(before, file_hash(self.dbfile))
        self.write("accuracy", raw)
        result = build(self.home, allow_removals=True)
        self.assertEqual(["dataset:accuracy"], result["changed_recipes"])
        with closing(open_library(self.dbfile)) as db:
            self.assertEqual(1, len(queries.versions(db, "dataset:accuracy")))

    def test_conflicting_crosswalk_and_duplicate_columns_cannot_silently_merge(self):
        raw = self.folder / "input.csv"
        raw.write_text("p,season,m,m\n12,2020-21,1,2\n")
        self.write("a", raw)
        with self.assertRaisesRegex(ValueError, "duplicate or missing header"):
            build(self.home)
        raw.write_text("p,season,m\n12,2020-21,1\n")
        self.write("b", raw, players={"12": "tyrese-maxey"})
        with self.assertRaisesRegex(ValueError, "Conflicting crosswalk"):
            build(self.home)
        self.assertFalse(self.dbfile.exists())
