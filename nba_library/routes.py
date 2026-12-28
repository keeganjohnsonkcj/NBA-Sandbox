"""Bounded extractions from the local ledgers, not a rule for inferring outcomes.

The anchors below deliberately fail closed if the cited row disappears. A row can
describe several unrelated events; only named legs are mapped. No transitive closure.
"""

from .investigations import BANE, HALI, MAXEY, MITCHELL, MITCHELL_SOURCES, WISEMAN
from .store import urls


def asset_id(s, value):
    if value.startswith("rights:"):
        player = s.player(value.split(":", 1)[1])
        return s.entity("asset", value, "Draft rights: " + s.names[player])
    if value.startswith("pick:"):
        return s.entity("asset", value, value[5:].replace("-", " "))
    return s.player(value)


def transfers(s, rid, legs):
    for sender, recipient, value, *terms in legs:
        asset = asset_id(s, value)
        if value.startswith("rights:"):
            s.mention(rid, [s.player(value.split(":", 1)[1])], "rights_subject")
        s.move(rid, asset, s.team(sender), s.team(recipient), terms[0] if terms else "")


def present_record(s, rid):
    return bool(s.db.execute("SELECT 1 FROM records WHERE id=?", (rid,)).fetchone())


def route(s, earlier, later, via, relation, explanation, evidence, *, converted_to=None):
    """Only manually identified exact legs. A contextual link has no blocking semantics."""
    first, second = "transaction:" + earlier, "transaction:" + later
    if not present_record(s, first) or not present_record(s, second) or (evidence and not present_record(s, evidence)):
        s.issue("missing_resource", None,
                f"Route {earlier} → {later} skipped; a required transaction or evidence record is not indexed.")
        return
    asset = asset_id(s, via)
    if relation == "hard_asset_dependency":
        outgoing = asset_id(s, converted_to) if converted_to else asset
        matched = s.db.execute("""
            SELECT 1 FROM movements a JOIN movements b
            ON a.recipient=b.sender
            WHERE a.txn=? AND b.txn=? AND a.asset=? AND b.asset=?
        """, (first, second, asset, outgoing)).fetchone()
        if not matched:
            raise ValueError(f"No shared asset through same club: {earlier} / {via} / {later}")
    s.db.execute("INSERT INTO routes VALUES (?,?,?,?,?,?)",
                 (first, second, asset, relation, explanation, evidence))


class Ledger:
    def __init__(self, store, rows, slug):
        self.s, self.rows, self.slug = store, rows[slug], slug

    def transaction(self, key, anchor, title, legs=(), *, period=None, season=None, labels=(), parties=()):
        s = self.s
        hits = [r for r in self.rows if anchor in r["text"]]
        if len(hits) != 1:
            raise ValueError(f"{key}: expected one dated historical account containing {anchor!r}")
        row = hits[0]
        rid = "transaction:" + key
        if title:
            s.add("transaction", key, title, "history", "cited", {"scope": "selected elements; see dated account"},
                  row["path"], row["loc"], period=period or row["date"], season=season,
                  tier="recorded_exchange" if legs else "recorded_action", entities=parties,
                  cutoff=row["cutoff"], transform="curated from historical column")
        elif not present_record(s, rid):
            s.issue("missing_resource", None,
                    f"{key}: finance transaction not indexed; ledger route skipped.")
            return None
        else:  # same transaction as a financial event, not a second transaction
            s.origin(rid, row["path"], row["loc"], "additional dated account")
        refs = [(url, label) for url, label in row["refs"] if not labels or label in labels]
        if not refs or set(labels).difference(label for _, label in refs):
            raise ValueError(f"{key}: missing expected ledger citation(s): {labels}")
        for url, label in refs:
            s.cite(rid, url, label, row["retrieved"], role="ledger_row")
        s.mention(rid, [s.cases[self.slug]], "investigation")
        s.link(rid, row["id"], "dated_account")
        transfers(s, rid, legs)
        entities = [r[0] for r in s.db.execute("SELECT entity FROM mentions WHERE record=?", (rid,))]
        for claim in (row["id"], row["branch"]):
            s.mention(claim, entities, "related_transaction")
        s.db.execute("""
            INSERT OR IGNORE INTO mentions
            SELECT record, ?, 'investigation' FROM links
            WHERE related=? AND relation IN ('amount_basis_for','input','matching_context')
        """, (s.cases[self.slug], rid))
        return row["branch"]


