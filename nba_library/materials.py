"""Explicit discovery boundary. Nothing scans the rest of the user's machine at import time."""

import ast
import re
from datetime import date

from .investigations import BANE, HALI, MAXEY, WISEMAN, document
from .judgment import CAL
from .optional import EXCERPTS, present
from .routes import asset_id, route, transfers
from .store import file_hash, parse_json, urls

ROOTS = ("data", "knowledge", "charter", "standards", "taste", "scenarios", "evals", "what_if_app",
         "app", "logic", "docs", "design", "prompts", "tools", ".claude", "dist")
EXTENSIONS = {".md", ".json", ".jsonl", ".csv", ".sqlite", ".sqlite3", ".db", ".parquet",
              ".xlsx", ".xls", ".gz", ".zip", ".py", ".js", ".html", ".css", ".txt", ".tsv"}


def classification(path):
    if path.startswith(("scenarios/_template/", "data/generated/")):
        return None
    if path.startswith("evals/skeptic/"):
        return "editorial", "challenge_or_answer_key"
    if path.startswith("evals/golden/"):
        return "editorial", "frozen_reference"
    if path.startswith("prompts/"):
        return "guidance", "unused_prompt"
    if path.startswith(("docs/reports/", CAL)):
        return "editorial", "project_review"
    if path == "taste/feedback-log.md":
        return "editorial", "feedback_log_not_verdict"
    if path in ("docs/HINGE_BOARD_V0_RESEARCH_DOSSIER.md", "scenarios/README.md"):
        return "research", "research_notes"
    return "guidance", "project_documentation"


def exclusion(path):
    if path.startswith(("dist/", "app/export/")) or path.endswith(".zip"):
        return "Release artifact or build tooling, not independent evidence"
    if path.startswith("data/generated/"):
        return "Generated cache, report or audit; no additional historical evidence"
    if path.startswith(("tools/team_intelligence_corpus/", "tools/author_team_intelligence")):
        return "Authoring code for the included franchise JSON"
    if path.startswith("tools/collectors/"):
        return "Optional collection example; no archived result and not executed"
    if "_template" in path or "-template." in path:
        return "Example or template without observations"
    if path.endswith((".css", ".html", ".py", ".js", ".txt")):
        return "Implementation, interface or test; not a basketball source"
    if path.startswith("logic/examples/"):
        return "Example input, not a recorded event"
    return "No reviewed adapter; not interpreted"


def project(s):
    source_audit(s)
    path = "logic/redraft2020/assumptions.py"
    # Read the literal manifesto without importing the report generator.
    tree = ast.parse(s.text(path, "Model assumptions, not historical rules"))
    items = next(n for n in ast.walk(tree) if isinstance(n, ast.AnnAssign)
                 and getattr(n.target, "id", None) == "items")
    for node in items.value.elts:
        item = ast.literal_eval(node)
        s.add("assumption", item["id"], item["statement"], "model", "Redraft_only", item, path,
              f"L{node.lineno}", author="Redraft Lab", tier="assumption")
    paths = [s.root / f for f in ("README.md", "CLAUDE.md", "NBA_PROJECT_CHARTER.md",
                                   "redraft-lab-2020-demo.zip")]
    for directory in ROOTS:
        paths.extend((s.root / directory).rglob("*"))
    for file in sorted(paths):
        path = file.relative_to(s.root).as_posix()
        if (path in s.files or file.suffix.lower() not in EXTENSIONS or
                file.is_symlink() or not file.is_file()):
            continue
        layer = classification(path) if file.suffix == ".md" else None
        if layer:
            document(s, path, *layer)
        else:
            reason = exclusion(path)
            s.register(path, reason, treatment="excluded")
            if reason.startswith("No reviewed"):
                s.issue("adapter", None, path + ": " + reason)
    if all(present(s.root, path) for path in EXCERPTS):
        earlier_examples(s)
    else:
        s.issue("missing_resource", None, "Corrected historical excerpts not present: " + ", ".join(EXCERPTS))


