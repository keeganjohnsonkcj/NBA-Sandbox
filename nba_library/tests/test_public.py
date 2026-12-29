"""Checks that must pass on a clean Git checkout and on the private working tree."""

import shutil
import unittest
from contextlib import closing
from pathlib import Path
from tempfile import TemporaryDirectory

from nba_library import queries
from nba_library.build import DATABASE, ROOT, build, open_library
from nba_library.optional import BEYOND_DRAFT, present, private_pack
from nba_library.store import file_hash


class PublicCheckoutTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tmp = TemporaryDirectory()
        cls.addClassCleanup(cls.tmp.cleanup)
        cls.home = Path(cls.tmp.name)
        cls.file = cls.home / DATABASE
        cls.initial = build(cls.home, starter=cls.home / "no-starter", previous=cls.home / "no-previous")
        cls.db = open_library(cls.file)
        cls.addClassCleanup(cls.db.close)

    def test_repeat_build_is_a_no_op(self):
        before = file_hash(self.file)
        result = build(self.home, starter=self.home / "no-starter", previous=self.home / "no-previous")
        self.assertEqual("unchanged", result["status"])
        self.assertEqual(self.initial["fingerprint"], result["fingerprint"])
        self.assertEqual(before, file_hash(self.file))

    def test_pick_12_player_lookup_and_standings(self):
        pick = queries.show(self.db, "pick:NBA:2020:12")
        self.assertEqual("player:tyrese-haliburton", pick["payload"]["selections"][0]["player"])
        self.assertTrue(pick["origins"])
        self.assertTrue(any(c["url"] for c in pick["citations"]))
        found = queries.search(self.db, entity="Hali")
        self.assertEqual("player:tyrese-haliburton", found["identity"]["id"])
        self.assertGreaterEqual(found["total"], 1)
        cov = queries.coverage(self.db)
        self.assertEqual(150, cov["counts"]["standings"])
        self.assertEqual(30, cov["counts"]["reviewed_standings"])
        self.assertEqual(120, sum(row["provisional"] for row in cov["seasons"]))
        self.assertEqual("provisional", queries.show(self.db, "standing:NBA:2020-21:golden-state-warriors")["status"])
        self.assertEqual("reviewed", queries.show(self.db, "standing:NBA:2024-25:indiana-pacers")["status"])
        self.assertEqual(0, cov["counts"]["distinct_external_rows"])
        self.assertTrue(queries.gaps(self.db, "missing_resource"))
        self.assertTrue(queries.gaps(self.db, "coverage"))

    def test_committed_baseline_or_private_draft_depth(self):
        picks = queries.search(self.db, kind="pick")["total"]
        if present(ROOT, BEYOND_DRAFT):
            self.assertEqual(60, picks)
        else:
            self.assertEqual(14, picks)
            self.assertEqual(0, queries.search(self.db, kind="pick", entity="Bane")["total"])
            missing = " ".join(row["detail"] for row in queries.gaps(self.db, "missing_resource"))
            self.assertIn("1–14", missing)
            self.assertIn("reality-beyond-rewrite.json", missing)

    def test_private_markers_are_optional(self):
        if private_pack(ROOT):
            self.assertEqual(60, queries.coverage(self.db)["counts"]["picks"])
            self.assertEqual(4, sum(row["status"] == "awaiting_review" for row in queries.coverage(self.db)["review"]))
        else:
            self.assertEqual(0, queries.search(self.db, kind="case")["total"])
            self.assertEqual(0, queries.search(self.db, kind="contract")["total"])


def copy_checkout(destination):
    shutil.copytree(ROOT, destination, ignore=shutil.ignore_patterns(
        ".git", ".venv", "__pycache__", "local", "node_modules"))