def sacramento(s, rows):
    tx = Ledger(s, rows, HALI).transaction
    root = "haliburton-sabonis-2022"
    tx(root, "Indiana received Haliburton, Buddy Hield", None, [
        ("IND", "SAC", "pick:IND-2023-second", "Contemporaneous account; conflicting later biography")])
    holiday = tx("huerter-2022", "Sacramento used Justin Holiday", "Sacramento acquires Kevin Huerter", [
        ("SAC", "ATL", "justin-holiday"), ("SAC", "ATL", "maurice-harkless"),
        ("SAC", "ATL", "pick:SAC-conditional-first-2022", "Conditional first; see 2025 conveyance"),
        ("ATL", "SAC", "kevin-huerter")], season="2022-23", labels=["Kings Huerter release"])
    fox = tx("fox-lavine-2025", "Fox/LaVine deal", "Fox to San Antonio · LaVine to Sacramento · Huerter to Chicago", [
        ("SAC", "SAS", "deaaron-fox"), ("CHI", "SAC", "zach-lavine"),
        ("SAC", "CHI", "kevin-huerter")], season="2024-25")
    route(s, root, "huerter-2022", "justin-holiday", "hard_asset_dependency",
          "Sacramento used the Justin Holiday contract it received from Indiana.", holiday)
    route(s, "huerter-2022", "fox-lavine-2025", "kevin-huerter", "hard_asset_dependency",
          "Chicago received Huerter in this exact package. Fox’s departure by another route stays open.", fox)
    tx("brogdon-2022", "Indiana traded Malcolm Brogdon", "Separate Brogdon / Nesmith trade", [
        ("IND", "BOS", "malcolm-brogdon"), ("BOS", "IND", "aaron-nesmith")],
        season="2022-23", labels=["Pacers transaction register"])
    tx("walsh-jones-2023", "rights to Jordan Walsh", "Sacramento trades Walsh rights for Colby Jones", [
        ("SAC", "BOS", "rights:jordan-walsh", "No. 38 from Indiana"),
        ("BOS", "SAC", "rights:colby-jones")])
    if present_record(s, "transaction:walsh-jones-2023"):
        s.mention("transaction:walsh-jones-2023", [asset_id(s, "pick:IND-2023-second")], "conveyed_as_rights")
    route(s, root, "walsh-jones-2023", "pick:IND-2023-second", "conditional_hard_dependency",
          "The actual pick became Walsh’s rights. No alternate slot is fixed.", "branch_read:haliburton:june-2023")
    tx("siakam-2024", "Indiana acquired Pascal Siakam", None)
    route(s, root, "siakam-2024", "bruce-brown", "sourced_context",
          "Haliburton helped recruit Brown. No asset from the 2022 deal is identified in the Siakam consideration.",
          "branch_read:haliburton:jan-17-2024")
    tx("lewis-2024", "New Orleans supplied Lewis", "New Orleans supplies Lewis before the Siakam exchange", [
        ("NOP", "IND", "kira-lewis-jr"), ("NOP", "IND", "pick:NOP-leg-2024-second")],
        season="2023-24", labels=["Pelicans Lewis transaction"])
    route(s, "lewis-2024", "siakam-2024", "kira-lewis-jr", "hard_asset_dependency",
          "Indiana sent Lewis on to Toronto; the matching screen is conditional.", "ledger:haliburton:jan-17-2024")
    prev = root
    for key, anchor, sender, recipient, season, labels in [
        ("hield-phi-2024", "Indiana dealt Hield", "IND", "PHI", "2023-24", []),
        ("hield-gsw-2024", "Philadelphia sent Hield", "PHI", "GSW", "2024-25", ["Philadelphia release"]),
        ("hield-atl-2026", "Atlanta took in Hield", "GSW", "ATL", "2025-26", ["Atlanta origin of Hield"]),
        ("hield-cha-2026", "Atlanta sent Hield", "ATL", "CHA", "2026-27", []),
    ]:
        evidence = tx(key, anchor, f"Buddy Hield · {sender} to {recipient}",
                      [(sender, recipient, "buddy-hield")], season=season, labels=labels)
        route(s, prev, key, "buddy-hield", "hard_asset_dependency",
              "Only the recorded Hield component through the prior club.", evidence)
        prev = key
    tx("queen-newell-2025", "Atlanta used the rights to Derik Queen", "Queen / Newell rights exchange", [
        ("ATL", "NOP", "rights:derik-queen", "No. 13 via Sacramento"),
        ("NOP", "ATL", "rights:asa-newell", "No. 23"),
        ("NOP", "ATL", "pick:NOP-leg-2026-first")])
    if present_record(s, "transaction:queen-newell-2025"):
        s.mention("transaction:queen-newell-2025", [asset_id(s, "pick:SAC-conditional-first-2022")], "conveyed_as_rights")
        if present_record(s, "ledger:haliburton:may-12-2025"):
            s.link("transaction:queen-newell-2025", "ledger:haliburton:may-12-2025", "actual_conveyance")
    route(s, "huerter-2022", "queen-newell-2025", "pick:SAC-conditional-first-2022",
          "conditional_hard_dependency", "The protected first conveyed at No. 13 in reality, not an alternate draft.",
          "branch_read:haliburton:june-25-2025")


