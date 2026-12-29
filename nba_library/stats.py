"""Opt-in local statistical imports. Only a sidecar, never a filename or name match, maps IDs."""

import csv
import gzip
import re
from datetime import date
from decimal import Decimal, InvalidOperation
from pathlib import Path

from .store import digest, encode, parse_json

GRAINS = {
    "player_season": ("player",),
    "team_season": ("team",),
    "player_team_season": ("player", "team"),
}
MISSING = {"unknown", "unavailable", "not_tracked", "not_applicable", "withheld"}


def token(value):
    if not isinstance(value, str) or not re.fullmatch(r"[\w.-]+", value):
        raise ValueError(f"Expected stable identifier, got {value!r}")
    return value


def valid_season(season):
    return bool(re.fullmatch(r"\d{4}(?:-\d\d)?", season) and
                ("-" not in season or (int(season[:4]) + 1) % 100 == int(season[-2:])))


def input_rows(file, columns):
    basename = file.name.lower().removesuffix(".gz")
    opener = gzip.open if file.name.lower().endswith(".gz") else open
    with opener(file, "rt", encoding="utf-8-sig", newline="") as stream:
        if basename.endswith(".csv"):
            reader = csv.DictReader(stream, strict=True)
            names = reader.fieldnames or []
            if len(set(names)) != len(names) or not columns <= set(names):
                raise ValueError(f"{file}: duplicate or missing header(s): {columns.difference(names)}")
            for row in reader:
                if None in row or None in row.values():
                    raise ValueError(f"{file}:L{reader.line_num} malformed CSV width")
                yield reader.line_num, row
        elif basename.endswith(".jsonl"):
            for n, line in enumerate(stream, 1):
                if not line.strip():
                    continue
                try:
                    row = parse_json(line, parse_float=Decimal)
                    if not isinstance(row, dict) or not columns <= row.keys():
                        raise ValueError("Expected object with all declared fields (use null for missing)")
                except ValueError as error:
                    raise ValueError(f"{file}:L{n} {error}") from error
                yield n, row
        else:
            raise ValueError(f"{file}: expected .csv or .jsonl, optionally .gz")


def measurement(value, missing):
    if isinstance(value, (bool, list, dict)):
        raise ValueError("Expected a number, null or declared missing marker")
    text = "" if value is None else str(value).strip()
    if text in missing:
        return None, missing[text]
    try:
        number = Decimal(text)
    except InvalidOperation as error:
        raise ValueError(f"Not a numeric value or declared missing marker: {text!r}") from error
    if not number.is_finite() or abs(number.adjusted()) > 100 or len(text) > 128:
        raise ValueError(f"Unsupported numeric value: {text!r}")
    # Decimal text avoids a provider value changing merely because of float conversion.
    canonical = format(number, "f")
    if "." in canonical:
        canonical = canonical.rstrip("0").rstrip(".")
    return "0" if number == 0 else canonical, "observed"


def identify(s, manifest, kind, fields):
    league, season = fields["league"], fields["season"]
    external = fields[kind + "_id"]
    namespace = f"provider:{manifest['provider']}:{kind}:{league}:{season}"
    lookup = f"{league}:{season}:{external}"
    mappings = manifest.get(kind + "s", {})
    # A provider-wide player ID is opt-in; dated overrides handle reused identifiers.
    target = mappings.get(lookup, mappings.get(external) if kind == "player" else None)
    mapped = target is not None
    entity_kind = "franchise" if kind == "team" else "player"
    if mapped:
        if isinstance(target, str):
            entity = entity_kind + ":" + token(target)
            if entity not in s.names:
                raise ValueError(f"Unknown library ID: {entity}; supply an explicit id and name for a new identity")
            label = s.names[entity]
        else:
            label = target["name"].strip()
            if not label:
                raise ValueError(f"Empty crosswalk label for {lookup}")
            entity = s.entity(entity_kind, token(target["id"]), label)
    else:
        label = fields.get(kind + "_name") or external
        entity = s.entity("unresolved", namespace + ":" + external, label)
    existing = s.db.execute("SELECT entity FROM aliases WHERE namespace=? AND value=?",
                            (namespace, external)).fetchone()
    if existing and existing[0] != entity:
        raise ValueError(f"Conflicting crosswalk for {namespace}:{external}")
    s.alias(entity, namespace, external)
    if fields.get(kind + "_name"):
        s.alias(entity, namespace + ":label", fields[kind + "_name"])
    if kind == "team" and mapped:
        s.team_season(entity, season, league, label)
    return entity


