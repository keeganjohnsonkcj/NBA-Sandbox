"""Team research: preserve the contributor's tier without upgrading a source or activating a seed."""

import json

from .redraft import TI, participants
from .store import TEAMS, clean_key


def citation_status(s, rid, ids):
    if not set(ids).difference(s.hubs):
        s.issue("source_gap", rid, "Only generic or absent references. Needs specific evidence.")
        s.db.execute("UPDATE records SET status='needs_specific_source' WHERE id=?", (rid,))


def team_profile(s, path, obj, index):
    fields = obj["identity"]
    key = fields["team_id"]
    team = s.team(key)
    profile = {k: v for k, v in fields.items() if k not in (
        "public_roster_priorities", "team_identity_style", "locker_room_foundation")}
    for k in ("activation_note", "notes", "coverage_dimensions", "major_gaps"):
        profile[k] = obj.get(k)
    rid = s.add("intelligence", key, fields["team_name"] + " · 2020 starting state",
                "research", fields["research_depth"], profile, path, "/identity", tier="mixed_context",
                entities=[team], period=fields["coverage_start"] + " through " + fields["coverage_end"],
                perspective="retrospective reconstruction of 2020 draft environment")
    if index["research_depth"] != fields["research_depth"] or index["timeline_event_count"] != len(obj["timeline_events"]):
        s.issue("conflict", rid, "Research index and team file disagree on depth or event count.")
    for gap in dict.fromkeys(fields["major_gaps"] + obj["major_gaps"] + index["major_gaps"]):
        s.issue("research_gap", rid, gap)
    for player in fields["core_players_2020"]:
        if player.endswith("-era-context"):
            s.issue("identity", rid, f"Context token, not a confirmed roster identity: {player}")
        else:
            s.mention(rid, [s.player(player)], "core_2020_not_roster")
    for role, names in (("coach_2020", [fields["coach_2020"]]),
                        ("decision_maker_2020", fields["decision_makers_2020"])):
        for entry in names:
            if "/" in entry or "-era-context" in entry:
                s.issue("identity", rid, f"Composite staff reference left unresolved: {entry}")
                continue
            name = entry.split(" (")[0]
            s.mention(rid, [s.entity("staff", clean_key(name), name)], role)
    parts = [(f"public_roster_priorities/{i}", p) for i, p in enumerate(fields["public_roster_priorities"])]
    parts += [(k, fields[k]) for k in ("team_identity_style", "locker_room_foundation")]
    for part, item in parts:
        tier = item["claim_tier"]
        layer = "characterization" if tier == "sourced_characterization" else "editorial"
        child = s.add("team_view", key + ":" + part, item["text"], layer, "as_authored", item,
                      path, "/identity/" + part, tier=tier, period="2020 draft environment",
                      perspective="retrospective", entities=[team], sources=item["source_ids"])
        s.link(child, rid, "team_research")
        citation_status(s, child, item["source_ids"])
    return team


def human_context(s, team, path, i, row):
    subject = row["subject"]
    who = s.team(subject) if subject in TEAMS.values() else s.player(subject)
    parts = {
        "source_said": ("characterization", "sourced_characterization"),
        "multi_source_agreement": ("research", "synthesis"),
        "brain_inference": ("editorial", "inference"),
        "editorial_projection": ("alternate", "projection"),
        "cannot_safely_conclude": ("unknown", "limit"),
    }
    shared = {k: v for k, v in row.items() if k not in parts}
    for field, (layer, tier) in parts.items():
        if not row.get(field):
            continue
        rid = s.add("human_context", row["context_id"] + ":" + field, row[field], layer,
                    "as_authored", dict(shared, text=row[field]), path, f"/human_context/{i}/{field}",
                    period=f"{row['start_season']} through {row['end_season']}", tier=tier,
                    entities=[team, who], sources=row["source_ids"],
                    source_role="citation" if field == "source_said" else "context_only")
        if field == "source_said":
            citation_status(s, rid, row["source_ids"])