def memphis(s, rows):
    tx = Ledger(s, rows, BANE).transaction
    tx("bane-2025", "Orlando acquires Bane", None, [
        ("ORL", "MEM", "pick:ORL-2025-16", "No. 16"),
        ("ORL", "MEM", "pick:ORL-2026-entitlement", "Existing swap rights, not a fixed slot"),
        ("ORL", "MEM", "pick:ORL-2028-first"),
        ("ORL", "MEM", "pick:ORL-2029-swap", "Top-two protected; RealGM reports fallback second"),
        ("ORL", "MEM", "pick:ORL-2030-first")])
    for rid, asset in (("orlando-2025-first-no-16", "ORL-2025-16"),
                       ("2026-first-round-entitlement", "ORL-2026-entitlement"),
                       ("orlando-2028-unprotected-first", "ORL-2028-first"),
                       ("2029-first-round-swap", "ORL-2029-swap"),
                       ("orlando-2030-unprotected-first", "ORL-2030-first")):
        record = f"asset_path:{BANE}:{rid}"
        if not present_record(s, record) or not present_record(s, "transaction:bane-2025"):
            s.issue("missing_resource", None, "Bane asset path skipped; the finance transaction is not indexed.")
            continue
        s.mention(record, [asset_id(s, "pick:" + asset)], "consideration")
        s.link(record, "transaction:bane-2025", "asset_evidence")
    evidence = tx("coward-2025", "Memphis gets Cedric Coward", "Portland / Memphis · Coward rights", [
        ("POR", "MEM", "rights:cedric-coward", "No. 11"),
        ("MEM", "POR", "rights:yang-hansen", "No. 16 via Orlando"),
        ("MEM", "POR", "pick:ORL-2028-first"),
        ("MEM", "POR", "pick:ATL-2027-second"), ("MEM", "POR", "pick:SAC-2028-second")],
        labels=["NBA Coward trade"])
    if present_record(s, "transaction:coward-2025"):
        s.mention("transaction:coward-2025", [asset_id(s, "pick:ORL-2025-16")], "conveyed_as_rights")
    route(s, "bane-2025", "coward-2025", "pick:ORL-2028-first", "hard_asset_dependency",
          "Memphis included Orlando’s 2028 first in the recorded Coward exchange.", evidence)
    route(s, "bane-2025", "coward-2025", "pick:ORL-2025-16", "hard_asset_dependency",
          "The other required leg was Yang Hansen’s rights from No. 16 via Orlando.",
          f"asset_path:{BANE}:orlando-2025-first-no-16", converted_to="rights:yang-hansen")
    stirtz = tx("stirtz-okorie-2026", "Memphis selects Bennett Stirtz", "Stirtz / Okorie rights", [
        ("MEM", "OKC", "rights:bennett-stirtz"), ("OKC", "MEM", "rights:ebuka-okorie")],
        labels=["NBA on the two trades"])
    result = tx("okorie-lopez-2026", "Memphis then sends Okorie", "Okorie / López rights", [
        ("MEM", "DET", "rights:ebuka-okorie"), ("DET", "MEM", "rights:karim-lopez")],
        labels=["NBA on the two trades"])
    if present_record(s, "transaction:stirtz-okorie-2026"):
        s.mention("transaction:stirtz-okorie-2026", [asset_id(s, "pick:ORL-2026-entitlement")], "conveyed_as_rights")
    route(s, "bane-2025", "stirtz-okorie-2026", "pick:ORL-2026-entitlement", "conditional_hard_dependency",
          "The actual entitlement resolved to Phoenix’s No. 16; alternate draft order stays open.", stirtz)
    route(s, "stirtz-okorie-2026", "okorie-lopez-2026", "rights:ebuka-okorie", "hard_asset_dependency",
          "Memphis sent the rights it received from Oklahoma City.", result)
    morant = tx("morant-2026", "Memphis sends Morant", "Memphis / Portland · Morant", [
        ("MEM", "POR", "ja-morant"), ("POR", "MEM", "jerami-grant"), ("POR", "MEM", "kris-murray")])
    route(s, "bane-2025", "morant-2026", "desmond-bane", "sourced_context",
          "The listed package contains no Bane-trade pick. Memphis’s incentives are a different question.", morant)
    for key, anchor, pid, title, label in [
        ("anthony-buyout-2025", "buyout agreement with Anthony", "cole-anthony",
         "Memphis reaches a buyout with Cole Anthony", "AP via NBA.com"),
        ("caldwell-pope-waiver-2026", "Memphis waives Caldwell-Pope", "kentavious-caldwell-pope",
         "Memphis waives Caldwell-Pope", "Memphis transaction log"),
    ]:
        effect = tx(key, anchor, title, labels=[label], parties=[s.team("MEM"), s.player(pid)])
        route(s, "bane-2025", key, pid, "conditional_hard_dependency",
              "Memphis must hold that contract. Alternate cap space and later signings remain open.", effect)