def source_audit(s):
    """A historical check and URL change log, not another set of corroborating sources."""
    path = "data/generated/redraft2020/team-intelligence-source-audit.json"
    if not (s.root / path).is_file():
        s.issue("missing_resource", None, "Missing Team Intelligence URL audit.")
        return
    audit = s.json(path, "URL inspection history only", treatment="reference")
    checked = audit["verified_date"]
    cutoff = s.db.execute("SELECT max(evidence_cutoff) FROM records WHERE kind='case'").fetchone()[0]
    checker = "logic/redraft2020/team_intelligence.py"
    rule = s.text(checker, "Existing audit freshness rule only", treatment="reference")
    match = re.search(r"^SOURCE_AUDIT_MAX_AGE_DAYS\s*=\s*(\d+)", rule, re.M)
    rid = s.add("verification", "url-audit", "Team Intelligence URL audit and replaced URLs",
                "verification", "historical_snapshot", {k: v for k, v in audit.items() if k != "sources"},
                path, period=checked, tier="URL_check_not_claim_verification")
    s.origin(rid, checker, "SOURCE_AUDIT_MAX_AGE_DAYS", "policy only; no URL fetched")
    if match and cutoff and (date.fromisoformat(cutoff) - date.fromisoformat(checked)).days > int(match[1]):
        s.issue("freshness", rid, f"URL audit {checked} exceeded its {match[1]}-day window by the "
                f"latest case cutoff ({cutoff}). No external sources refreshed.")


def earlier_examples(s):
    """Selected actual legs in the corrected excerpts only. Never infer titles or cap effects."""
    gasol = "evals/golden/pau-gasol-excerpt.md"
    harden = "evals/golden/harden-adams-excerpt.md"
    for path, key, title, date, anchor, labels, legs in [
        (gasol, "gasol-2008", "Pau Gasol and Marc Gasol’s rights", "2008", "Marc Gasol’s rights",
         ["Memphis transaction guide", "Philadelphia on McKie"],
         [("MEM", "LAL", "pau-gasol"), ("LAL", "MEM", "rights:marc-gasol"),
          ("LAL", "MEM", "pick:Gasol-package-2008-first", "Top-three protected")]),
        (gasol, "arthur-2008", "Greene / Arthur rights", "2008", "Donté Greene",
         ["Arthur rights", "Contemporaneous AP draft record"],
         [("MEM", "HOU", "rights:donte-greene"), ("MEM", "HOU", "pick:MEM-2009-second"),
          ("HOU", "MEM", "rights:darrell-arthur")]),
        (harden, "harden-2012", "Harden to Houston; protected first to Oklahoma City", "October 2012",
         "protected Toronto first", ["Rockets 2012 announcement", "Pick provenance"],
         [("OKC", "HOU", "james-harden"), ("HOU", "OKC", "pick:TOR-2013-first", "Protected")]),
        (harden, "holiday-2020", "Steven Adams leg of completed four-team Holiday deal", "November 2020",
         "supplied Adams to New Orleans", ["Official 2020 trade", "AP draft results"],
         [("OKC", "NOP", "steven-adams")]),
    ]:
        lines = s.files[path].read_text().splitlines()
        matches = [(n, line) for n, line in enumerate(lines, 1) if anchor in line]
        if len(matches) != 1:
            raise ValueError(f"Review changed evidence: {path} / {key}")
        n, line = matches[0]
        cited = {label: url for url, label in urls(line)}
        rid = s.add("transaction", key, title, "history", "cited_excerpt", {"scope": "selected actual legs"},
                    path, f"L{n}", period=date, tier="recorded_exchange",
                    transform="historical transfers only, from corrected evaluation excerpt")
        for label in labels:
            s.cite(rid, cited[label], label, role="excerpt_reference")
        s.link(rid, "document:" + path, "corrected_excerpt")
        transfers(s, rid, legs)
    s.mention("transaction:holiday-2020", [s.team("MIL"), s.player("jrue-holiday")], "package_context")
    for later, pick in [("arthur-2008", "pick:Gasol-package-2008-first"), ("holiday-2020", "pick:TOR-2013-first")]:
        s.mention("transaction:" + later, [asset_id(s, pick)], "earlier_pick_route")
    route(s, "gasol-2008", "arthur-2008", "pick:Gasol-package-2008-first", "conditional_hard_dependency",
          "The actual No. 28 yielded Greene’s rights. No alternate pick order is assumed.", "document:" + gasol)
    route(s, "harden-2012", "holiday-2020", "pick:TOR-2013-first", "conditional_hard_dependency",
          "That pick conveyed at No. 12 and became Adams. Only the actual Adams route is at issue.",
          "document:" + harden)


