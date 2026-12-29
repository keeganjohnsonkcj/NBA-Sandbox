"""Read-only inspection. Counts deliberately distinguish inputs, claims and actual measurements."""

import json
import re

from .store import clean_key


def rows(db, sql, args=()):
    return [dict(r) for r in db.execute(sql, args)]


def resolve(db, value):
    found = db.execute("SELECT * FROM entities WHERE id=?", (value,)).fetchone()
    if found:
        return dict(found)
    choices = rows(db, """SELECT DISTINCT e.* FROM aliases a JOIN entities e ON e.id=a.entity
                          WHERE a.lookup=? ORDER BY e.id""", (clean_key(value),))
    if not choices:
        raise ValueError(f"No identity for {value!r}. Try search for a text-only mention.")
    if len(choices) != 1:
        raise ValueError("Ambiguous identity. Use a full key: " + ", ".join(r["id"] for r in choices))
    return choices[0]


def search(db, text="", *, entity=None, kind=None, layer=None, season=None, period=None,
           status=None, league=None, source=None, limit=15, offset=0):
    where, args = [], []
    who = resolve(db, entity) if entity else None
    if who:
        where.append("r.id IN (SELECT record FROM mentions WHERE entity=?)")
        args.append(who["id"])
    if source:
        where.append("""r.id IN (SELECT c.record FROM citations c JOIN sources u ON c.source=u.id
                      WHERE u.id=? OR u.url=? OR u.url=(SELECT url FROM sources WHERE id=?))""")
        args.extend([source] * 3)
    for field, value in (("kind", kind), ("layer", layer), ("season", season), ("status", status), ("league", league)):
        if value:
            where.append("r." + field + "=?")
            args.append(value)
    if period:
        where.append("(instr(r.period,?)>0 OR instr(r.season,?)>0)")
        args.extend([period, period])
    join, snippet = "", "NULL"
    order = """CASE r.kind WHEN 'intelligence' THEN 0 WHEN 'case' THEN 1 WHEN 'pick' THEN 2
               WHEN 'transaction' THEN 3 WHEN 'standing' THEN 4 WHEN 'board' THEN 5
               WHEN 'profile' THEN 6 WHEN 'contract' THEN 7 ELSE 8 END, r.kind, r.season,
               CASE WHEN r.kind IN ('ledger','branch_read','review_call','annotation','pick') THEN r.rowid END, r.id"""
    if text:
        terms = re.findall(r"[^\W_]+", text)
        if not terms:
            raise ValueError("Search requires a word or number")
        join = " JOIN search_index ON search_index.record=r.id"
        where.append("search_index MATCH ?")
        args.append(" AND ".join(f'"{term}"' for term in terms))
        order = "rank, r.id"
        snippet = "snippet(search_index, 2, '[', ']', '…', 18)"
    query = " FROM records r" + join + " WHERE " + (" AND ".join(where) or "1")
    counts = dict(db.execute("SELECT r.kind,count(*)" + query + " GROUP BY r.kind ORDER BY r.kind", args))
    hits = rows(db, f"""SELECT r.id,r.title,r.layer,r.tier,r.status,r.period,r.season,r.perspective,
                       {snippet} AS excerpt""" + query + " ORDER BY " + order + " LIMIT ? OFFSET ?",
                args + [limit, offset])
    if who:
        who["aliases"] = rows(db, "SELECT namespace,value FROM aliases WHERE entity=? ORDER BY namespace", (who["id"],))
        for hit in hits:
            hit["roles"] = [v[0] for v in db.execute("SELECT role FROM mentions WHERE record=? AND entity=?",
                                                    (hit["id"], who["id"]))]
    return {"identity": who, "total": sum(counts.values()), "by_kind": counts, "records": hits}


