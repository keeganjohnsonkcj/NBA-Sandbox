"""Read-only adapters for the Redraft pack. Its 2020 rules end at this boundary."""

import re
from collections import defaultdict

from .optional import BEYOND_DRAFT, present
from .store import TEAMS, encode

TI = "data/teams/intelligence"
PLAYERS = "data/players/2020"
REGISTRY = "data/sources/verification-notes.json"


def registry(s):
    taxonomy = f"{TI}/meta/source-quality-taxonomy.json"
    quality = s.json(taxonomy, "Source quality and independence rules")
    s.hubs = set(quality["generic_hub_source_ids"])
    s.add("policy", "source-quality", "Team Intelligence source quality", "guidance",
          "project_policy", quality, taxonomy)
    reg = s.json(REGISTRY, "Source registry and field-level verification")
    s.datasets = reg["datasets"]
    for group in ("factual_sources", "intelligence_sources"):
        for i, src in enumerate(reg[group]):
            sid = src["id"]
            s.db.execute("INSERT INTO sources VALUES (?,?,?)", (sid, src.get("url"), encode(src)))
            status = "background_only" if sid in s.hubs else src.get("url_verification_status", "registered")
            s.add("source", sid, src["name"], "verification", status, src, REGISTRY, f"/{group}/{i}",
                  period=src.get("publication_date"), author=src.get("author"), sources=[sid],
                  retrieved=src.get("accessed_date"), source_role="registry_entry")
    for path, rule in s.datasets.items():
        s.add("verification", path, path, "verification", rule["input_kind"], rule, REGISTRY,
              "/datasets/" + path.replace("/", "~1"), sources=rule.get("source_ids", []),
              source_role="dataset_scope")
    s.add("policy", "verification", "Static pack verification passes", "guidance", "project_policy",
          {k: v for k, v in reg.items() if k not in ("datasets", "factual_sources", "intelligence_sources")},
          REGISTRY)


def access_date(obj):
    match = re.search(r"accessed (\d{4}-\d\d-\d\d)", obj.get("source_notes", ""))
    return obj.get("accessed_date") or (match[1] if match else None)


def franchises(s):
    path = "data/teams/franchise-index.json"
    data = s.json(path, "Modern franchise identities")
    by_id = {slug: code for code, slug in TEAMS.items()}
    for i, team in enumerate(data["teams"]):
        key, name = team["team_id"], team["team_name"]
        eid = s.entity("franchise", key, name)
        s.alias(eid, "nba-sandbox-modern", by_id[key])
        place = "Portland" if key == "portland-trail-blazers" else name.rsplit(" ", 1)[0]
        s.alias(eid, "modern-place", place)
        if key in ("la-clippers", "los-angeles-lakers"):
            s.alias(eid, "modern-place", "Los Angeles")
            s.alias(eid, "modern-place", "LA")
        s.alias(eid, "modern-nickname", name.split()[-1])
        s.add("franchise", key, name, "history", "registry_only", team, path, f"/teams/{i}",
              entities=[eid], sources=s.datasets[path]["source_ids"], tier="identity",
              period="modern Redraft index; not a franchise history")
    if "pending" in data["verification_status"] and s.datasets[path]["verified"]:
        s.issue("conflict", "verification:" + path,
                "Registry marks identity fields reviewed; franchise file still says pending hand verification.")


