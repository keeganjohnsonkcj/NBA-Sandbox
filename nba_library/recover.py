"""Private backup and restore. Local copies are not an off-device backup."""

import json
import os
import shutil
import sqlite3
import subprocess
import tempfile
from contextlib import closing
from datetime import datetime, timezone
from pathlib import Path

from .build import DATABASE, DEFAULT_HOME, ROOT, fingerprint, open_library
from .optional import PRIVATE_MARKERS, present
from .store import file_hash

IMPORTS = "imports"
INPUTS = "inputs"
COMPANIONS = "companions"
PACKAGE_MANIFEST = "package-manifest.json"
CODE_DEPENDENCIES = (
    "tools/cap_calculator.py",
    "what_if_app/__init__.py",
    "what_if_app/cases.py",
    "what_if_app/cases.json",
)
SECRET_NAMES = {".env", ".env.local", "credentials.json", "id_rsa", "id_ed25519"}
PREVIOUS_FILES = (
    "data/teams/intelligence/calibration/pairwise-preferences-v1.json",
    "data/players/2020/editorial-event-chains.json",
    "data/sources/verification-notes.json",
    "data/pack-meta.json",
    "design/product-voice.md",
)


def collection_state(file):
    file = Path(file)
    with closing(open_library(file)) as db:
        meta = dict(db.execute("SELECT key,value FROM metadata"))
        return {
            "path": str(file),
            "sha256": file_hash(file),
            "bytes": file.stat().st_size,
            "records": db.execute("SELECT count(*) FROM records").fetchone()[0],
            "issues": db.execute("SELECT count(*) FROM issues").fetchone()[0],
            "versions": db.execute("SELECT count(*) FROM versions").fetchone()[0],
            "revision": int(meta["revision"]),
            "fingerprint": meta["fingerprint"],
            "computed_fingerprint": fingerprint(db),
            "integrity": db.execute("PRAGMA integrity_check").fetchone()[0],
            "foreign_keys": [tuple(row) for row in db.execute("PRAGMA foreign_key_check")],
        }


def version_digest(file):
    with closing(open_library(file)) as db:
        rows = [tuple(row) for row in db.execute(
            "SELECT revision, record, previous FROM versions ORDER BY revision, record")]
    return {"count": len(rows), "sha256": file_hash_bytes(json.dumps(rows, ensure_ascii=False).encode())}


def file_hash_bytes(data):
    import hashlib
    return hashlib.sha256(data).hexdigest()


def file_entry(path):
    path = Path(path)
    return {"sha256": file_hash(path), "bytes": path.stat().st_size}


def git_inventory(root):
    root = Path(root)
    result = {"available": False, "modified": [], "untracked": [], "ignored": []}
    try:
        status = subprocess.check_output(
            ["git", "-C", str(root), "status", "--porcelain=v1", "-z", "--ignored"],
            stderr=subprocess.DEVNULL)
    except (OSError, subprocess.CalledProcessError):
        return result
    result["available"] = True
    for entry in status.decode().split("\0"):
        if not entry:
            continue
        code, path = entry[:2], entry[3:]
        if code == "??":
            result["untracked"].append(path)
        elif code == "!!":
            result["ignored"].append(path)
        else:
            result["modified"].append(path)
    return result


def git_tracked(root):
    try:
        return set(subprocess.check_output(["git", "-C", str(root), "ls-files"], text=True).splitlines())
    except (OSError, subprocess.CalledProcessError):
        return set()


def secret_path(path):
    name = Path(path).name
    return name in SECRET_NAMES or name.startswith(".env") or "secret" in name.casefold()


def inventory(home=DEFAULT_HOME, root=ROOT, starter=None, previous=None):
    home, root = Path(home), Path(root)
    starter = Path(starter) if starter else root.parent / "keegan-nba-sandbox"
    previous = Path(previous) if previous else Path.home() / "Documents/GitHub/NBA-Sandbox"
    db = home / DATABASE
    imports = home / IMPORTS
    state = collection_state(db) if db.is_file() else None
    recipes = sorted(p.name for p in imports.glob("*.json")) if imports.is_dir() else []
    return {
        "root": str(root),
        "home": str(home),
        "git": git_inventory(root),
        "private_inputs": {path: present(root, path) for path in PRIVATE_MARKERS},
        "external": {
            "starter": str(starter),
            "starter_present": (starter / "AGENTIFY-GUIDE.md").is_file(),
            "previous": str(previous),
            "previous_present": (previous / "NBA_PROJECT_CHARTER.md").is_file()
            and previous.resolve() != root.resolve(),
        },
        "code": {
            "cap_calculator": present(root, "tools/cap_calculator.py"),
            "what_if_cases": present(root, "what_if_app/cases.py"),
        },
        "imports": recipes,
        "necessary": necessary_files(root, home, starter, previous),
        "collection": state,
        "versions": version_digest(db) if db.is_file() else None,
        "note": "A local restore test is not an off-device backup.",
    }