def maxey_and_wiseman(s, rows):
    if MAXEY in rows:
        maxey_routes(s, rows)
    if WISEMAN in rows:
        wiseman_routes(s, rows)


def maxey_routes(s, rows):
    tx = Ledger(s, rows, MAXEY).transaction
    tx("lowry-2021", "Miami received Kyle Lowry", None)
    if present_record(s, "transaction:lowry-2021") and present_record(s, "pick:NBA:2020:20"):
        s.link("transaction:lowry-2021", "pick:NBA:2020:20", "actual_achiuwa_route_only")
    elif present_record(s, "transaction:lowry-2021"):
        s.issue("missing_resource", "transaction:lowry-2021",
                "Pick 20 is not indexed; the Achiuwa selection link was skipped.")
    anunoby = tx("anunoby-2023", "Toronto sent OG Anunoby", "Toronto / New York · Anunoby package", [
        ("TOR", "NYK", "og-anunoby"), ("TOR", "NYK", "precious-achiuwa"), ("TOR", "NYK", "malachi-flynn"),
        ("NYK", "TOR", "rj-barrett"), ("NYK", "TOR", "immanuel-quickley"), ("NYK", "TOR", "pick:DET-2024-second")],
        season="2023-24", labels=["Toronto trade release"])
    route(s, "lowry-2021", "anunoby-2023", "precious-achiuwa", "conditional_hard_dependency",
          "Toronto must hold Achiuwa on that date; separate reacquisition remains open.", anunoby)
    rozier = tx("rozier-2024", "Miami later sent Lowry", "Miami / Charlotte · Rozier", [
        ("MIA", "CHA", "kyle-lowry"), ("CHA", "MIA", "terry-rozier"),
        ("MIA", "CHA", "pick:MIA-2027-first", "Top-14 protected; rolls to 2028 if not conveyed")],
        labels=["Miami trade release", "Charlotte Observer on protection"], season="2023-24")
    route(s, "lowry-2021", "rozier-2024", "kyle-lowry", "conditional_hard_dependency",
          "Miami must hold Lowry and the protected first for this exact deal.", rozier)


