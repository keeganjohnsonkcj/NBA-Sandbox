"""Offline command-line front end. No model, network or application server."""

import argparse
import json
import sqlite3
import sys
from contextlib import closing
from pathlib import Path

from . import queries
from .build import DATABASE, DEFAULT_HOME, build, open_library
from .recover import backup, install_inputs, inventory, package, restore, verify_package


def parser():
    p = argparse.ArgumentParser(prog="python3 -m nba_library", description=__doc__)
    p.add_argument("--home", type=Path, default=DEFAULT_HOME, help="Private index and imports directory")
    actions = p.add_subparsers(dest="action", required=True)

    def action(name, description):
        sub = actions.add_parser(name, help=description, description=description)
        sub.add_argument("--json", action="store_true", help="Print machine-readable results")
        return sub

    b = action("build", "Build or refresh from current inputs; unchanged builds are no-ops")
    b.add_argument("--starter", type=Path, help="Root containing AGENTIFY-GUIDE.md and starter-kit")
    b.add_argument("--previous", type=Path, help="Earlier NBA Sandbox checkout")
    b.add_argument("--allow-removals", action="store_true", help="Confirm missing optional sources or replaced stats files")
    cov = action("coverage", "Show counts, source coverage and missing domains")
    cov.add_argument("section", choices=("summary", "franchises", "seasons", "decades", "by_kind",
                     "by_layer", "flags", "review"), default="summary", nargs="?")
    for name, description in (("about", "Resolve a player, team, case, staff member, asset or schedule"),
                              ("search", "Search all words in titles and text, or filter by layer and time")):
        q = action(name, description)
        if name == "about":
            q.add_argument("entity", help="Use full ID if ambiguous")
        else:
            q.add_argument("text", default="", nargs="?")
            q.add_argument("--entity")
        q.add_argument("--source", help="Registry ID or exact URL (includes same-URL references)")
        for field in ("layer", "kind", "status", "league", "season", "period"):
            q.add_argument("--" + field, help="Exact filter" if field != "period" else "Period or season contains")
        q.add_argument("--limit", type=int, default=15)
        q.add_argument("--offset", type=int, default=0)
    action("show", "Show the full record, provenance, linked inputs and qualifications").add_argument("id")
    action("trace", "Inspect recorded routes from a transaction").add_argument("id")
    action("history", "Prior indexed versions of a changed record").add_argument("id")
    g = action("gaps", "List qualification, conflict and coverage flags")
    g.add_argument("category", nargs="?")
    g.add_argument("--entity")
    r = action("resources", "Input register including exclusions and file hashes")
    r.add_argument("treatment", choices=("included", "reference", "excluded"), nargs="?")
    action("inventory", "List Git, private, external and collection state")
    bkp = action("backup", "Copy the private collection and import recipes to a new directory")
    bkp.add_argument("--out", type=Path, required=True, help="New backup directory; must not already exist")
    rst = action("restore", "Restore a backup into the private home after integrity checks")
    rst.add_argument("--from", dest="source", type=Path, required=True, help="Backup directory")
    rst.add_argument("--replace", action="store_true",
                     help="Accepted for older commands; restore still requires a new or empty destination")
    pkg = action("package", "Write a verified local recovery package outside Git")
    pkg.add_argument("--out", type=Path, required=True, help="New package directory; must not already exist")
    pkg.add_argument("--starter", type=Path, help="Root containing AGENTIFY-GUIDE.md and starter-kit")
    pkg.add_argument("--previous", type=Path, help="Earlier NBA Sandbox checkout")
    ver = action("verify-package", "Check a recovery package without restoring it")
    ver.add_argument("--from", dest="source", type=Path, required=True, help="Recovery package directory")
    inst = action("install-inputs", "Copy verified recovery inputs into a checkout without running them")
    inst.add_argument("--from", dest="source", type=Path, required=True, help="Recovery package directory")
    inst.add_argument("--root", type=Path, required=True, help="Checkout that should receive the copied inputs")
    inst.add_argument("--replace", action="store_true", help="Overwrite differing checkout files after confirmation")
    return p


