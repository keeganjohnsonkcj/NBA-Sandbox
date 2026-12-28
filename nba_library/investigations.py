"""Saved investigations: keep the original bytes in place and split the two sides of each ledger."""

import re

from .optional import CASE_CODE, CASES, MITCHELL as MITCHELL_FILES, SCENARIOS, skip
from .store import clean_key, digest, urls


HALI = "haliburton-never-traded"
BANE = "bane-never-traded-to-orlando"
MAXEY = "maxey-to-miami"
WISEMAN = "wiseman-to-memphis"
MITCHELL = "denver-keeps-mitchell-2017"
SUBJECTS = {
    HALI: ("tyrese-haliburton", "SAC", "IND"),
    BANE: ("desmond-bane", "MEM", "ORL"),
    MAXEY: ("tyrese-maxey", "MIA", "PHI"),
    WISEMAN: ("james-wiseman", "MEM", "IND"),
}
CATALOG = "what_if_app/cases.json"
PROTOTYPE = "app/static/trade-timeline.js"
MITCHELL_SOURCES = "data/trade-timeline/2017/sources.md"


def document(s, path, layer, status, *, title=None, entities=(), cutoff=None, author=None,
             file=None, text=None, league=None):
    if text is None:
        text = s.text(path, "Searchable document", file=file)
    title = title or next((v.lstrip("# ") for v in text.splitlines() if v.startswith("# ")), path)
    rid = s.add("document", path, title, layer, status, text, path, entities=entities,
                cutoff=cutoff, author=author, league=league, tier="whole_document",
                transform="UTF-8 text; mixed original, not a set of verified claims")
    s.cite_text(rid, text, role="document_reference")
    return rid


def split_row(line):
    return [p.strip() for p in line.strip("|").split("|")]


def plain(text):
    return re.sub(r"\[[^\]]*\]\(https?://[^)]*\)", "", text).strip(" ·")


def dated_rows(s, slug, text, path, cutoff):
    """Keep source cells at row scope, never assert an individual article verifies every clause."""
    case = s.cases[slug]
    rows = []
    headings = None
    for number, line in enumerate(text.splitlines(), 1):
        if not line.startswith("|"):
            headings = None
            continue
        cells = split_row(line)
        if cells[0] == "Date":
            headings = cells
            continue
        if not headings or cells[0].startswith("---"):
            continue
        if len(cells) != len(headings) or len(cells) not in (3, 4):
            raise ValueError(f"{path}:L{number} unexpected evidence table format")
        date, history, implication = cells[:3]
        claims = plain(history)
        refs = list(urls(line))
        key = slug.split("-")[0] + ":" + clean_key(date)
        if any(row["key"] == key for row in rows):
            key += ":" + digest(refs[0][0] if refs else claims)[:10]
        tier = "historical_account"
        if claims.startswith(("**Sourced characterization.", "**Reported context.")):
            tier = "sourced_characterization"
        elif "and context." in claims or "and sourced" in claims or "**Sourced context." in claims:
            tier = "mixed_context"
        elif claims.startswith("**Fact."):
            tier = "fact"
        rid = s.add("ledger", key, f"{date} · {claims}", "characterization" if
                    tier == "sourced_characterization" else "research", "cited" if refs else "unverified",
                    {"account": claims, "column": headings[1]}, path, f"L{number}", tier=tier,
                    period=date, cutoff=cutoff, entities=[case], transform="historical column; may group events")
        if not refs:
            s.issue("source_gap", rid, "No external citation in the dated row.")
        retrieved = cutoff if "Sources retrieved December 11, 2026" in text else None
        s.cite_text(rid, line, retrieved, role="ledger_row")
        effect = plain(implication)
        branch = s.add("branch_read", key, effect, "alternate", "interpretation", effect,
                       path, f"L{number}", entities=[case], period=date, cutoff=cutoff,
                       tier="branch_assessment", transform="branch/context column only; original tier in text")
        s.link(branch, rid, "interprets")
        rows.append(dict(key=key, id=rid, branch=branch, text=claims, date=date, refs=refs,
                         path=path, loc=f"L{number}", cutoff=cutoff, retrieved=retrieved))
    if not rows:
        raise ValueError(f"No dated evidence rows found: {path}")
    return rows