def companions(s, starter, previous):
    if (starter / "AGENTIFY-GUIDE.md").is_file():
        kit = starter / "starter-kit"
        for file in [starter / "AGENTIFY-GUIDE.md", starter / "START-HERE.md", *sorted(kit.rglob("*.md"))]:
            if not file.is_file() or file.is_symlink():
                continue
            path = "@starter/" + file.relative_to(starter).as_posix()
            local = file.relative_to(kit).as_posix() if kit in file.parents else None
            if local and local in s.files and file_hash(file) == file_hash(s.files[local]):
                s.register(path, "Identical starter document: " + local, file=file, treatment="reference")
                if s.db.execute("SELECT 1 FROM records WHERE id=?", ("document:" + local,)).fetchone():
                    s.origin("document:" + local, path, "", "identical starter text")
                continue
            document(s, path, "guidance", "original_proposal_not_policy", file=file,
                     author="Kylor guide / starter kit")
    else:
        s.issue("missing_resource", None, "Kylor guide and starter kit not present at configured path.")
    comparison = [CAL + "/pairwise-preferences-v1.json", "data/players/2020/editorial-event-chains.json",
                  "data/sources/verification-notes.json", "data/pack-meta.json", "design/product-voice.md"]
    if previous.resolve() == s.root.resolve() or not (
            (previous / "NBA_PROJECT_CHARTER.md").is_file()
            or any((previous / local).is_file() for local in comparison)):
        s.issue("missing_resource", None, "Earlier checkout not available separately.")
        return
    # Only differing interpretation, registry and policy inputs; never a second live pack.
    for local in comparison:
        file = previous / local
        local_file = s.root / local
        if not local_file.is_file():
            s.issue("missing_resource", None, "Local comparison file not present: " + local)
            continue
        if not file.is_file() or file.is_symlink() or file_hash(file) == file_hash(local_file):
            continue
        path = "@previous/" + local
        if file.suffix == ".md":
            document(s, path, "archive", "previous_copy", file=file)
        else:
            obj = parse_json(s.text(path, "Earlier checkout; comparison only", file=file))
            rid = s.add("prior", local, "Earlier checkout · " + local, "archive", "previous_copy",
                        obj, path, tier="superseded_input")
            for pref in obj.get("preferences", []):
                s.link(rid, "preference:" + pref["preference_id"], "earlier_rule_not_current")


def conflicts(s):
    # These are reported differences in the existing documents, not new source adjudications.
    for key, path, anchor, topic, category, related, people in [
        ("apron-2022", f"scenarios/{HALI}/cap.md", "**Source choices.", "2022–23 apron sources disagree",
         "conflict", "threshold:2022-23", []),
        ("pick-year", f"scenarios/{HALI}/research.md", "Second-round pick source check",
         "2023 second vs 2027 biography entry", "conflict", "transaction:haliburton-sabonis-2022",
         ["tyrese-haliburton", "domantas-sabonis"]),
        ("trade-basis", "knowledge/README.md", "Hield’s bonus breakdown",
         "Sabonis cap-hit bases and Hield incentives differ by source", "basis",
         "transaction:haliburton-sabonis-2022", ["domantas-sabonis", "buddy-hield"]),
        ("bane-date", f"scenarios/{BANE}/research.md", "The Magic’s announcement dates",
         "Bane: June 15 announcement vs later descriptions", "conflict", "transaction:bane-2025",
         ["desmond-bane"]),
        ("wiseman-date", f"scenarios/{WISEMAN}/cap.md", "contract tracker lists July 4",
         "Wiseman: July 5 register vs July 4 tracker", "conflict", "transaction:wiseman-indiana-2024",
         ["james-wiseman"]),
    ]:
        if not present(s.root, path):
            continue
        if not s.db.execute("SELECT 1 FROM records WHERE id=?", (related,)).fetchone():
            continue
        text = s.files[path].read_text() if path in s.files else s.text(path, "Source-difference note")
        for n, line in enumerate(text.splitlines(), 1):
            if anchor in line:
                rid = s.add("difference", key, topic, "verification", "reported_difference", line,
                            path, f"L{n}", entities=[s.player(p) for p in people], tier=category)
                s.cite_text(rid, line, role="competing_accounts")
                s.link(rid, related, "qualification")
                s.issue(category, rid, topic)
                break
        else:
            s.issue("adapter", related, "Revisit changed source-difference note: " + path)
    # A timeline anchor is not necessarily the effective transaction date.
    ledger = "ledger:maxey:january-december-2026"
    found = s.db.execute("SELECT title FROM records WHERE id=?", (ledger,)).fetchone()
    if not found or MAXEY not in s.cases:
        return
    text = found[0]
    for key, name, pattern in (("phi-jaylen-brown-2026", "Jaylen Brown", r"Jaylen Brown on July (\d+)"),
                               ("phi-lebron-2026", "LeBron James", r"LeBron James July (\d+)")):
        rid = "timeline:" + key
        row = s.db.execute("SELECT period FROM records WHERE id=?", (rid,)).fetchone()
        if not row:
            continue
        when = row[0]
        match = re.search(pattern, text)
        if match and (reported := f"2026-07-{int(match[1]):02}") != when:
            s.link(rid, ledger, "different_date")
            s.issue("conflict", rid, f"{name}: {when} in Team Intelligence vs {reported} in Maxey ledger; verify dates.")
            s.db.execute("UPDATE records SET status='conflicting_dates' WHERE id=?", (rid,))
            s.mention(rid, [s.cases[MAXEY]], "discrepancy")