def wiseman_routes(s, rows):
    tx = Ledger(s, rows, WISEMAN).transaction
    tx("wiseman-detroit-2023", "Golden State sent Wiseman", "Wiseman to Detroit · four-team deal (partial)", [
        ("GSW", "DET", "james-wiseman"), ("POR", "GSW", "gary-payton-ii"),
        ("GSW", "POR", "pick:MEM-second-in-wiseman-deal", "Protected; year not in this ledger")], season="2022-23")
    tx("wiseman-indiana-2024", "Indiana signed Wiseman", "Indiana signs James Wiseman",
       season="2024-25", labels=["Indiana transaction register"], parties=[s.player("james-wiseman"), s.team("IND")])
    evidence = tx("wiseman-toronto-2025", "Indiana dealt Wiseman", "Indiana sends Wiseman to Toronto", [
        ("IND", "TOR", "james-wiseman"), ("TOR", "IND", "pick:TOR-protected-2026-second",
                                        "Top-55 protected; did not convey")],
        labels=["NBA on the trade", "IndyStar on the terms", "Official 2026 draft"], season="2024-25")
    route(s, "wiseman-indiana-2024", "wiseman-toronto-2025", "james-wiseman",
          "conditional_hard_dependency", "Indiana needs his contract. A slot for Bradley is a separate question.", evidence)
    tx("huff-2025", "Indiana got Huff", "Huff to Indiana", [
        ("MEM", "IND", "jay-huff"), ("IND", "MEM", "pick:POR-2029-second"),
        ("IND", "MEM", "pick:residual-2031-second-swap", "After earlier swap terms; see dated account")],
        labels=["Huff trade", "2024 Bryant trade", "Residual swap"])


def mitchell(s, notes):
    for key, title, period, labels, legs in [
        ("mitchell-2017", "Denver / Utah · Mitchell rights", "June 22, 2017",
         ["Denver Nuggets, June 22, 2017", "Utah Jazz, June 22, 2017"],
         [("DEN", "UTA", "rights:donovan-mitchell"), ("UTA", "DEN", "trey-lyles"),
          ("UTA", "DEN", "rights:tyler-lydon")]),
        ("mitchell-2022", "Utah / Cleveland · Mitchell", "September 8, 2022",
         ["Utah Jazz, September 8, 2022"], [("UTA", "CLE", "donovan-mitchell"),
         ("CLE", "UTA", "lauri-markkanen"), ("CLE", "UTA", "collin-sexton"), ("CLE", "UTA", "ochai-agbaji")]),
    ]:
        hits = [(i, url, label) for i, line in enumerate(notes.splitlines(), 1)
                for url, label in urls(line) if label in labels]
        if len(hits) != len(labels):
            raise ValueError("Check the private Mitchell source note")
        rid = s.add("transaction", key, title, "history", "cited", {"scope": "named players and rights only"},
                    MITCHELL_SOURCES, f"L{hits[0][0]}", period=period, perspective="club release date",
                    tier="recorded_exchange", entities=[s.cases[MITCHELL]], transform="private ledger extraction")
        for line, url, label in hits:
            s.origin(rid, MITCHELL_SOURCES, f"L{line}", "club release")
            s.cite(rid, url, label)
        transfers(s, rid, legs)
    route(s, "mitchell-2017", "mitchell-2022", "donovan-mitchell", "conditional_hard_dependency",
          "Utah had to hold Mitchell to send him. A different route to Markkanen stays open.",
          "document:" + MITCHELL_SOURCES)


def ingest(s, rows, notes):
    if rows:
        if HALI in rows:
            sacramento(s, rows)
        if BANE in rows:
            memphis(s, rows)
        if MAXEY in rows or WISEMAN in rows:
            maxey_and_wiseman(s, rows)
    else:
        s.issue("missing_resource", None, "Saved-case ledgers not present; historical routes from those cases were not indexed.")
    if notes:
        mitchell(s, notes)
    else:
        s.issue("missing_resource", None, "Private Mitchell source note not present; those transactions were not indexed.")
    for key, related in {
        "haliburton-sabonis-2022": ["timeline:ind-hali-acquired-2022", "timeline:sac-hali-sabonis-trade-2022",
                                    "ripple:haliburton-sabonis-trade-2022"],
        "siakam-2024": ["timeline:tor-siakam-exit-era"],
        "brogdon-2022": ["ripple:nesmith-celtics-to-pacers-trade"],
        "wiseman-detroit-2023": ["timeline:gsw-wiseman-path-fails"],
        "bane-2025": ["ripple:bane-draft-night-routing-2020"],
    }.items():
        txn = "transaction:" + key
        if not s.db.execute("SELECT 1 FROM records WHERE id=?", (txn,)).fetchone():
            continue
        for record in related:
            if s.db.execute("SELECT 1 FROM records WHERE id=?", (record,)).fetchone():
                s.link(record, txn, "related_account_not_causation")