def registered_resources(home):
    db = Path(home) / DATABASE
    if not db.is_file():
        return []
    with closing(open_library(db)) as conn:
        return list(conn.execute("SELECT path, treatment FROM resources ORDER BY path"))


def necessary_files(root=ROOT, home=DEFAULT_HOME, starter=None, previous=None):
    """Reviewed list of files needed beyond a committed Git tree."""
    root, home = Path(root), Path(home)
    starter = Path(starter) if starter else root.parent / "keegan-nba-sandbox"
    previous = Path(previous) if previous else Path.home() / "Documents/GitHub/NBA-Sandbox"
    tracked = git_tracked(root)
    git = git_inventory(root)
    modified = set(git["modified"])
    selected = []

    def add(kind, path, source):
        source = Path(source)
        if not source.is_file() or source.is_symlink() or secret_path(path):
            return
        selected.append({"kind": kind, "path": path, "source": str(source), **file_entry(source)})

    resources = registered_resources(home)
    treatments = {path: treatment for path, treatment in resources}
    for path, treatment in resources:
        if path.startswith("@") or secret_path(path):
            continue
        local = root / path
        if path not in tracked or path in modified:
            add("input", path, local)
    for path in CODE_DEPENDENCIES:
        add("code", path, root / path)
    if (starter / "AGENTIFY-GUIDE.md").is_file():
        kit = starter / "starter-kit"
        files = [starter / "AGENTIFY-GUIDE.md", starter / "START-HERE.md"]
        if kit.is_dir():
            files.extend(sorted(kit.rglob("*")))
        for file in files:
            if file.is_file() and not file.is_symlink():
                add("companion", "@starter/" + file.relative_to(starter).as_posix(), file)
                if kit in file.parents:
                    local = root / file.relative_to(kit)
                    if local.is_file():
                        add("input", local.relative_to(root).as_posix(), local)
    if previous.resolve() != root.resolve() and (
            (previous / "NBA_PROJECT_CHARTER.md").is_file()
            or any((previous / local).is_file() for local in PREVIOUS_FILES)):
        charter = previous / "NBA_PROJECT_CHARTER.md"
        if charter.is_file():
            add("companion", "@previous/NBA_PROJECT_CHARTER.md", charter)
        for local in PREVIOUS_FILES:
            file = previous / local
            if file.is_file() and (root / local).is_file() and file_hash(file) != file_hash(root / local):
                add("companion", "@previous/" + local, file)
    imports = home / IMPORTS
    if imports.is_dir():
        for file in sorted(imports.rglob("*")):
            if file.is_file() and not file.is_symlink():
                add("import", file.relative_to(home).as_posix(), file)
    # Keep a stable reviewed order and drop duplicate destinations.
    unique = {}
    for row in selected:
        unique[(row["kind"], row["path"])] = row
    return {
        "files": [unique[key] for key in sorted(unique)],
        "accounted_modified_excluded": sorted(
            path for path in modified if treatments.get(path) == "excluded"),
        "note": "Necessary files are inputs, code dependencies, companions and imports beyond Git.",
    }


def backup_files(destination):
    destination = Path(destination)
    files = {}
    collection = destination / DATABASE
    if collection.is_file():
        files[DATABASE] = file_entry(collection)
    imports = destination / IMPORTS
    if imports.is_dir():
        for file in sorted(imports.rglob("*")):
            if file.is_symlink():
                raise ValueError(f"Backup contains a symbolic link: {file}")
            if file.is_file():
                files[file.relative_to(destination).as_posix()] = file_entry(file)
    return files