def connect(s):
    """Conservative navigation aids, not inferred roster memberships or cause/effect."""
    s.db.execute("""
        INSERT OR IGNORE INTO links
        SELECT o.record, r.id, 'field_policy_only' FROM origins o JOIN records r
        ON r.id='verification:' || o.path WHERE r.kind='verification' AND r.id<>o.record
    """)
    s.db.execute("""
        INSERT OR IGNORE INTO links
        SELECT record, 'verification:data/teams/intelligence/', 'field_policy_only'
        FROM origins WHERE path LIKE 'data/teams/intelligence/teams/%'
    """)
    def linked(left, right, relation):
        if all(s.db.execute("SELECT 1 FROM records WHERE id=?", (key,)).fetchone() for key in (left, right)):
            s.link(left, right, relation)
        else:
            s.issue("missing_resource", None, f"Link skipped; missing {left} or {right}.")

    if s.db.execute("SELECT 1 FROM records WHERE id=?", ("pick:NBA:2020:14",)).fetchone():
        linked("pick:NBA:2020:14", "document:data/reality/2020/sources.md", "conveyance_review")
    linked("verification:data/drafts/2020/picks.json", "document:data/drafts/README.md", "status_disagreement")
    linked("verification:data/drafts/2020/picks.json", "document:data/drafts/2020/meta.md", "slot_review")
    # A trade title rarely names every asset. Make its recorded legs searchable too.
    for (txn,) in s.db.execute("SELECT id FROM records WHERE kind='transaction'"):
        names = [r[0] for r in s.db.execute("""
            SELECT DISTINCT name FROM mentions JOIN entities ON id=entity
            WHERE record=? AND kind IN ('player','asset','franchise') ORDER BY name
        """, (txn,))]
        s.db.execute("UPDATE search_index SET body=body || ? WHERE record=?",
                     ("\nNamed elements: " + " · ".join(names), txn))
    aliases = {
        "tyrese-haliburton": ["Haliburton", "Hali"], "anthony-edwards": ["Anthony Edwards", "Ant", "Edwards"],
        "tyrese-maxey": ["Maxey"], "desmond-bane": ["Bane"], "james-wiseman": ["Wiseman"],
        "stephen-curry": ["Steph Curry"], "donovan-mitchell": ["Donovan Mitchell"],
        "domantas-sabonis": ["Sabonis"], "buddy-hield": ["Hield"], "kevin-huerter": ["Huerter"],
        "deaaron-fox": ["De'Aaron Fox"], "pascal-siakam": ["Siakam"], "jaylen-brown": ["Jaylen Brown"],
        "lebron-james": ["LeBron"], "justin-holiday": ["Justin Holiday"],
        "precious-achiuwa": ["Achiuwa"], "jay-huff": ["Jay Huff"], "kyle-lowry": ["Lowry"],
    }
    for pid, forms in aliases.items():
        player = s.player(pid)
        for name in forms:
            s.alias(player, "project_search", name)
        # Full text hits are lookups only, and never resolve an external source identity.
        query = " OR ".join('"' + name + '"' for name in [s.names[player], *forms])
        for (rid,) in s.db.execute("""
            SELECT r.id FROM records r JOIN search_index f ON r.id=f.record
            WHERE search_index MATCH ? AND r.kind IN
              ('ledger','branch_read','assessment','asset_path','review_call','cap_need','cap_question',
               'response','annotation','proposal','evaluation','human_context','team_model','document')
              AND r.layer NOT IN ('archive','guidance')
        """, (query,)):
            s.mention(rid, [player], "text_mention_only")
    for rid, num in [("haliburton:nov-18-2020", 12), ("maxey:october-november-2020", 20),
                     ("maxey:october-november-2020", 21), ("wiseman:nov-18-2020", 2)]:
        ledger, pick = "ledger:" + rid, f"pick:NBA:2020:{num}"
        if all(s.db.execute("SELECT 1 FROM records WHERE id=?", (key,)).fetchone() for key in (ledger, pick)):
            s.link(ledger, pick, "selection_reference")
    for key, anchor in (("huerter-2022", "2022-07-06"), ("fox-lavine-2025", "2025-02-03"),
                        ("hield-phi-2024", "2024-02-08")):
        txn = "transaction:" + key
        if not s.db.execute("SELECT 1 FROM records WHERE id=?", (txn,)).fetchone():
            continue
        for (rid,) in s.db.execute("SELECT id FROM records WHERE kind='cap_need' AND period=?", (anchor,)):
            s.link(rid, txn, "dated_financial_requirements")
