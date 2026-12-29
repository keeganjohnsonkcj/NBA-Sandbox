# Private recovery

The live collection is `nba_library/local/collection.sqlite3`. Git does not store it. A clean Git checkout can rebuild a partial public index. That Git snapshot is not a complete recovery. Restoring private work needs the private package as well: the collection backup, import recipes, and the inputs that live outside Git.

A restore test or recovery package on this computer is not an off-device backup. Keep a second copy of the private package somewhere else if the history matters.

## Inventory

```sh
python3 -B -m nba_library inventory
```

This lists modified, untracked, and ignored Git paths when Git is available, whether the private packs and external starter/previous checkouts are present, import recipes, and the collection’s record, flag, revision, fingerprint, and version counts.

## Backup

```sh
python3 -B -m nba_library --home nba_library/local backup --out /path/outside/this/repo/nba-library-backup
```

The destination must not already exist. The command copies the collection and any `imports/` recipes, then writes `manifest.json` with hashes for every backed-up file, counts, and the version digest. It checks SQLite integrity before finishing.

Keep the backup directory outside Git. `nba_library/local/` is gitignored, but a copy that lives only next to the working tree can still be lost with the machine.

## Restore

Restore copies a verified backup into a nonexistent path or an actual empty directory. It rejects every existing entry, including a leftover `.writer` lock, and rejects a destination symlink, including a dangling link, even when the old `--replace` flag is supplied. It stages and verifies the complete database and import tree, then publishes that tree with one directory rename. A failed restore leaves the previous destination untouched.

```sh
python3 -B -m nba_library --home /path/to/empty-home restore --from /path/outside/this/repo/nba-library-backup
```

`install-inputs --replace` is a separate operation. Use it only to copy recovered files into a disposable checkout. It does not restore the database.

## Recover from a package

A recovery package is a local directory outside Git. It holds the collection backup plus a file-by-file copy of the inputs needed beyond Git: modified tracked inputs, untracked code and sources, companion files, and registered imports. This package currently records 186 manifest entries for 182 distinct paths. Four code files appear twice because they are both registered inputs and code dependencies.

Git alone is partial. The private package needs a separate off-device copy. A package that stays on this computer can still be lost with the machine.

Copy the verified package to a new location, then recover into an empty library home and a separate fresh Git checkout:

```sh
PACKAGE=/path/to/moved-recovery-package
LIBRARY_HOME=/path/to/empty-library-home
CHECKOUT=/path/to/fresh-git-snapshot

python3 -B -m nba_library verify-package --from "$PACKAGE"
python3 -B -m nba_library --home "$LIBRARY_HOME" restore --from "$PACKAGE"
python3 -B -m nba_library install-inputs --from "$PACKAGE" --root "$CHECKOUT" --replace
cd "$CHECKOUT"
python3 -B -m nba_library --home "$LIBRARY_HOME" build --starter "$PACKAGE/companions/starter" --previous "$PACKAGE/companions/previous"
```

`verify-package` checks the package without restoring it. Restore writes only the collection and import recipes into the empty library home. `install-inputs --replace` copies the recovered checkout files into the fresh snapshot. It does not run recovered code. Companion files stay in the package and are read through `--starter` and `--previous`.

If the inputs are unchanged, the rebuild is a no-op and the restored versions remain. A cold rebuild from the same files can match the active fingerprint and still have no version history. The fingerprint does not include `versions`.

To write a new package from the live collection:

```sh
python3 -B -m nba_library --home nba_library/local package --out /path/outside/this/repo/nba-library-recovery
```

## What restore preserves

- Active records and flags
- Revision number
- Prior record versions
- Import recipes copied with the backup

Restore does not recreate missing private source files. Those still have to be copied back separately. Without them, a later rebuild can refuse to replace the restored index if coverage would drop.