def draft(s):
    rows = defaultdict(list)
    sources = ["data/reality/2020/actual-draft.json"]
    if present(s.root, BEYOND_DRAFT):
        sources.append(BEYOND_DRAFT)
    else:
        s.issue("missing_resource", None,
                "Committed baseline has actual selections 1–14 only. "
                "Picks 15–60 need data/reality/2020/reality-beyond-rewrite.json.")
    for path in sources:
        data = s.json(path, "Draft-night selections, not eventual rights destinations")
        for i, pick in enumerate(data["picks"]):
            rows[pick["pick_number"]].append((path, i, pick, access_date(data) or access_date(pick)))
    expected = set(range(1, 61)) if BEYOND_DRAFT in sources else set(range(1, 15))
    if set(rows) != expected:
        raise ValueError("Incomplete 2020 draft: expected selections "
                         + ("1 through 60" if expected == set(range(1, 61)) else "1 through 14"))
    for number, group in sorted(rows.items()):
        candidates = {(p["player_id"], p.get("selection_team_id", p.get("team_id")))
                      for _, _, p, _ in group}
        status = "conflict" if len(candidates) > 1 else "reviewed" if all(
            p["verified"] and s.datasets.get(path, {}).get("verified") for path, _, p, _ in group) else "unverified"
        claims = []
        entities = []
        for path, _, p, _ in group:
            team = s.team(p.get("selection_team_id", p.get("team_id")))
            player = s.player(p["player_id"], p["player_name"])
            entities.extend([team, player])
            claim = {"team": team, "player": player, "name": p["player_name"]}
            if claim not in claims:
                claims.append(claim)
        path, i, _, _ = group[0]
        rid = s.add("pick", f"NBA:2020:{number}", f"2020 #{number} · " +
                    " / ".join(dict.fromkeys(c["name"] for c in claims)), "history", status,
                    {"number": number, "round": group[-1][2].get("round", 1), "selections": claims},
                    path, f"/picks/{i}", period="2020-11-18", season="2020-21", tier="draft_selection",
                    entities=entities, transform="reconcile by league, draft year and pick")
        for path, i, p, retrieved in group:
            s.origin(rid, path, f"/picks/{i}", "additional selection record")
            for sid in p.get("source_ids", s.datasets.get(path, {}).get("source_ids", [])):
                s.cite(rid, sid, retrieved=retrieved)
        if status == "conflict":
            s.issue("conflict", rid, "Selection records disagree. No single player/team chosen.")

    path = "data/drafts/2020/picks.json"
    data = s.json(path, "Slot ownership; product flags are not basketball evidence")
    for i, slot in enumerate(data["picks"]):
        number = slot["pick_number"]
        if number not in rows:
            s.issue("coverage", None, f"Slot {number} has no indexed selection record.")
            continue
        rid = f"pick:NBA:2020:{number}"
        s.origin(rid, path, f"/picks/{i}", "slot holder only; not a conveyance or player source")
        for sid in s.datasets[path]["source_ids"]:
            s.cite(rid, sid, retrieved=access_date(data), role="slot_holder")
        selected = rows[number][0][2]
        if slot["team_id"] != selected.get("team_id", selected.get("selection_team_id")):
            s.issue("conflict", rid, "Slot holder differs from draft-night selection: " + slot["team_id"])
        if "PLACEHOLDER" in slot.get("pick_origin_note", ""):
            s.issue("unverified", rid, slot["pick_origin_note"])
    readme = s.root / "data/drafts/README.md"
    if not readme.is_file():
        s.issue("missing_resource", None, "Draft README not present: data/drafts/README.md")
    elif "pending human verification" in readme.read_text():
        s.issue("conflict", "verification:" + path,
                "Draft README says pending; slot metadata and registry describe reviewed holders.")
    return rows


def standings(s):
    reviewed = {}
    for file in sorted((s.root / "data/standings").glob("????-??.json")):
        path = file.relative_to(s.root).as_posix()
        result = s.json(path, "Regular-season W/L, percentage and conference seed")
        season = result["season_id"]
        if file.stem != season:
            raise ValueError(f"Season mismatch in {path}")
        rule = s.datasets.get(path, {})
        verified = (rule.get("verified") is True and result.get("verified") is not False
                    and result["verification_status"] == "baseline-source-backed" and bool(rule.get("source_ids")))
        reviewed[season] = verified
        teams, balance = set(), 0
        for conf, entries in result["conferences"].items():
            for i, row in enumerate(entries):
                team = s.team(row["team_id"])
                teams.add(team)
                s.team_season(team, season)
                rid = s.add("standing", f"NBA:{season}:{row['team_id']}", f"{row['team_name']} · {season}",
                            "measurement", "reviewed" if verified else "provisional",
                            dict(row, conference=conf, games_in_season=result["games_in_season"]),
                            path, f"/conferences/{conf}/{i}", season=season, entities=[team],
                            tier="regular_season", sources=rule.get("source_ids", []),
                            retrieved=access_date(result))
                w, loss = row["wins"], row["losses"]
                balance += w - loss
                if (min(w, loss) < 0 or w + loss != result["games_in_season"] or
                        abs(row["win_pct"] - w / (w + loss)) > .00051 or row["seed"] != i + 1):
                    s.issue("validation", rid, "Check games played, W/L, seed and reported percentage.")
        if not verified:
            s.issue("unverified", "verification:" + path if path in s.datasets else None,
                    f"{season}: {len(teams)} provisional standings, not a verified season.")
        if balance or teams != {"franchise:" + t for t in TEAMS.values()}:
            s.issue("validation", "verification:" + path if path in s.datasets else None,
                    f"{season}: {len(teams)} teams, league wins minus losses = {balance}; check source.")
    path = "data/standings/thresholds.json"
    for i, row in enumerate(s.json(path, "Derived Redraft seeding bands")["seasons"]):
        season = row["season_id"]
        if season not in reviewed:
            s.issue("missing_resource", None, f"Standings season not present: data/standings/{season}.json")
            continue
        s.add("seed_lines", season, f"{season} seed bands", "derived",
              "reviewed_input" if reviewed[season] else "provisional_input",
              row, path, f"/seasons/{i}", season=season, author="Redraft Lab")