def extras(s, slug, text, path, cutoff):
    section = ""
    for number, line in enumerate(text.splitlines(), 1):
        if line.startswith("## "):
            section = line[3:]
            continue
        if not line:
            continue
        if section == "Pick and right paths" and line.startswith("| ") and not line.startswith(("| ---", "| Consideration")):
            title, body = split_row(line)
            kind, layer = "asset_path", "research"
        elif section == "Asset paths" and line.startswith("- **"):
            title, body = line.split("**")[1:3]
            kind, layer = "asset_path", "research"
        elif section in ("New cases to research", "Where the evidence stops", "Lead test") and (
                line.startswith("- **") or line.startswith("**")):
            title, body = line.split("**")[1:3]
            kind, layer = "assessment", "editorial"
        else:
            continue
        rid = s.add(kind, slug + ":" + clean_key(title), title, layer, "as_authored",
                    plain(body), path, f"L{number}", entities=[s.cases[slug]], cutoff=cutoff,
                    tier="research_synthesis" if kind == "asset_path" else "judgment")
        s.cite_text(rid, line, cutoff if "Sources retrieved December 11, 2026" in text else None)


def checklist(s, slug, text, path, cutoff):
    for number, line in enumerate(text.splitlines(), 1):
        mark = re.match(r"^- \[([ xX]|✅|✏️|❌)\] \*\*(.+?)\*\*", line)
        if mark:
            # A printed "✅ / ✏️ / ❌" prompt is not a decision. Never infer whole-case approval.
            marks = re.findall("✅|✏️|❌", line)
            status = "open" if mark[1] == " " else "marked"
            if len(marks) == 1:
                status = {"✅": "marked_keep", "✏️": "marked_edit", "❌": "marked_cut"}[marks[0]]
            s.add("review_call", slug + ":" + clean_key(mark[2]), mark[2], "editorial",
                  status, line, path, f"L{number}",
                  entities=[s.cases[slug]], cutoff=cutoff, tier="for_editor_not_verdict")


def branch_rules(s, slug, text, path, cutoff, entities):
    for number, line in enumerate(text.splitlines(), 1):
        match = re.match(r"^\*\*(Sandbox rule|Fixed record|Held fixed|How a downstream claim passes)\.\*\* (.+)", line)
        if not match:
            continue
        tier = {"Sandbox rule": "premise", "How a downstream claim passes": "evidence_test"}.get(
            match[1], "branch_bounds")
        rid = s.add("branch", slug + ":" + tier, match[1], "alternate", "scenario_only",
                    match[2], path, f"L{number}", tier=tier, entities=entities, cutoff=cutoff)
        s.cite_text(rid, line, role="context_only")
        s.link(rid, "case:" + slug, "branch_assumption")


def cap_questions(s, slug, text, path, cutoff):
    section = None
    for number, line in enumerate(text.splitlines(), 1):
        if not line.startswith("|"):
            section = None
            continue
        cells = split_row(line)
        if cells[0] in ("Date", "Season"):
            section = cells
            continue
        if not section or cells[0].startswith("---"):
            continue
        when = cells[0].replace("–", "-")
        if section[1] == "Team":
            team = cells[1]
            for kind in ("payroll", "room"):
                rid = f"{kind}:{team}:{when}"
                if s.db.execute("SELECT 1 FROM records WHERE id=?", (rid,)).fetchone():
                    s.mention(rid, [s.cases[slug]], "appendix_reference")
            continue
        if "needed" not in section[-1].lower() and "resolve" not in section[-1] and "needs" not in section[-1]:
            continue
        rid = s.add("cap_question", slug + ":" + clean_key(when), cells[-1], "unknown", "open",
                    dict(zip(section, cells)), path, f"L{number}", period=cells[0], cutoff=cutoff,
                    entities=[s.cases[slug]], tier="alternate_inputs")
        s.issue("missing_input", rid, plain(cells[-1]))
        s.cite_text(rid, line, role="context_only")