def backup(destination, home=DEFAULT_HOME, root=ROOT):
    home, destination = Path(home), Path(destination)
    source = home / DATABASE
    if not source.is_file():
        raise ValueError(f"No collection to back up at {source}")
    if destination.exists():
        raise ValueError(f"Backup destination already exists: {destination}")
    destination.mkdir(parents=True)
    copied = destination / DATABASE
    shutil.copy2(source, copied)
    imports = home / IMPORTS
    if imports.is_dir():
        shutil.copytree(imports, destination / IMPORTS)
    state = collection_state(copied)
    versions = version_digest(copied)
    if state["integrity"] != "ok" or state["foreign_keys"] or state["fingerprint"] != state["computed_fingerprint"]:
        raise ValueError("Backup failed integrity or fingerprint check")
    files = backup_files(destination)
    manifest = {
        "created_utc": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "source_home": str(home.resolve()),
        "root": str(Path(root).resolve()),
        "collection": state,
        "versions": versions,
        "files": files,
        "imports": sorted(name[len(IMPORTS) + 1:] for name in files if name.startswith(IMPORTS + "/")),
        "note": "Local restore copy. This is not an off-device backup.",
    }
    (destination / "manifest.json").write_text(json.dumps(manifest, indent=2) + "\n")
    verify_backup(destination)
    return manifest


def verify_backup(source):
    source = Path(source)
    manifest_path = source / "manifest.json"
    archived = source / DATABASE
    if not manifest_path.is_file() or not archived.is_file():
        raise ValueError(f"Backup is missing manifest.json or {DATABASE}: {source}")
    manifest = json.loads(manifest_path.read_text())
    expected_files = manifest.get("files")
    if not expected_files:
        raise ValueError("Backup manifest is missing file hashes")
    actual = backup_files(source)
    if set(actual) != set(expected_files):
        missing = sorted(set(expected_files) - set(actual))
        extra = sorted(set(actual) - set(expected_files))
        detail = []
        if missing:
            detail.append("missing " + ", ".join(missing))
        if extra:
            detail.append("unexpected " + ", ".join(extra))
        raise ValueError("Backup files do not match the manifest: " + "; ".join(detail))
    for name, entry in expected_files.items():
        if actual[name] != {"sha256": entry["sha256"], "bytes": entry["bytes"]}:
            raise ValueError(f"Backup file changed: {name}")
    archived_state = collection_state(archived)
    archived_versions = version_digest(archived)
    expected = manifest["collection"]
    if (archived_state["sha256"] != expected["sha256"] or archived_state["records"] != expected["records"]
            or archived_versions != manifest["versions"] or archived_state["integrity"] != "ok"
            or archived_state["fingerprint"] != archived_state["computed_fingerprint"]
            or archived_state["foreign_keys"]):
        raise ValueError("Backup contents do not match the manifest or failed integrity checks")
    return manifest


def destination_entries(home):
    home = Path(home)
    if not home.exists():
        return []
    if not home.is_dir():
        raise ValueError(f"Restore destination is not a directory: {home}")
    return sorted(path.name for path in home.iterdir() if path.name != ".writer")


def expected_backup_files(manifest):
    return {name: {"sha256": entry["sha256"], "bytes": entry["bytes"]}
            for name, entry in manifest["files"].items()}


def verify_staged_restore(staging, manifest):
    actual = backup_files(staging)
    if actual != expected_backup_files(manifest):
        raise ValueError("Staged restore does not match the backup manifest")
    restored = collection_state(staging / DATABASE)
    if (restored["sha256"] != manifest["collection"]["sha256"]
            or version_digest(staging / DATABASE) != manifest["versions"]
            or restored["integrity"] != "ok" or restored["foreign_keys"]
            or restored["fingerprint"] != restored["computed_fingerprint"]):
        raise ValueError("Restored copy failed integrity comparison")
    return restored


def publish_restore(staging, home):
    home = Path(home)
    staging = Path(staging)
    if not home.exists():
        os.replace(staging, home)
        return
    hold = home.with_name(home.name + ".restore-hold")
    if hold.exists():
        raise ValueError(f"Restore hold path already exists: {hold}")
    home.rename(hold)
    try:
        os.replace(staging, home)
    except Exception:
        hold.rename(home)
        raise
    hold.rmdir()