def profiles(s, picks):
    path = f"{PLAYERS}/curated-board.json"
    board = s.json(path, "Curated identities, role tags, pre-draft and retrospective model prose")
    for i, row in enumerate(board["players"]):
        key, name = row["player_id"], row["name"]
        where = f"/players/{i}"
        team, player = s.team(row["original_team_id"]), s.player(key, name)
        number = row["original_pick"]
        identity = {k: row[k] for k in s.datasets[path]["verified_fields"]}
        rid = s.add("board", key, name, "history", "reviewed_fields_only", identity, path, where,
                    entities=[player, team], period="2020 draft", season="2020-21",
                    tier="identity", sources=board["identity_source_ids"], retrieved=access_date(row),
                    transform="board identity only; see registry for reviewed field subset")
        pick = f"pick:NBA:2020:{number}"
        if s.db.execute("SELECT 1 FROM records WHERE id=?", (pick,)).fetchone():
            s.link(rid, pick, "selection_reference")
            if not any(p["player_id"] == key and p.get("team_id", p.get("selection_team_id")) ==
                       row["original_team_id"] for _, _, p, _ in picks[number]):
                s.issue("conflict", rid, "Curated identity differs from selection records.")
        else:
            s.issue("coverage", rid, f"No indexed selection for board pick {number}.")
        if "position" not in identity:
            s.add("position", key, f"{name} · {row['position']}", "research", "board_label",
                  row["position"], path, where + "/position", entities=[player], period="2020 board",
                  transform="board fact_fields, outside registry verified_fields")
        for field, frame in (("pre_draft_profile", "reconstructed pre-draft view"),
                             ("real_world_outcome_summary", "retrospective through 2022-23"),
                             ("archetype_tags", "curated role assessment")):
            s.add("profile", key + ":" + field, f"{name} · {field}", "model", "assumption",
                  row[field], path, where + "/" + field, entities=[player, team],
                  period="2020 draft" if field == "pre_draft_profile" else board["horizon"],
                  perspective=frame, author="Redraft Lab")
    for fname, kind in (("archetypes", "archetype"), ("impact-model", "impact"),
                        ("displacement", "displacement")):
        path = f"{PLAYERS}/{fname}.json"
        obj = s.json(path, "Redraft player inputs")
        for i, row in enumerate(obj["players"]):
            pid = row["player_id"]
            player = s.player(pid)
            entities = [player]
            where = f"/players/{i}"
            if kind == "displacement":
                entities += [s.team(row[k]) for k in ("original_team_id", "eventual_team_id", "real_world_team_id")]
                s.add("destination", pid, f"{s.names[player]} · path identifiers", "history",
                      "reviewed_fields_only", {k: row[k] for k in obj["fact_fields"]}, path, where,
                      tier="path_identifiers", period="2020 class, Redraft horizon", entities=entities,
                      sources=s.datasets[path]["source_ids"], source_role="dataset_scope")
                row = {k: v for k, v in row.items() if k not in obj["fact_fields"]}
            s.add(kind, pid, f"{s.names[player]} · {row.get('archetype_label', kind)}", "model",
                  "assumption", row, path, where, entities=entities,
                  period=obj.get("horizon", "2020 class, Redraft horizon"),
                  sources=row.get("sources", []), source_role="background_only", author="Redraft Lab")
    for fname in ("2020/environments", "2020/top3-context", "2020/fit-tags", "timeline-context"):
        path = "data/teams/" + fname + ".json"
        obj = s.json(path, "Redraft team environment, window or fit assumptions")
        for i, row in enumerate(obj["teams"]):
            s.add("team_model", f"{row['team_id']}:{fname.split('/')[-1]}",
                  f"{row['team_name']} · {fname}", "model", "assumption", row, path, f"/teams/{i}",
                  entities=[s.team(row["team_id"])], author="Redraft Lab",
                  period=obj.get("horizon", "2020 draft"), perspective="retrospective" if
                  fname == "timeline-context" else "reconstructed draft setting")
    path = "data/drafts/2020/consensus.json"
    obj = s.json(path, "Contemporary-frame versus retrospective Redraft assumptions")
    for frame in ("at_the_time", "five_year_retrospective"):
        part = obj[frame]
        entities = []
        for key, values in part.items():
            if key in ("top_tier_debate", "risers", "fallers"):
                entities.extend(s.player(v) for v in values)
            if key.startswith("biggest_value_"):
                entities.extend(s.player(v["player_id"]) for v in values)
            if key == "team_grades_summary":
                entities.extend(s.team(v["team_id"]) for v in values)
        s.add("consensus", frame, f"2020 consensus: {frame}", "model", "assumption", part,
              path, "/" + frame, perspective=frame + " (Redraft reconstruction)", period="2020 class",
              entities=entities, sources=part["sources"], source_role="background_only")