class CoverageGuardTests(unittest.TestCase):
    def test_malformed_required_input_does_not_replace_a_good_index(self):
        with TemporaryDirectory() as temp:
            root = Path(temp) / "root"
            home = Path(temp) / "home"
            for name in ("data", "logic", "app", "docs", "design", "tools"):
                src = ROOT / name
                if src.exists():
                    shutil.copytree(src, root / name, ignore=shutil.ignore_patterns("generated"))
            generated = ROOT / "data/generated/redraft2020"
            if generated.is_dir():
                dest = root / "data/generated/redraft2020"
                dest.mkdir(parents=True, exist_ok=True)
                for name in ("lead-story-calibration-labels.json", "lead-story-calibration.json",
                             "team-intelligence-source-audit.json"):
                    src = generated / name
                    if src.is_file():
                        shutil.copy2(src, dest / name)
            for name in ("README.md", "NBA_PROJECT_CHARTER.md"):
                if (ROOT / name).is_file():
                    shutil.copy2(ROOT / name, root / name)
            build(home, root=root, starter=home / "no-starter", previous=home / "no-previous")
            before = file_hash(home / DATABASE)
            draft = root / "data/reality/2020/actual-draft.json"
            draft.write_text("{not-json")
            with self.assertRaises(ValueError):
                build(home, root=root, starter=home / "no-starter", previous=home / "no-previous")
            self.assertEqual(before, file_hash(home / DATABASE))
            with closing(open_library(home / DATABASE)) as db:
                self.assertEqual("player:tyrese-haliburton",
                                 queries.show(db, "pick:NBA:2020:12")["payload"]["selections"][0]["player"])

    def test_missing_optional_coverage_does_not_replace_a_good_index(self):
        if not present(ROOT, BEYOND_DRAFT):
            self.skipTest("Private full-draft file is not in this checkout")
        with TemporaryDirectory() as temp:
            home = Path(temp) / "home"
            build(home, starter=home / "no-starter", previous=home / "no-previous")
            before = file_hash(home / DATABASE)
            clean = Path(temp) / "clean-root"
            copy_checkout(clean)
            beyond = clean / BEYOND_DRAFT
            self.assertTrue(beyond.is_file())
            beyond.unlink()
            with self.assertRaisesRegex(ValueError, "Unexpected loss of existing coverage|Missing previously indexed inputs"):
                build(home, root=clean, starter=home / "no-starter", previous=home / "no-previous")
            self.assertEqual(before, file_hash(home / DATABASE))
            with closing(open_library(home / DATABASE)) as db:
                self.assertEqual(60, queries.search(db, kind="pick")["total"])

    def test_partial_private_inputs_skip_on_first_use(self):
        if not private_pack(ROOT):
            self.skipTest("Private research pack is not in this checkout")
        omissions = (
            ("tools/cap_calculator.py", "Finance pack not present"),
            (BEYOND_DRAFT, "reality-beyond-rewrite.json"),
            ("what_if_app/cases.py", "what_if_app/cases.py"),
        )
        for relative, marker in omissions:
            with self.subTest(relative), TemporaryDirectory() as temp:
                root = Path(temp) / "root"
                home = Path(temp) / "home"
                copy_checkout(root)
                (root / relative).unlink()
                result = build(home, root=root, starter=home / "no-starter", previous=home / "no-previous")
                self.assertEqual("built", result["status"])
                with closing(open_library(home / DATABASE)) as db:
                    missing = " ".join(row["detail"] for row in queries.gaps(db, "missing_resource"))
                    self.assertIn(marker, missing)
                    self.assertEqual("ok", db.execute("PRAGMA integrity_check").fetchone()[0])
                    self.assertFalse(db.execute("PRAGMA foreign_key_check").fetchone())
                    if relative == BEYOND_DRAFT:
                        self.assertEqual(14, queries.search(db, kind="pick")["total"])
                    if relative == "tools/cap_calculator.py":
                        self.assertEqual(0, queries.search(db, kind="contract")["total"])
                    if relative == "what_if_app/cases.py":
                        self.assertEqual(0, queries.search(db, kind="case", status="awaiting_review")["total"])