def ingest(s):
    path = TI + "/index.json"
    index = s.json(path, "Coverage and depth cross-check (not a second team corpus)")["teams"]
    if {row["team_id"] for row in index} != set(TEAMS.values()):
        raise ValueError("Incomplete Team Intelligence index")
    for item in index:
        path = f"{TI}/teams/{item['team_id']}.json"
        obj = s.json(path, "Franchise research, inactive seeds and evidence gaps")
        if item["team_id"] != obj["identity"]["team_id"]:
            raise ValueError(f"Team file identity mismatch: {path}")
        team = team_profile(s, path, obj, item)
        for i, row in enumerate(obj["timeline_events"]):
            # Some authored "facts" include interpretation or approximate timeline anchors.
            # This is a claim about an event, not another verified transaction.
            layer = "research" if row["claim_tier"] == "fact" else "characterization"
            rid = s.add("timeline", row["event_id"], row["description"], layer, "as_authored",
                        row, path, f"/timeline_events/{i}", tier=row["claim_tier"],
                        season=row["season_id"], period=row["date"], perspective="corpus timeline anchor",
                        entities=participants(s, row), sources=row["source_ids"])
            s.mention(rid, [team], "file_team")
            citation_status(s, rid, row["source_ids"])
            for sid in row.get("dependency_source_ids", []):
                s.cite(rid, sid, role="dependency_note_only")
        for i, row in enumerate(obj["human_context"]):
            human_context(s, team, path, i, row)
        for i, row in enumerate(obj["reactions"]):
            rid = s.add("reaction", row["reaction_id"], row["paraphrase"], "characterization",
                        "as_authored", row, path, f"/reactions/{i}", entities=participants(s, row),
                        sources=row["source_ids"], author=row["author_or_person"],
                        retrieved=row["access_date"], period=row["publication_date"],
                        perspective=row["reaction_timing"], tier="reported_reaction")
            s.mention(rid, [team], "file_team")
            citation_status(s, rid, row["source_ids"])
        for i, row in enumerate(obj["hinges"]):
            entities = [s.team(t) for t in row["teams_reached"]] + [s.player(p) for p in row["players_reached"]]
            rid = s.add("hinge", row["hinge_id"], row["broken_path"], "editorial",
                        row["lead_eligibility"], row, path, f"/hinges/{i}", entities=entities,
                        sources=row["source_ids"], tier=row["terminal_claim_tier"], source_role="context_only")
            s.mention(rid, [team], "file_team")
        for i, row in enumerate(obj["story_seeds"]):
            rid = s.add("seed", row["seed_id"], row["summary"], "editorial", row["status"],
                        row, path, f"/story_seeds/{i}", tier="seed:" + row["claim_tier"],
                        entities=participants(s, row))
            s.mention(rid, [team], "file_team")
    path = f"{TI}/meta/world-versus-nerds.json"
    for i, row in enumerate(s.json(path, "Paired contemporary disagreements versus hindsight")["rows"]):
        rid = s.add("contrast", row["contrast_id"], row["contrast_id"], "research", row["status"],
                    row, path, f"/rows/{i}", tier=row["contrast_kind"], entities=participants(s, row),
                    period=row["comparable_time_period"], perspective=row["contrast_kind"])
        for lane in ("mainstream", "film_analytics_or_scouting"):
            for source in row[lane + "_source_ids"]:
                s.cite(rid, source, role=lane)
        if row.get("remaining_gaps"):
            s.issue("research_gap", rid, row["remaining_gaps"])
    connect_references(s)


def connect_references(s):
    """Materialize authored references for navigation only. None goes into routes."""
    query = """SELECT id,payload FROM records WHERE kind IN
               ('timeline','hinge','seed','reaction','chain_node') ORDER BY id"""
    for rid, payload in s.db.execute(query):
        row = json.loads(payload)
        refs = [("timeline", e, "discusses") for e in row.get("event_ids", [])]
        refs.extend(("timeline", e, "corpus_downstream_only") for e in row.get("downstream_event_ids", []))
        refs.extend(("timeline", n["event_id"], "hinge_reference") for n in row.get("causal_nodes", []))
        refs.extend(("hinge", h, "seed_reference") for h in row.get("hinge_ids", []))
        refs.extend(("context", c, "model_context") for c in row.get("context_ids", []))
        if row.get("required_prior_event_id"):
            refs.append(("timeline", row["required_prior_event_id"], "corpus_prior_only"))
        if row.get("required_prior"):
            refs.append(("chain_node", row["required_prior"], "model_prior_only"))
        for kind, key, relation in refs:
            target = f"{kind}:{key}"
            if s.db.execute("SELECT 1 FROM records WHERE id=?", (target,)).fetchone():
                s.link(rid, target, relation)
            else:
                s.issue("unresolved_reference", rid, target)
    for first, second in [
        ("bkn-harden-arrival-2021", "hou-harden-exit-2021"),
        ("min-towns-gobert-2022", "uta-gobert-traded-2022"),
        ("gsw-klay-leaves-2024", "dal-klay-arrival-2024"),
        ("ind-hali-acquired-2022", "sac-hali-sabonis-trade-2022"),
    ]:
        s.link("timeline:" + first, "timeline:" + second, "other_club_account")