def run(opts):
    args = vars(opts).copy()
    home, action = args.pop("home"), args.pop("action")
    args.pop("json")
    if action == "build":
        return build(home, **args)
    if action == "inventory":
        return inventory(home)
    if action == "backup":
        return backup(opts.out, home)
    if action == "restore":
        return restore(opts.source, home, opts.replace)
    if action == "package":
        return package(opts.out, home, starter=opts.starter, previous=opts.previous)
    if action == "verify-package":
        manifest = verify_package(opts.source)
        return {"files": len(manifest["files"]), "records": manifest["collection"]["records"],
                "versions": manifest["versions"]["count"], "note": manifest["note"]}
    if action == "install-inputs":
        return install_inputs(opts.source, opts.root, opts.replace)
    with closing(open_library(home / DATABASE)) as db:
        if action in ("about", "search"):
            if opts.limit < 1 or opts.offset < 0:
                raise ValueError("Use a positive limit and nonnegative offset")
            return queries.search(db, **args)
        if action == "show":
            return queries.show(db, opts.id)
        if action == "trace":
            return queries.trace(db, opts.id)
        if action == "history":
            return queries.versions(db, opts.id)
        if action == "gaps":
            return queries.gaps(db, opts.category, opts.entity)
        if action == "resources":
            return queries.rows(db, """SELECT path,sha256,bytes,treatment,description FROM resources
                                WHERE (? IS NULL OR treatment=?) ORDER BY path""", (opts.treatment, opts.treatment))
        result = queries.coverage(db)
        return result if opts.section == "summary" else result[opts.section]


def pretty(obj):
    return json.dumps(obj, ensure_ascii=False, indent=2)


def pairs(obj):
    return "  ".join(f"{k}={v}" for k, v in obj.items() if v is not None)


def short(value, size=140):
    line = " ".join(value.split())
    return line if len(line) <= size else line[:size-1] + "…"


def print_record(row):
    print(f"{row['id']}  [{row['layer']} / {row['tier']} / {row['status']}]")
    print(row["title"])
    print(pairs({k: row[k] for k in ("league", "season", "period", "perspective", "evidence_cutoff", "attribution")}))
    for case in row["investigations"]:
        print(f"  {case['id']} · {case['status']}")
    if row["payload"] != row["title"]:
        print(row["payload"] if isinstance(row["payload"], str) else pretty(row["payload"]))
    for leg in row.get("movements", ()):
        print(f"  {leg['sender']} → {leg['recipient']}  {leg['asset']}  {leg['terms']}")
    for org in row["origins"]:
        print(f"  {org['path']}#{org['locator']} · {org['transform']}")
    for src in row["citations"]:
        meta = src["metadata"]
        label = src["label"] or meta.get("name") or meta.get("host") or src["source"]
        date = src["retrieved"] or meta.get("accessed_date") or "unknown"
        publication = f" · published {meta['publication_date']}" if meta.get("publication_date") else ""
        print(f"  {src['role']} · {label}{publication} · accessed {date}: {src['url'] or src['source']}")
    for link in row["links"]:
        if link["record"] == row["id"]:
            print(f"  → {link['relation']}: {link['related']}")
        else:
            print(f"  ← {link['record']} ({link['relation']})")
    for flag in row["issues"]:
        print(f"  ! {flag['category']}: {flag['detail']}")


def render(opts, data):
    if opts.json:
        print(pretty(data))
    elif opts.action in ("about", "search"):
        if data["identity"]:
            print(data["identity"]["name"], "·", data["identity"]["id"])
        print(f"{data['total']} matching records  {pairs(data['by_kind'])}")
        for row in data["records"]:
            roles = row.get("roles", [])
            role = f" · {roles[0]}" if roles in (["text_mention_only"], ["prompt_board_not_endorsement"]) else ""
            print(f"{row['id']}  [{row['layer']} / {row['status']}{role}]  {short(row['title'])}")
            if row["excerpt"]:
                print("  " + short(row["excerpt"], 200))
        if opts.offset + opts.limit < data["total"]:
            print(f"More: --offset {opts.offset + opts.limit}  ·  Details: show RECORD_ID")
    elif opts.action == "show":
        print_record(data)
    elif opts.action == "trace":
        print(data["scope"])
        print(data["start"]["title"])
        for edge in data["downstream"]:
            print(f"{edge['earlier']} → {edge['later']}  [{edge['relation']} · {edge['asset']}]")
            print(f"  {edge['explanation']}  See {edge['evidence']}")
        if not data["downstream"]:
            print("No further indexed routes. Inspect show for incoming links and sources.")
    elif opts.action == "coverage" and opts.section == "summary":
        print(data["scope"])
        for k, v in data["counts"].items():
            print(f"{k}: {v}")
        print("Record classes:", pairs(data["by_kind"]))
        print("Flags:", pairs(data["flags"]))
        for season in data["seasons"]:
            print(pairs(season))
        print("See also: coverage franchises · coverage decades · coverage review · gaps conflict")
    elif opts.action == "history" or opts.action == "coverage" and opts.section == "decades":
        print(pretty(data))
    elif isinstance(data, list):
        for item in data:
            print(pairs(item))
        if not data:
            print("No matches.")
    else:
        for k, v in data.items():
            print(f"{k}: {v}")


def main(argv=None):
    opts = parser().parse_args(argv)
    try:
        render(opts, run(opts))
    except (ValueError, KeyError, OSError, TypeError, sqlite3.Error) as error:
        print(f"nba_library: {error}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