def participants(s, row):
    players = list(row.get("players", [])) + list(row.get("related_players", []))
    if "player_id" in row:
        players.append(row["player_id"])
    if "trigger_player_id" in row:
        players.append(row["trigger_player_id"])
    return ([s.player(p) for p in players] + [s.team(t) for t in row.get("teams", [])])


def chains(s):
    path = f"{PLAYERS}/editorial-context.json"
    for i, row in enumerate(s.json(path, "Time-scoped player characterizations and hypotheses")["records"]):
        kind = row["input_kind"]
        layer = {"sourced_characterization": "characterization", "strong_inference": "editorial",
                 "editorial_projection": "alternate"}[kind]
        people = [s.player(row["subject_id"])] if row["subject_type"] == "player" else []
        s.add("context", row["context_id"], row["characterization"], layer, row["review_status"], row,
              path, f"/records/{i}", tier=kind, entities=people + participants(s, row),
              period=f"{row['start_season']} through {row['end_season']}", sources=row["source_ids"])
    path = f"{PLAYERS}/historical-ripples.json"
    for i, row in enumerate(s.json(path, "Model erasure candidates; not historical transactions")["events"]):
        entities = participants(s, row)
        rid = s.add("ripple", row["event_id"], row["title"], "model", "mixed_model_input",
                    {k: v for k, v in row.items() if k != "downstream_inferences"}, path, f"/events/{i}",
                    season=row["season_id"], entities=entities, tier="conditional_erasure",
                    sources=s.datasets[path]["source_ids"], source_role="dataset_scope")
        for j, inference in enumerate(row["downstream_inferences"]):
            child = s.add("consequence", f"{row['event_id']}:{j}", inference["claim"], "alternate",
                          "model_output", inference, path, f"/events/{i}/downstream_inferences/{j}",
                          tier=inference["certainty"], entities=entities, author="Redraft Lab")
            s.link(child, rid, "modeled_from")
    path = f"{PLAYERS}/editorial-event-chains.json"
    for i, row in enumerate(s.json(path, "Conditional Redraft narrative chains")["chains"]):
        entities = participants(s, row)
        rid = s.add("chain", row["chain_id"], row["title"], "alternate", "model_input",
                    {k: v for k, v in row.items() if k != "nodes"}, path, f"/chains/{i}",
                    period=row["time_span_label"], entities=entities, tier=row["terminal_claim_tier"])
        for j, node in enumerate(row["nodes"]):
            # Even a node called "fact" may say "never drafts ... in this rewrite".
            child = s.add("chain_node", node["node_id"], node["claim"], "alternate", "conditional",
                          node, path, f"/chains/{i}/nodes/{j}", tier="rewrite:" + node["claim_tier"],
                          season=node.get("season_id"), period=str(node["year"]), author="Redraft Lab",
                          entities=participants(s, node), sources=node["source_ids"], source_role="background_only")
            s.link(child, rid, "part_of_model")


def ingest(s):
    registry(s)
    franchises(s)
    picks = draft(s)
    standings(s)
    profiles(s, picks)
    chains(s)