def show(db, rid):
    row = db.execute("SELECT * FROM records WHERE id=?", (rid,)).fetchone()
    if not row:
        raise ValueError("Unknown record: " + rid)
    record = dict(row)
    record["payload"] = json.loads(record["payload"])
    record["origins"] = rows(db, """
        SELECT o.path, locator, transform, sha256, metadata FROM origins o
        JOIN resources USING(path) WHERE record=? ORDER BY o.path,locator
    """, (rid,))
    record["citations"] = rows(db, """
        SELECT c.source, u.url, c.label, nullif(c.retrieved,'') AS retrieved, c.role, u.metadata
        FROM citations c JOIN sources u ON c.source=u.id WHERE c.record=? ORDER BY c.source,c.role
    """, (rid,))
    for item in record["origins"] + record["citations"]:
        item["metadata"] = json.loads(item["metadata"])
    record["entities"] = rows(db, """
        SELECT entity,coalesce(t.team_name,e.name) AS name,role FROM mentions m JOIN entities e ON e.id=m.entity
        LEFT JOIN team_seasons t ON t.franchise=m.entity AND t.league=? AND t.season=?
        WHERE record=? ORDER BY entity,role
    """, (row["league"], row["season"], rid))
    record["investigations"] = rows(db, """SELECT DISTINCT c.id,c.status FROM mentions m JOIN records c
                                          ON m.entity=c.id WHERE m.record=? AND c.kind='case'""", (rid,))
    record["links"] = rows(db, "SELECT * FROM links WHERE record=? OR related=? ORDER BY relation,record,related",
                           (rid, rid))
    record["issues"] = rows(db, """SELECT category,record,detail FROM issues WHERE record=? OR record IN
                               (SELECT record FROM links WHERE related=? AND relation IN
                                ('qualification','competing_observation'))""", (rid, rid))
    if row["kind"] == "transaction":
        record["movements"] = rows(db, "SELECT asset,sender,recipient,terms FROM movements WHERE txn=?", (rid,))
        record["routes"] = rows(db, "SELECT * FROM routes WHERE earlier=? OR later=?", (rid, rid))
    return record


def trace(db, key):
    """Follow links to inspect provenance, not to propagate a counterfactual conclusion."""
    rid = key if key.startswith("transaction:") else "transaction:" + key
    start = show(db, rid)
    todo, seen, edges = [rid], set(), []
    while todo:
        current = todo.pop(0)
        if current in seen:
            continue
        seen.add(current)
        for edge in rows(db, """
            SELECT a.*, e.name AS asset, r.title AS later_title, r.period
            FROM routes a JOIN entities e ON a.via=e.id JOIN records r ON a.later=r.id
            WHERE a.earlier=? ORDER BY a.later,a.via
        """, (current,)):
            edges.append(edge)
            if edge["relation"] in ("hard_asset_dependency", "conditional_hard_dependency"):
                todo.append(edge["later"])
    return {"start": start, "downstream": edges,
            "scope": "Named historical routes only. Conditional edges require their stated conditions. "
                     "Context never blocks a move; alternate acquisitions and results remain open."}


def gaps(db, category=None, entity=None):
    where, args = [], []
    if category:
        where.append("category=?")
        args.append(category)
    if entity:
        where.append("""(record IN (SELECT record FROM mentions WHERE entity=?) OR record IN
                        (SELECT l.record FROM links l JOIN mentions m ON m.record=l.related
                         WHERE l.relation='qualification' AND m.entity=?))""")
        args.extend([resolve(db, entity)["id"]] * 2)
    query = "SELECT category,record,detail FROM issues"
    if where:
        query += " WHERE " + " AND ".join(where)
    return rows(db, query + " ORDER BY category,record,id", args)


def versions(db, rid):
    result = []
    for revision, previous in db.execute("SELECT revision,previous FROM versions WHERE record=? ORDER BY revision", (rid,)):
        item = json.loads(previous)
        item["payload"] = json.loads(item["payload"])
        result.append({"through_revision": revision, "record": item})
    return result


def team_coverage(db):
    return rows(db, """
        SELECT e.name, i.status AS research_depth,
            count(DISTINCT CASE WHEN r.kind='standing' THEN r.id END) AS standings,
            count(DISTINCT CASE WHEN r.kind='standing' AND r.status='reviewed' THEN r.id END) AS reviewed,
            count(DISTINCT CASE WHEN r.kind='payroll' THEN r.season END) AS payroll_seasons,
            count(DISTINCT CASE WHEN r.kind='timeline' AND m.role='file_team' THEN r.id END) AS timeline_entries,
            count(DISTINCT CASE WHEN r.kind='transaction' THEN r.id END) AS transactions,
            count(DISTINCT CASE WHEN o.value IS NOT NULL THEN o.grain END) AS external_rows
        FROM entities e LEFT JOIN mentions m ON m.entity=e.id LEFT JOIN records r ON r.id=m.record
        LEFT JOIN records i ON i.id='intelligence:'||substr(e.id,11)
        LEFT JOIN observations o ON o.record=r.id
        WHERE e.kind='franchise' GROUP BY e.id ORDER BY e.name
    """)