def saved_cases(s):
    if skip(s, "Saved what-if cases", CASE_CODE + (CASES, SCENARIOS)):
        return None
    from what_if_app.cases import Catalog

    s.register(CATALOG, "Saved case presentations and approval digests")
    catalog = Catalog(s.root / CATALOG, s.root / "scenarios")
    for i, (slug, card) in enumerate(catalog.records.items()):
        try:
            data = catalog.load(slug)
        except (FileNotFoundError, OSError, ValueError) as error:
            s.issue("missing_resource", None, f"Saved case {slug} not loaded: {error}")
            continue
        docs = data["documents"]
        cutoff = "2026-12-11" if "December 11, 2026" in docs["research"] else None
        status = data["status"]
        case = s.cases[slug] = s.entity("case", slug, card["short_question"])
        entities = [case]
        if slug in SUBJECTS:
            pid, a, b = SUBJECTS[slug]
            entities += [s.player(pid), s.team(a), s.team(b)]
        for alias in card["aliases"]:
            s.alias(case, "question", alias)
        question = data["question"]
        if question.casefold() == "question":
            question = next((line for line in docs["question"].splitlines()[1:] if line.strip()), card["short_question"])
        s.add("case", slug, question, "research", status, dict(card, digest=data["digest"]),
              CATALOG, f"/{i}", tier="investigation", entities=entities, cutoff=cutoff,
              transform="what_if_app.cases.Catalog digest of presentation and six files")
        for name, text in docs.items():
            path = f"scenarios/{slug}/{name}.md"
            s.register(path, "Saved investigation, unmodified")
            layer = {"review": "editorial", "dossier": "editorial", "branch-rule": "alternate"}.get(name, "research")
            rid = document(s, path, layer, status, title=f"{card['short_question']} · {name}",
                           entities=entities, cutoff=cutoff, text=text, league="NBA")
            s.link(rid, "case:" + slug, name)
            if name == "review":
                checklist(s, slug, text, path, cutoff)
            elif name == "branch-rule":
                branch_rules(s, slug, text, path, cutoff, entities)
            elif name == "research" and slug in SUBJECTS:
                extras(s, slug, text, path, cutoff)
        if slug not in SUBJECTS:
            s.issue("adapter", "case:" + slug, "Documents only; new ledger format requires review.")
    return catalog


def extract(s, catalog):
    result = {}
    if catalog is None:
        return result
    for slug in SUBJECTS:
        if slug not in s.cases:
            continue
        data = catalog.load(slug)["documents"]
        cutoff = "2026-12-11" if "December 11, 2026" in data["research"] else None
        base = f"scenarios/{slug}/"
        result[slug] = dated_rows(s, slug, data["research"], base + "research.md", cutoff)
        cap_questions(s, slug, data["cap"], base + "cap.md", cutoff)
    return result


def prototype(s):
    if skip(s, "Private Mitchell prototype", MITCHELL_FILES):
        return None
    case = s.cases[MITCHELL] = s.entity("case", MITCHELL, "Denver keeps Mitchell’s rights")
    entities = [case, s.team("DEN"), s.team("UTA"), s.player("donovan-mitchell")]
    text = s.text(PROTOTYPE, "Private Trade Timeline; selected labeled passages only")
    notes = s.text(MITCHELL_SOURCES, "Private Trade Timeline evidence")
    document(s, MITCHELL_SOURCES, "research", "private_prototype", entities=entities, text=notes)
    title = re.search(r'<h2 id="tradeQuestion">([^<]+)</h2>', text)[1]
    s.add("case", MITCHELL, title, "research", "private_prototype", {"question": title}, PROTOTYPE,
          "#tradeQuestion", entities=entities, tier="investigation")
    for number, line in enumerate(text.splitlines(), 1):
        match = re.search(r'<span class="label-(fact|rule|unknown)">([^<]+)</span> ([^<]+)', line)
        if not match:
            continue
        layer = {"fact": "research", "rule": "alternate", "unknown": "unknown"}[match[1]]
        rid = s.add("lens", MITCHELL + ":" + digest(match[3])[:12], match[3], layer, "private_prototype",
                    match[3], PROTOTYPE, f"L{number}", tier=match[2], entities=entities)
        s.link(rid, "document:" + MITCHELL_SOURCES, "case_background")
    return notes
