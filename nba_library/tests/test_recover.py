"""Backup and restore use disposable copies. They never write the live collection."""

import json
import shutil
import unittest
from contextlib import closing
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch

from nba_library.build import DATABASE, build, open_library
from nba_library.recover import backup, collection_state, restore, version_digest
from nba_library.store import file_hash


class RecoveryTests(unittest.TestCase):
    def test_restore_keeps_history_that_a_cold_rebuild_does_not(self):
        with TemporaryDirectory() as temp:
            root = Path(temp)
            home = root / "home"
            starter = home / "starter"
            starter.mkdir(parents=True)
            note = starter / "AGENTIFY-GUIDE.md"
            note.write_text("original note")
            build(home, starter=starter, previous=home)
            note.write_text("revised note")
            build(home, starter=starter, previous=home)
            live = home / DATABASE
            before = collection_state(live)
            versions = version_digest(live)
            self.assertGreaterEqual(versions["count"], 1)

            archive = root / "backup"
            manifest = backup(archive, home)
            self.assertEqual(before["sha256"], manifest["collection"]["sha256"])
            self.assertEqual(versions, manifest["versions"])

            restored_home = root / "restored"
            result = restore(archive, restored_home)
            self.assertEqual(before["sha256"], result["sha256"])
            self.assertEqual(versions["count"], result["versions"])
            rebuilt = build(restored_home, starter=starter, previous=home)
            self.assertEqual("unchanged", rebuilt["status"])
            self.assertEqual(versions, version_digest(restored_home / DATABASE))

            cold = root / "cold"
            fresh = build(cold, starter=starter, previous=home)
            self.assertEqual(before["fingerprint"], fresh["fingerprint"])
            self.assertEqual(0, version_digest(cold / DATABASE)["count"])
            self.assertNotEqual(file_hash(live), file_hash(cold / DATABASE))

    def test_restore_refuses_occupied_destination_even_with_replace(self):
        with TemporaryDirectory() as temp:
            root = Path(temp)
            home = root / "home"
            build(home, starter=home, previous=home)
            archive = root / "backup"
            backup(archive, home)
            before = file_hash(home / DATABASE)
            with self.assertRaisesRegex(ValueError, "new or empty destination"):
                restore(archive, home)
            with self.assertRaisesRegex(ValueError, "new or empty destination"):
                restore(archive, home, replace=True)
            self.assertEqual(before, file_hash(home / DATABASE))
            with closing(open_library(home / DATABASE)) as db:
                self.assertEqual("ok", db.execute("PRAGMA integrity_check").fetchone()[0])

    def test_restore_refuses_existing_imports_and_leaves_them_intact(self):
        with TemporaryDirectory() as temp:
            root = Path(temp)
            home = root / "home"
            build(home, starter=home, previous=home)
            archive = root / "backup"
            backup(archive, home)
            dest = root / "dest"
            keep = dest / "imports" / "keep.csv"
            keep.parent.mkdir(parents=True)
            keep.write_text("keep-me\n")
            with self.assertRaisesRegex(ValueError, "new or empty destination"):
                restore(archive, dest)
            self.assertTrue(keep.is_file())
            self.assertEqual("keep-me\n", keep.read_text())
            self.assertFalse((dest / DATABASE).exists())

    def test_tampered_backup_is_rejected(self):
        with TemporaryDirectory() as temp:
            root = Path(temp)
            home = root / "home"
            build(home, starter=home, previous=home)
            archive = root / "backup"
            backup(archive, home)
            manifest = json.loads((archive / "manifest.json").read_text())
            manifest["collection"]["sha256"] = "0" * 64
            (archive / "manifest.json").write_text(json.dumps(manifest))
            dest = root / "other"
            with self.assertRaisesRegex(ValueError, "do not match"):
                restore(archive, dest)
            self.assertFalse(dest.exists())

    def test_altered_or_missing_import_is_rejected_before_restore(self):
        with TemporaryDirectory() as temp:
            root = Path(temp)
            home = root / "home"
            build(home, starter=home, previous=home)
            imports = home / "imports"
            imports.mkdir()
            raw = imports / "keep.csv"
            raw.write_text("original-csv\n")
            (imports / "keep.json").write_text("{}\n")
            archive = root / "backup"
            backup(archive, home)
            dest = root / "dest"
            (archive / "imports" / "keep.csv").write_text("altered-csv\n")
            with self.assertRaisesRegex(ValueError, "changed"):
                restore(archive, dest)
            self.assertFalse(dest.exists())
            (archive / "imports" / "keep.csv").write_text("original-csv\n")
            (archive / "imports" / "keep.csv").unlink()
            with self.assertRaisesRegex(ValueError, "missing"):
                restore(archive, dest)
            self.assertFalse(dest.exists())

    def test_restore_rejects_imports_file_collision_and_leaves_database(self):
        with TemporaryDirectory() as temp:
            root = Path(temp)
            original = root / "original"
            other = root / "other"
            build(original, starter=original, previous=original)
            starter = other / "starter"
            starter.mkdir(parents=True)
            (starter / "AGENTIFY-GUIDE.md").write_text("other note")
            build(other, starter=starter, previous=other)
            imports = other / "imports"
            imports.mkdir()
            (imports / "keep.csv").write_text("from-backup\n")
            archive = root / "backup"
            backup(archive, other)
            dest = root / "dest"
            dest.mkdir()
            (dest / DATABASE).write_bytes((original / DATABASE).read_bytes())
            (dest / "imports").write_text("occupied-file\n")
            before = file_hash(dest / DATABASE)
            with self.assertRaisesRegex(ValueError, "new or empty destination"):
                restore(archive, dest, replace=True)
            self.assertEqual(before, file_hash(dest / DATABASE))
            self.assertTrue((dest / "imports").is_file())
            self.assertEqual("occupied-file\n", (dest / "imports").read_text())

    def test_restore_rejects_directory_at_csv_path(self):
        with TemporaryDirectory() as temp:
            root = Path(temp)
            home = root / "home"
            build(home, starter=home, previous=home)
            imports = home / "imports"
            imports.mkdir()
            (imports / "keep.csv").write_text("from-backup\n")
            (imports / "keep.json").write_text("{}\n")
            archive = root / "backup"
            backup(archive, home)
            dest = root / "dest"
            occupied = dest / "imports" / "keep.csv"
            occupied.mkdir(parents=True)
            with self.assertRaisesRegex(ValueError, "new or empty destination"):
                restore(archive, dest, replace=True)
            self.assertTrue(occupied.is_dir())
            self.assertFalse((occupied / "keep.csv").exists())
            self.assertFalse((dest / DATABASE).exists())

    def test_failed_copy_leaves_destination_untouched(self):
        with TemporaryDirectory() as temp:
            root = Path(temp)
            home = root / "home"
            build(home, starter=home, previous=home)
            imports = home / "imports"
            imports.mkdir()
            (imports / "keep.csv").write_text("from-backup\n")
            archive = root / "backup"
            backup(archive, home)
            dest = root / "dest"
            dest.mkdir()
            with patch("nba_library.recover.shutil.copy2", side_effect=OSError("copy interrupted")):
                with self.assertRaisesRegex(OSError, "copy interrupted"):
                    restore(archive, dest)
            self.assertTrue(dest.is_dir())
            self.assertEqual([], list(dest.iterdir()))
            self.assertFalse((dest / DATABASE).exists())
            missing = root / "missing"
            with patch("nba_library.recover.shutil.copy2", side_effect=OSError("copy interrupted")):
                with self.assertRaisesRegex(OSError, "copy interrupted"):
                    restore(archive, missing)
            self.assertFalse(missing.exists())

    def _assert_restore_rejected(self, archive, dest, replace):
        hold = dest.with_name(dest.name + ".restore-hold")
        with self.assertRaises(ValueError):
            restore(archive, dest, replace=replace)
        self.assertFalse((dest / DATABASE).exists())
        self.assertFalse(hold.exists())
        self.assertFalse(hold.is_symlink())

    def test_restore_rejects_writer_lock_left_by_failed_build(self):
        with TemporaryDirectory() as temp:
            root = Path(temp)
            home = root / "home"
            build(home, starter=home, previous=home)
            archive = root / "backup"
            backup(archive, home)
            checkout = root / "checkout"
            shutil.copytree(Path(__file__).resolve().parents[2], checkout,
                            ignore=shutil.ignore_patterns(".git", "local"))
            missing = checkout / "data/reality/2020/actual-draft.json"
            self.assertTrue(missing.is_file())
            missing.unlink()
            dest = root / "failed-home"
            with self.assertRaisesRegex(ValueError, "actual-draft.json"):
                build(dest, root=checkout, starter=dest, previous=dest)
            self.assertEqual([".writer"], sorted(path.name for path in dest.iterdir()))
            for replace in (False, True):
                self._assert_restore_rejected(archive, dest, replace)
                self.assertEqual([".writer"], sorted(path.name for path in dest.iterdir()))
                self.assertTrue((dest / ".writer").is_file())

    def test_restore_rejects_destination_symlink_to_empty_directory(self):
        with TemporaryDirectory() as temp:
            root = Path(temp)
            home = root / "home"
            build(home, starter=home, previous=home)
            archive = root / "backup"
            backup(archive, home)
            target = root / "link-target"
            target.mkdir()
            dest = root / "link-home"
            dest.symlink_to(target)
            for replace in (False, True):
                self._assert_restore_rejected(archive, dest, replace)
                self.assertTrue(dest.is_symlink())
                self.assertEqual(target.resolve(), dest.resolve())
                self.assertEqual([], list(target.iterdir()))
                self.assertFalse((target / DATABASE).exists())

    def test_restore_rejects_dangling_destination_symlink(self):
        with TemporaryDirectory() as temp:
            root = Path(temp)
            home = root / "home"
            build(home, starter=home, previous=home)
            archive = root / "backup"
            backup(archive, home)
            dest = root / "dangling-home"
            dest.symlink_to(root / "missing-target")
            for replace in (False, True):
                with self.assertRaisesRegex(ValueError, "symbolic link"):
                    restore(archive, dest, replace=replace)
                self.assertTrue(dest.is_symlink())
                self.assertFalse(dest.exists())
                self.assertFalse((dest / DATABASE).exists())
                self.assertFalse(dest.with_name(dest.name + ".restore-hold").exists())

    def test_restore_succeeds_into_new_and_empty_directories(self):
        with TemporaryDirectory() as temp:
            root = Path(temp)
            home = root / "home"
            build(home, starter=home, previous=home)
            archive = root / "backup"
            backup(archive, home)
            missing = root / "new-home"
            result = restore(archive, missing)
            self.assertEqual(file_hash(home / DATABASE), result["sha256"])
            self.assertTrue((missing / DATABASE).is_file())
            empty = root / "empty-home"
            empty.mkdir()
            result = restore(archive, empty)
            self.assertEqual(file_hash(home / DATABASE), result["sha256"])
            self.assertTrue((empty / DATABASE).is_file())
            self.assertFalse(empty.with_name(empty.name + ".restore-hold").exists())

    def test_failed_publish_leaves_destination_untouched(self):
        with TemporaryDirectory() as temp:
            root = Path(temp)
            home = root / "home"
            build(home, starter=home, previous=home)
            archive = root / "backup"
            backup(archive, home)
            empty = root / "empty-home"
            empty.mkdir()
            with patch("nba_library.recover.os.replace", side_effect=OSError("publish interrupted")):
                with self.assertRaisesRegex(OSError, "publish interrupted"):
                    restore(archive, empty)
            self.assertTrue(empty.is_dir())
            self.assertEqual([], list(empty.iterdir()))
            self.assertFalse((empty / DATABASE).exists())
            self.assertFalse(empty.with_name(empty.name + ".restore-hold").exists())
            missing = root / "missing-home"
            with patch("nba_library.recover.os.replace", side_effect=OSError("publish interrupted")):
                with self.assertRaisesRegex(OSError, "publish interrupted"):
                    restore(archive, missing)
            self.assertFalse(missing.exists())
            self.assertFalse(missing.with_name(missing.name + ".restore-hold").exists())