def season_coverage(db):
    return rows(db, """
        SELECT r.league, r.season,
            sum(r.kind='standing') AS standings,
            sum(r.kind='standing' AND r.status='reviewed') AS reviewed,
            sum(r.kind='standing' AND r.status='provisional') AS provisional,
            sum(r.kind='threshold') AS league_lines,
            sum(r.kind='contract') AS schedule_rows,
            sum(r.kind='payroll') AS payrolls,
            sum(r.kind='trade_hit') AS trade_hits,
            sum(r.kind='timeline') AS timeline_entries,
            sum(r.kind='stat' AND r.status='disputed') AS disputed_values,
            count(DISTINCT CASE WHEN o.value IS NOT NULL THEN o.grain END) AS external_rows,
            count(DISTINCT CASE WHEN o.value IS NOT NULL AND json_extract(o.grain,'$.player') IS NOT NULL
                                THEN o.grain END) AS external_player_rows
        FROM records r LEFT JOIN observations o ON o.record=r.id
        WHERE r.season IS NOT NULL GROUP BY r.league, r.season ORDER BY r.league, r.season
    """)


def coverage(db):
    def count(sql):
        return db.execute("SELECT count(*) FROM " + sql).fetchone()[0]

    totals = dict(db.execute("SELECT kind,count(*) FROM entities GROUP BY kind ORDER BY kind"))
    totals.update({
        "quantitative_team_seasons": count("team_seasons"),
        "distinct_reference_urls": db.execute("SELECT count(DISTINCT url) FROM sources").fetchone()[0],
        "structured_citation_urls": db.execute("""
            SELECT count(DISTINCT url) FROM citations c JOIN sources u ON c.source=u.id
            JOIN records r ON c.record=r.id WHERE r.kind NOT IN ('document','source','verification')
            AND c.role NOT IN ('background_only','context_only','dataset_scope')
        """).fetchone()[0],
        "transactions": count("records WHERE kind='transaction'"),
        "named_movements": count("movements"),
        "route_assessments": count("routes"),
        "picks": count("records WHERE kind='pick'"),
        "standings": count("records WHERE kind='standing'"),
        "reviewed_standings": count("records WHERE kind='standing' AND status='reviewed'"),
        "distinct_external_rows": db.execute("SELECT count(DISTINCT grain) FROM observations WHERE value IS NOT NULL").fetchone()[0],
        "external_numeric_observations": count("observations WHERE value IS NOT NULL"),
        "external_disputed_values": count("records WHERE kind='stat' AND status='disputed'"),
        "external_unresolved_values": count("""observations WHERE record IN
                                              (SELECT record FROM mentions WHERE entity LIKE 'unresolved:%')"""),
        "distinct_documents": db.execute("""SELECT count(DISTINCT sha256) FROM resources
                                            JOIN origins USING(path) JOIN records ON record=id
                                            WHERE kind='document'""").fetchone()[0],
        "saved_case_documents": count("records WHERE kind='document' AND id LIKE 'document:scenarios/%/%.md'"),
        "open_flags": count("issues"),
        "distinct_flagged_records": db.execute("SELECT count(DISTINCT record) FROM issues").fetchone()[0],
    })
    seasons = season_coverage(db)
    decades = {}
    for row in seasons:
        decade = row["league"] + ":" + row["season"][:3] + "0s"
        bucket = decades.setdefault(decade, {})
        for k, v in row.items():
            if isinstance(v, int):
                bucket[k] = bucket.get(k, 0) + v
    for league, period in db.execute("SELECT league,period FROM records WHERE kind='transaction'"):
        match = re.search(r"\b(\d{3})\d\b", period or "")
        decade = league + ":" + (match[1] + "0s" if match else "undated")
        bucket = decades.setdefault(decade, {})
        bucket["transactions_by_calendar_date"] = bucket.get("transactions_by_calendar_date", 0) + 1
    return {
        "counts": totals, "seasons": seasons, "decades": decades, "franchises": team_coverage(db),
        "by_kind": dict(db.execute("SELECT kind,count(*) FROM records GROUP BY kind ORDER BY kind")),
        "by_layer": dict(db.execute("SELECT layer,count(*) FROM records GROUP BY layer ORDER BY layer")),
        "flags": dict(db.execute("SELECT category,count(*) FROM issues GROUP BY category ORDER BY category")),
        "review": rows(db, "SELECT id,status FROM records WHERE kind='case' ORDER BY id"),
        "scope": "Decades use season start (calendar year for transactions), not a basketball-era taxonomy. "
                 "Season rows count only explicit seasons. "
                 "Timeline and ledger entries are accounts, not unique events or statistics. "
                 "Absence is not zero performance. Payroll snapshots are not complete books.",
    }
