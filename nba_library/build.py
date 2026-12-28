"""Build a complete candidate offline, validate it, then publish in one filesystem operation."""

import hashlib
import json
import os
import sqlite3
from contextlib import closing
from pathlib import Path
from tempfile import TemporaryDirectory

from . import finance, intelligence, investigations, judgment, materials, redraft, routes, stats
from .store import Store, encode, file_hash

PACKAGE = Path(__file__).resolve().parent
ROOT = PACKAGE.parent
DEFAULT_HOME = PACKAGE / "local"
DATABASE = "collection.sqlite3"
SCHEMA = PACKAGE / "schema.sql"


def open_library(file):
    if file.is_symlink() or not file.is_file():
        raise ValueError(f"Expected local collection at {file}. Run python3 -m nba_library build.")
    db = sqlite3.connect(file.resolve().as_uri() + "?mode=ro", uri=True)
    try:
        db.row_factory = sqlite3.Row
        if (db.execute("PRAGMA application_id").fetchone()[0] != 0x4E42414C or
                db.execute("PRAGMA user_version").fetchone()[0] != 1):
            raise ValueError(f"Refusing to use an unrelated or incompatible file: {file}")
        return db
    except Exception:
        db.close()
        raise


def populate(s, starter, previous, imports):
    redraft.ingest(s)
    intelligence.ingest(s)
    catalog = investigations.saved_cases(s)
    finance.ingest(s)
    rows = investigations.extract(s, catalog)
    notes = investigations.prototype(s)
    routes.ingest(s, rows, notes)
    judgment.ingest(s)
    materials.project(s)
    materials.companions(s, starter, previous)
    materials.conflicts(s)
    materials.connect(s)
    stats.ingest(s, imports)
    if not s.db.execute("SELECT 1 FROM observations WHERE value IS NOT NULL LIMIT 1").fetchone():
        s.issue("missing_resource", None, "No measured rows from an external historical statistics archive.")
    s.issue("coverage", None, "No general roster, game, playoff-series or transaction archive. Selected cases only.")
    s.issue("coverage", None, "No complete dated team books or league-wide contract schedules.")


def validate(s):
    db = s.db
    for path, sha in db.execute("SELECT path, sha256 FROM resources WHERE sha256 IS NOT NULL"):
        if file_hash(s.files[path]) != sha:
            raise ValueError(f"Input changed during build: {path}")
    for rid, in db.execute("""SELECT id FROM records r WHERE NOT EXISTS
                              (SELECT 1 FROM origins o WHERE o.record=r.id)"""):
        raise ValueError("Untraceable record: " + rid)
    for rid, in db.execute("""SELECT id FROM records r WHERE kind='transaction' AND NOT EXISTS
                              (SELECT 1 FROM citations c JOIN sources u ON c.source=u.id
                               WHERE c.record=r.id AND u.url IS NOT NULL AND c.role!='background_only')"""):
        raise ValueError("No transaction evidence: " + rid)
    if db.execute("PRAGMA foreign_key_check").fetchone() or db.execute("PRAGMA integrity_check").fetchone()[0] != "ok":
        raise ValueError("Library relationships or integrity check failed")
    db.execute("INSERT INTO search_index(search_index) VALUES ('integrity-check')")


def fingerprint(db):
    """Hash logical rows in primary-key order, independent of pages, build time and revision history."""
    h = hashlib.sha256()
    for table in ("resources", "records", "origins", "sources", "citations", "entities", "aliases",
                  "mentions", "seasons", "team_seasons", "links", "movements", "routes", "issues", "observations"):
        h.update(table.encode())
        info = db.execute(f"PRAGMA table_info({table})").fetchall()
        keys = ",".join(r["name"] for r in sorted(info, key=lambda r: r["pk"]) if r["pk"])
        for row in db.execute(f"SELECT * FROM {table} ORDER BY {keys}"):
            h.update(encode(tuple(row)).encode())
    for row in db.execute("SELECT record,title,body FROM search_index ORDER BY record"):
        h.update(encode(tuple(row)).encode())
    return h.hexdigest()


def coverage_counts(db):
    return {kind: db.execute("SELECT count(*) FROM records WHERE kind=?", (kind,)).fetchone()[0]
            for kind in ("pick", "standing", "case", "transaction", "contract", "payroll")}