def observe(s, spec, path, line, dims, name, metric, raw, missing):
    value, state = measurement(raw, missing)
    grain = encode(dims)
    method, unit = spec["method"], metric["unit"]
    payload = dict(dims, metric=name, unit=unit, method=method, value=value, availability=state)
    key = digest(encode(payload))[:32]
    rid = "stat:" + key
    if s.db.execute("SELECT 1 FROM observations WHERE record=?", (rid,)).fetchone():
        s.origin(rid, path, f"L{line}/{metric['column']}", "duplicate value; additional evidence")
    else:
        subjects = [dims[k] for k in GRAINS[spec["grain"]]]
        labels = [s.names[e] for e in subjects]
        if dims.get("team", "").startswith("franchise:"):
            # Team is last for either team grain. Display the historical name, not the current club.
            labels[-1] = s.db.execute(
                "SELECT team_name FROM team_seasons WHERE league=? AND season=? AND franchise=?",
                (dims["league"], dims["season"], dims["team"])).fetchone()[0]
        title = " / ".join(labels) + f" · {dims['season']} {name} ({unit})"
        status = "unresolved" if any(e.startswith("unresolved:") for e in subjects) else "unverified"
        s.add("stat", key, title, "measurement", status, payload, path, f"L{line}/{metric['column']}",
              tier="external_observation", season=dims["season"], league=dims["league"],
              entities=subjects, transform="declared crosswalk and decimal normalization")
        s.db.execute("INSERT INTO observations VALUES (?,?,?,?,?,?,?)",
                     (rid, grain, method, name, unit, value, state))
        if value is None:
            s.issue("availability", rid, f"{name}: {state} (not a zero)")
        else:
            if (spec["grain"] == "team_season" and dims["phase"] == "regular" and not dims["split"]
                    and method == "season_totals" and unit == "games" and name in ("wins", "losses")):
                standing = "standing:{}:{}:{}".format(
                    dims["league"], dims["season"], dims["team"].removeprefix("franchise:"))
                prior = s.db.execute("SELECT payload FROM records WHERE id=?", (standing,)).fetchone()
                if prior and Decimal(value) != parse_json(prior[0])[name]:
                    s.db.execute("UPDATE records SET status='disputed' WHERE id=?", (rid,))
                    s.link(rid, standing, "competing_observation")
                    s.issue("conflict", rid, f"{name}: differs from {standing}. Original status retained.")
                elif prior:
                    s.link(rid, standing, "also_reported_not_verification")
            peers = s.db.execute("""
                SELECT record FROM observations
                WHERE grain=? AND method=? AND metric=? AND unit=? AND value <> ?
            """, (grain, method, name, unit, value))
            for (other,) in peers:
                s.db.execute("UPDATE records SET status='disputed' WHERE id IN (?,?)", (rid, other))
                s.link(rid, other, "competing_observation")
                s.issue("conflict", rid, f"{title}: differing reported values; see {other}.")
    s.link(rid, "dataset:" + spec["id"], "source_dataset")
    if spec.get("source_url"):
        s.cite(rid, spec["source_url"], spec["provider"], spec["retrieved_on"], role="reported_by")