def restore(source, home=DEFAULT_HOME, replace=False):
    source, home = Path(source), Path(home)
    manifest = verify_backup(source)
    occupied = destination_entries(home)
    if occupied:
        raise ValueError("Restore requires a new or empty destination "
                         f"({', '.join(occupied)}). The replacement flag does not "
                         "overwrite an occupied restore destination. Use "
                         "install-inputs --replace only on a disposable checkout.")
    parent = home.parent
    parent.mkdir(parents=True, exist_ok=True)
    staging = Path(tempfile.mkdtemp(prefix=f".{home.name}.restore-", dir=parent))
    published = False
    try:
        shutil.copy2(source / DATABASE, staging / DATABASE)
        imports_src = source / IMPORTS
        if imports_src.is_dir():
            shutil.copytree(imports_src, staging / IMPORTS)
        verify_staged_restore(staging, manifest)
        if occupied := destination_entries(home):
            raise ValueError("Restore destination became occupied before publish "
                             f"({', '.join(occupied)})")
        publish_restore(staging, home)
        published = True
    finally:
        if not published and staging.exists():
            shutil.rmtree(staging)
    final = collection_state(home / DATABASE)
    return {
        "path": str(home / DATABASE),
        "records": final["records"],
        "issues": final["issues"],
        "versions": version_digest(home / DATABASE)["count"],
        "revision": final["revision"],
        "fingerprint": final["fingerprint"],
        "sha256": final["sha256"],
        "note": "Restored from a local backup. This is not proof of an off-device copy.",
    }


def package_destination(kind, path, destination):
    destination = Path(destination)
    if path.startswith("@starter/"):
        return destination / COMPANIONS / "starter" / path[len("@starter/"):]
    if path.startswith("@previous/"):
        return destination / COMPANIONS / "previous" / path[len("@previous/"):]
    if kind == "import":
        return destination / path
    return destination / INPUTS / path


def package(destination, home=DEFAULT_HOME, root=ROOT, starter=None, previous=None):
    destination = Path(destination)
    if destination.exists():
        raise ValueError(f"Recovery package destination already exists: {destination}")
    home, root = Path(home), Path(root)
    backup(destination, home, root)
    reviewed = necessary_files(root, home, starter, previous)
    copied = []
    for row in reviewed["files"]:
        target = package_destination(row["kind"], row["path"], destination)
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(row["source"], target)
        copied.append({"kind": row["kind"], "path": row["path"],
                       "stored": target.relative_to(destination).as_posix(), **file_entry(target)})
        if file_hash(target) != row["sha256"]:
            raise ValueError(f"Recovery copy changed: {row['path']}")
    package_manifest = {
        "created_utc": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "collection": collection_state(destination / DATABASE),
        "versions": version_digest(destination / DATABASE),
        "files": copied,
        "accounted_modified_excluded": reviewed["accounted_modified_excluded"],
        "note": "On-device recovery package. This is not an off-device backup. "
                "Restore copies files and does not run recovered code.",
    }
    (destination / PACKAGE_MANIFEST).write_text(json.dumps(package_manifest, indent=2) + "\n")
    verify_package(destination)
    return package_manifest


def verify_package(source):
    source = Path(source)
    verify_backup(source)
    manifest_path = source / PACKAGE_MANIFEST
    if not manifest_path.is_file():
        raise ValueError(f"Recovery package is missing {PACKAGE_MANIFEST}")
    manifest = json.loads(manifest_path.read_text())
    for row in manifest["files"]:
        stored = source / row["stored"]
        if not stored.is_file() or file_hash(stored) != row["sha256"] or stored.stat().st_size != row["bytes"]:
            raise ValueError(f"Recovery package file missing or changed: {row['stored']}")
    return manifest


def install_inputs(source, root, replace=False):
    """Copy verified recovery inputs into a checkout. Does not import or run them."""
    source, root = Path(source), Path(root)
    manifest = verify_package(source)
    planned = []
    for row in manifest["files"]:
        if row["kind"] == "import":
            continue
        if row["path"].startswith("@"):
            continue
        target = root / row["path"]
        planned.append((source / row["stored"], target, row))
    conflicts = [str(target) for _, target, row in planned
                 if target.exists() and file_hash(target) != row["sha256"]]
    if conflicts and not replace:
        raise ValueError("Refusing to overwrite differing checkout files: " + ", ".join(conflicts[:8]))
    written = []
    for stored, target, row in planned:
        target.parent.mkdir(parents=True, exist_ok=True)
        if target.exists() and file_hash(target) == row["sha256"]:
            continue
        shutil.copy2(stored, target)
        if file_hash(target) != row["sha256"]:
            raise ValueError(f"Installed file failed verification: {row['path']}")
        written.append(row["path"])
    return {
        "root": str(root),
        "written": written,
        "companions": {
            "starter": str(source / COMPANIONS / "starter"),
            "previous": str(source / COMPANIONS / "previous"),
        },
        "note": "Inputs were copied and verified. Recovered code was not run.",
    }