def preserve_versions(old, new, revision, allow_removals):
    def inputs(db):
        return {row[0] for row in db.execute("SELECT path FROM resources WHERE treatment!='excluded'")}

    dropped = inputs(old) - inputs(new)
    if dropped and not allow_removals:
        raise ValueError("Missing previously indexed inputs (restore them or use --allow-removals): "
                         + ", ".join(sorted(dropped)))
    new.executemany("INSERT INTO versions VALUES (?,?,?)", old.execute("SELECT * FROM versions"))
    # Store previous recipes and file hashes rather than duplicate entire statistical archives.
    changes = []
    for row in old.execute("SELECT * FROM records WHERE kind NOT IN ('stat','quarantine')"):
        rid = row["id"]
        current = new.execute("SELECT * FROM records WHERE id=?", (rid,)).fetchone()
        if row == current:
            continue
        if row["kind"] == "dataset":
            if current and not allow_removals:
                before, after = json.loads(row["payload"]), json.loads(current["payload"])
                if before["file_sha256"] != after["file_sha256"]:
                    raise ValueError(f"{rid}: file changed. Preserve it and register the revision under a new "
                                     "ID, or confirm replacement with --allow-removals.")
            changes.append(rid)
        snapshot = dict(row)
        for key, query in (
            ("origins", """SELECT o.path,locator,transform,sha256 FROM origins o
                           JOIN resources USING(path) WHERE record=?"""),
            ("citations", """SELECT source,label,retrieved,role,url,metadata FROM citations c
                             JOIN sources u ON c.source=u.id WHERE record=?"""),
            ("entities", "SELECT entity,role FROM mentions WHERE record=?"),
        ):
            snapshot[key] = [dict(r) for r in old.execute(query, (rid,))]
        new.execute("INSERT INTO versions VALUES (?,?,?)", (revision, rid, encode(snapshot)))
    return changes


def build(home=DEFAULT_HOME, *, root=ROOT, starter=None, previous=None, allow_removals=False):
    home, root = Path(home), Path(root)
    starter = starter or root.parent / "keegan-nba-sandbox"
    previous = previous or Path.home() / "Documents/GitHub/NBA-Sandbox"
    home.mkdir(parents=True, exist_ok=True, mode=0o700)
    file = home / DATABASE
    if file.is_symlink():
        raise ValueError(f"Refusing to replace symbolic link: {file}")
    # SQLite releases this advisory writer lock even if the process is interrupted.
    with closing(sqlite3.connect(home / ".writer", timeout=0)) as lock, TemporaryDirectory(dir=home) as temp:
        lock.execute("BEGIN EXCLUSIVE")
        candidate = Path(temp) / DATABASE
        revision = 1
        with closing(sqlite3.connect(candidate)) as db:
            db.row_factory = sqlite3.Row
            db.executescript(SCHEMA.read_text())
            store = Store(db, root)
            populate(store, Path(starter), Path(previous), home / "imports")
            validate(store)
            checksum = fingerprint(db)
            result = {"path": str(file), "fingerprint": checksum,
                      "records": db.execute("SELECT COUNT(*) FROM records").fetchone()[0],
                      "issues": db.execute("SELECT COUNT(*) FROM issues").fetchone()[0]}
            if file.exists():
                with closing(open_library(file)) as old:
                    meta = dict(old.execute("SELECT key,value FROM metadata"))
                    revision = int(meta["revision"])
                    if meta["fingerprint"] == checksum and fingerprint(old) == checksum:
                        return dict(result, status="unchanged", revision=revision)
                    lost = {kind: (before, after) for kind, before in coverage_counts(old).items()
                            if (after := coverage_counts(db)[kind]) < before}
                    if lost and not allow_removals:
                        detail = ", ".join(f"{kind} {before}->{after}" for kind, (before, after) in lost.items())
                        raise ValueError("Unexpected loss of existing coverage (restore the missing inputs "
                                         "or use --allow-removals): " + detail)
                    changes = preserve_versions(old, db, revision, allow_removals)
                    if changes:
                        result["changed_recipes"] = changes
                    revision += 1
            db.executemany("INSERT INTO metadata VALUES (?,?)",
                           [("fingerprint", checksum), ("revision", str(revision))])
            db.commit()
        candidate.chmod(0o600)
        os.replace(candidate, file)
        return dict(result, status="built", revision=revision)