def ingest_manifest(s, manifest):
    config = "@imports/" + manifest.name
    spec = s.json(config, "Local statistics import recipe", file=manifest)
    key = token(spec["id"])
    token(spec["provider"])
    date.fromisoformat(spec["retrieved_on"])
    if spec.get("source_url") and not spec["source_url"].startswith(("https://", "http://")):
        raise ValueError("Expected a web source URL or omit it for file-only provenance")
    if spec["grain"] not in GRAINS or not spec["method"].strip() or not spec["metrics"]:
        raise ValueError("Declare grain, methodology and at least one metric")
    fields, defaults = spec["fields"], spec.get("defaults", {})
    needed = {"season", "league", "phase"} | {k + "_id" for k in GRAINS[spec["grain"]]}
    allowed = needed | {"split"} | {k + "_name" for k in GRAINS[spec["grain"]]}
    declared = fields.keys() | defaults.keys()
    if not needed <= declared <= allowed or fields.keys() & defaults.keys():
        raise ValueError(f"Expected unambiguous mappings for {sorted(needed)}, optional split and display names")
    missing = {"": "unknown", **spec.get("missing", {})}
    if not set(missing.values()) <= MISSING:
        raise ValueError("Invalid missing-value state or zero treated as missing")
    for marker in missing:
        try:
            if Decimal(marker).is_zero():
                raise ValueError("Zero must not be a missing-value marker")
        except InvalidOperation:
            pass
    file = (manifest.parent / Path(spec["file"]).expanduser()).resolve()
    path = f"@stats/{key}/{file.name}"
    sha = s.register(path, "Declared statistical observations", file=file, metadata={"recipe": config})
    if "sha256" in spec and sha != spec["sha256"]:
        raise ValueError(f"Source hash mismatch: {path}")
    sources = [spec["source_url"]] if spec.get("source_url") else []
    dataset = s.add("dataset", key, spec["provider"] + " · " + spec["method"], "verification",
                    "user_supplied", dict(spec, file_sha256=sha), config, league=None,
                    sources=sources, retrieved=spec["retrieved_on"],
                    author=spec.get("author"), period=spec.get("publication_date"))
    for scope, note in spec.get("season_context", {}).items():
        league, season = scope.split(":")
        if not valid_season(season) or not isinstance(note, dict) or not note:
            raise ValueError("Expected a scoped, non-empty season_context entry: " + scope)
        rid = s.add("season_note", key + ":" + scope, scope + " · " + spec["provider"],
                    "research", "unverified", note, config, "/season_context/" + scope,
                    league=token(league), season=season, tier="provider_context",
                    sources=sources, retrieved=spec["retrieved_on"])
        s.link(rid, dataset, "source_dataset")
    columns = set(fields.values())
    for name, metric in spec["metrics"].items():
        token(name)
        columns.add(metric["column"])
        if not metric["unit"].strip():
            raise ValueError(f"Missing unit for {name}")
    count = 0
    for line, row in input_rows(file, columns):
        count += 1
        values = dict(defaults, **{k: row[column] for k, column in fields.items()})
        if any(not isinstance(v, (str, int, type(None))) or isinstance(v, bool) for v in values.values()):
            raise ValueError(f"{path}:L{line} invalid identifier")
        values = {k: str(v).strip() if v is not None else "" for k, v in values.items()}
        season = values["season"]
        if not all(values[k] for k in needed) or not valid_season(season):
            rid = s.add("quarantine", f"{key}:{line}", f"{path}:L{line}", "unknown", "incomplete",
                        values, path, f"L{line}", league=None, tier="unresolved_row")
            s.issue("missing_input", rid, "Missing identity, league, phase or invalid season. See original row.")
            continue
        token(values["league"])
        dims = {k: values[k] for k in ("league", "season", "phase")}
        dims.update(grain=spec["grain"], split=values.get("split", ""))
        try:
            for kind in GRAINS[spec["grain"]]:
                dims[kind] = identify(s, spec, kind, values)
            for name, metric in spec["metrics"].items():
                observe(s, spec, path, line, dims, name, metric, row[metric["column"]], missing)
        except (KeyError, ValueError) as error:
            raise ValueError(f"{path}:L{line}: {error}") from error
    if count == 0:
        raise ValueError(f"{path}: empty statistical file")


def ingest(s, folder):
    for manifest in sorted(folder.glob("*.json")):
        try:
            ingest_manifest(s, manifest)
        except (KeyError, ValueError, TypeError, AttributeError, csv.Error) as error:
            raise ValueError(f"{manifest}: {error}") from error
