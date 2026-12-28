PRAGMA foreign_keys = ON;
PRAGMA application_id = 0x4e42414c;
PRAGMA user_version = 1;

CREATE TABLE metadata (key TEXT PRIMARY KEY, value TEXT NOT NULL);
-- Paths are relative to the project, or prefixed with an explicitly registered root.
CREATE TABLE resources (
    path TEXT PRIMARY KEY, sha256 TEXT, bytes INTEGER,
    treatment TEXT NOT NULL, description TEXT NOT NULL, metadata TEXT NOT NULL
);
CREATE TABLE records (
    id TEXT PRIMARY KEY, kind TEXT NOT NULL, title TEXT NOT NULL,
    layer TEXT NOT NULL CHECK (layer IN
        ('history','measurement','characterization','research','derived','model','alternate',
         'editorial','personal','guidance','verification','unknown','archive')),
    tier TEXT NOT NULL, status TEXT NOT NULL,
    league TEXT, season TEXT, period TEXT, perspective TEXT, evidence_cutoff TEXT,
    attribution TEXT, payload TEXT NOT NULL CHECK (json_valid(payload))
);
CREATE INDEX record_kind ON records(kind, layer, status);
CREATE INDEX record_season ON records(league, season);
CREATE TABLE origins (
    record TEXT REFERENCES records, path TEXT REFERENCES resources,
    locator TEXT NOT NULL, transform TEXT NOT NULL,
    PRIMARY KEY (record, path, locator)
) WITHOUT ROWID;
CREATE TABLE sources (
    id TEXT PRIMARY KEY, url TEXT, metadata TEXT NOT NULL
);
CREATE INDEX source_url ON sources(url);
CREATE TABLE citations (
    record TEXT REFERENCES records, source TEXT REFERENCES sources,
    label TEXT NOT NULL, retrieved TEXT NOT NULL, role TEXT NOT NULL,
    PRIMARY KEY (record, source, label, retrieved, role)
) WITHOUT ROWID;
CREATE INDEX cited_source ON citations(source);
CREATE TABLE entities (
    id TEXT PRIMARY KEY, kind TEXT NOT NULL, name TEXT NOT NULL
);
-- A lookup can legitimately have several answers. Never use aliases as join keys.
CREATE TABLE aliases (
    entity TEXT REFERENCES entities, namespace TEXT, value TEXT, lookup TEXT,
    PRIMARY KEY (entity, namespace, value)
) WITHOUT ROWID;
CREATE INDEX alias_lookup ON aliases(lookup);
CREATE TABLE mentions (
    record TEXT REFERENCES records, entity TEXT REFERENCES entities, role TEXT,
    PRIMARY KEY (record, entity, role)
) WITHOUT ROWID;
CREATE INDEX mention_entity ON mentions(entity);
CREATE TABLE seasons (
    league TEXT, season TEXT, PRIMARY KEY (league, season)
) WITHOUT ROWID;
-- Only seasons with quantitative team inputs, not every team mentioned in a document.
CREATE TABLE team_seasons (
    league TEXT, season TEXT, franchise TEXT REFERENCES entities, team_name TEXT NOT NULL,
    PRIMARY KEY (league, season, franchise),
    FOREIGN KEY (league, season) REFERENCES seasons
) WITHOUT ROWID;
CREATE TABLE links (
    record TEXT REFERENCES records, related TEXT REFERENCES records,
    relation TEXT, PRIMARY KEY (record, related, relation)
) WITHOUT ROWID;
CREATE INDEX related_record ON links(related);
CREATE TABLE movements (
    txn TEXT REFERENCES records, asset TEXT REFERENCES entities,
    sender TEXT REFERENCES entities, recipient TEXT REFERENCES entities, terms TEXT,
    CHECK (sender <> recipient), PRIMARY KEY (txn, asset, sender, recipient)
) WITHOUT ROWID;
-- A documented transfer is separate from a researcher's assessment of its necessity.
CREATE TABLE routes (
    earlier TEXT REFERENCES records, later TEXT REFERENCES records,
    via TEXT REFERENCES entities, relation TEXT NOT NULL, explanation TEXT NOT NULL,
    evidence TEXT REFERENCES records NOT NULL,
    PRIMARY KEY (earlier, later, via)
) WITHOUT ROWID;
CREATE TABLE issues (
    id INTEGER PRIMARY KEY, category TEXT NOT NULL,
    record TEXT REFERENCES records, detail TEXT NOT NULL, UNIQUE (category, record, detail)
);
CREATE TABLE observations (
    record TEXT PRIMARY KEY REFERENCES records, grain TEXT NOT NULL, method TEXT NOT NULL,
    metric TEXT NOT NULL, unit TEXT NOT NULL, value TEXT, availability TEXT NOT NULL
);
CREATE INDEX observation_key ON observations(grain, method, metric, unit);
CREATE TABLE versions (
    revision INTEGER, record TEXT, previous TEXT NOT NULL,
    PRIMARY KEY (revision, record)
) WITHOUT ROWID;
CREATE VIRTUAL TABLE search_index USING fts5(
    record UNINDEXED, title, body, tokenize = 'unicode61 remove_diacritics 2'
);
