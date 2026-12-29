"""Small shared write API. Adapters, not a general text classifier, assign evidence layers."""

import hashlib
import json
import re
import unicodedata
from pathlib import Path
from urllib.parse import urlsplit


def encode(obj):
    return json.dumps(obj, sort_keys=True, ensure_ascii=False, allow_nan=False, separators=(",", ":"))


def digest(value):
    return hashlib.sha256(value.encode()).hexdigest()


def file_hash(path):
    h = hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(1024 * 1024), b""):
            h.update(block)
    return h.hexdigest()


def clean_key(value):
    text = unicodedata.normalize("NFKD", value.casefold())
    plain = "".join(c for c in text if not unicodedata.combining(c) and c not in "'’.")
    return "-".join(re.findall(r"[^\W_]+", plain))


def unique_keys(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise ValueError(f"Duplicate JSON key: {key}")
        result[key] = value
    return result


def parse_json(text, **options):
    return json.loads(text, object_pairs_hook=unique_keys, **options)


def urls(text):
    """Keep query strings and PDF page fragments; capture Markdown labels where present."""
    for match in re.finditer(r"(?:\[([^\]\n]*)\]\()?((?:https?://)[^\s<>`)]+)", text):
        yield match[2].rstrip(".,;]"), match[1] or ""


def readable(value):
    if isinstance(value, dict):
        return " ".join(f"{k} {readable(v)}" for k, v in value.items())
    if isinstance(value, list):
        return " ".join(map(readable, value))
    return "" if value is None else str(value)


# The project's modern team codes only. No inference about prior homes, ABA membership,
# or other providers' codes. Crosswalks for new sources are explicit and dated.
TEAMS = dict(pair.split(":") for pair in """
ATL:atlanta-hawks BOS:boston-celtics BKN:brooklyn-nets CHA:charlotte-hornets
CHI:chicago-bulls CLE:cleveland-cavaliers DAL:dallas-mavericks DEN:denver-nuggets
DET:detroit-pistons GSW:golden-state-warriors HOU:houston-rockets IND:indiana-pacers
LAC:la-clippers LAL:los-angeles-lakers MEM:memphis-grizzlies MIA:miami-heat
MIL:milwaukee-bucks MIN:minnesota-timberwolves NOP:new-orleans-pelicans NYK:new-york-knicks
OKC:oklahoma-city-thunder ORL:orlando-magic PHI:philadelphia-76ers PHX:phoenix-suns
POR:portland-trail-blazers SAC:sacramento-kings SAS:san-antonio-spurs TOR:toronto-raptors
UTA:utah-jazz WAS:washington-wizards
""".split())

PLAYER_LABELS = {
    "deaaron-fox": "De’Aaron Fox", "lebron-james": "LeBron James", "goran-dragic": "Goran Dragić",
    "karim-lopez": "Karim López", "kristaps-porzingis": "Kristaps Porziņģis",
    "zach-lavine": "Zach LaVine", "jaren-jackson-jr": "Jaren Jackson Jr.",
    "og-anunoby": "OG Anunoby", "rj-barrett": "RJ Barrett", "stephen-curry": "Stephen Curry",
}


class Store:
    def __init__(self, db, root):
        self.db, self.root = db, Path(root)
        self.files = {}
        self.names = {}
        self.hubs = set()
        self.datasets = {}
        self.cases = {}

    def register(self, path, description, *, file=None, treatment="included", metadata=None):
        file = file or self.root / path
        if not file.is_file() or file.is_symlink():
            raise ValueError(f"Missing input or symbolic link: {file}")
        sha = file_hash(file) if treatment != "excluded" else None
        self.db.execute("INSERT INTO resources VALUES (?,?,?,?,?,?)",
                        (path, sha, file.stat().st_size, treatment, description, encode(metadata or {})))
        self.files[path] = file
        return sha

    def text(self, path, description, **options):
        self.register(path, description, **options)
        return self.files[path].read_text(encoding="utf-8-sig")

    def json(self, path, description, **options):
        try:
            obj = parse_json(self.text(path, description, **options))
        except ValueError as error:
            raise ValueError(f"{path}: {error}") from error
        if isinstance(obj, dict):
            # Keep the input's own time scope, model version, policy and methodological notes.
            meta = {k: v for k, v in obj.items() if not isinstance(v, (dict, list)) or k in (
                "fact_fields", "assumption_fields", "editorial_horizon", "scales", "vocabulary",
                "language_policy", "band_definitions", "caveats", "notes", "certainty_levels")}
            self.db.execute("UPDATE resources SET metadata=? WHERE path=?", (encode(meta), path))
        return obj

    def entity(self, kind, key, name=None):
        if not key or not isinstance(key, str):
            raise ValueError(f"Missing {kind} identity")
        eid = f"{kind}:{key}"
        if eid not in self.names:
            label = name or key.replace("-", " ").title()
            self.names[eid] = label
            self.db.execute("INSERT INTO entities VALUES (?,?,?)", (eid, kind, label))
            self.alias(eid, "library", key)
            self.alias(eid, "label", label)
        elif name and name != self.names[eid]:
            self.alias(eid, "variant", name)
        return eid

    def alias(self, eid, namespace, value):
        self.db.execute("INSERT OR IGNORE INTO aliases VALUES (?,?,?,?)",
                        (eid, namespace, value, clean_key(value)))

    def player(self, value, name=None):
        key = value.removeprefix("name:")
        if key.endswith("-era-context"):
            return self.entity("unresolved", value, value)
        eid = self.entity("player", key, name or PLAYER_LABELS.get(key))
        if key != value:
            self.alias(eid, "team-intelligence", value)
        return eid

    def team(self, value):
        eid = "franchise:" + TEAMS.get(value, value)
        if eid not in self.names:
            raise ValueError(f"Unmapped project franchise: {value}")
        return eid

    def team_season(self, team, season, league="NBA", name=None):
        label = name or self.names[team]
        self.db.execute("INSERT OR IGNORE INTO seasons VALUES (?,?)", (league, season))
        key = (league, season, team)
        saved = self.db.execute("SELECT team_name FROM team_seasons WHERE league=? AND season=? AND franchise=?",
                                key).fetchone()
        if not saved:
            self.db.execute("INSERT INTO team_seasons VALUES (?,?,?,?)", (*key, label))
        elif saved[0] != label:
            raise ValueError(f"Conflicting historical team labels for {key}: {saved[0]} vs {label}. "
                             "Use team_name for provider aliases, not a conflicting canonical mapping.")
        self.alias(team, f"{league}:{season}", label)

    def add(self, kind, key, title, layer, status, data, path, locator="", *,
            tier=None, season=None, period=None, perspective=None, cutoff=None, author=None,
            league="NBA", entities=(), sources=(), retrieved=None, transform="extract",
            source_role="citation"):
        rid = f"{kind}:{key}"
        if season:
            self.db.execute("INSERT OR IGNORE INTO seasons VALUES (?,?)", (league, season))
        self.db.execute("INSERT INTO records VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?)",
                        (rid, kind, title, layer, tier or layer, status, league, season, period,
                         perspective, cutoff, author, encode(data)))
        self.origin(rid, path, locator, transform)
        self.mention(rid, entities)
        for source in sources:
            self.cite(rid, source, retrieved=retrieved, role=source_role)
        body = readable(data)
        if author:
            body += "\nAttribution: " + author
        self.db.execute("INSERT INTO search_index VALUES (?,?,?)", (rid, title, body))
        return rid

    def origin(self, rid, path, locator, transform):
        self.db.execute("INSERT OR IGNORE INTO origins VALUES (?,?,?,?)",
                        (rid, path, locator, transform))

    def mention(self, rid, entities, role="subject"):
        entities = list(entities)
        for entity in entities:
            if entity.startswith("unresolved:"):
                self.issue("identity", rid, f"Not a confirmed identity: {entity}")
        self.db.executemany("INSERT OR IGNORE INTO mentions VALUES (?,?,?)",
                            ((rid, entity, role) for entity in entities))

    def cite(self, rid, source, label="", retrieved=None, role="citation"):
        if source.startswith(("https://", "http://")):
            parsed = urlsplit(source)
            if not parsed.netloc:
                raise ValueError(f"{rid}: invalid source URL")
            sid = "url:" + digest(source)[:24]
            self.db.execute("INSERT OR IGNORE INTO sources VALUES (?,?,?)",
                            (sid, source, encode({"host": parsed.netloc})))
        else:
            sid = source
            if not self.db.execute("SELECT 1 FROM sources WHERE id=?", (sid,)).fetchone():
                self.issue("unresolved_source", rid, f"Unregistered citation: {sid}")
                return
            if sid in self.hubs:
                role = "background_only"
        self.db.execute("INSERT OR IGNORE INTO citations VALUES (?,?,?,?,?)",
                        (rid, sid, label, retrieved or "", role))

    def cite_text(self, rid, text, retrieved=None, role="citation"):
        for url, label in urls(text):
            self.cite(rid, url, label, retrieved, role)

    def link(self, rid, related, relation):
        self.db.execute("INSERT OR IGNORE INTO links VALUES (?,?,?)", (rid, related, relation))

    def issue(self, category, rid, detail):
        self.db.execute("INSERT OR IGNORE INTO issues(category,record,detail) VALUES (?,?,?)",
                        (category, rid, detail))

    def move(self, txn, asset, sender, recipient, terms=""):
        for entity, role in ((asset, "asset"), (sender, "sender"), (recipient, "recipient")):
            self.mention(txn, [entity], role)
        self.db.execute("INSERT INTO movements VALUES (?,?,?,?,?)",
                        (txn, asset, sender, recipient, terms))
