"""Editorial material is useful evidence of judgment, not a historical verification pass."""

import re

from .investigations import document
from .optional import HEROES, TASTE as TASTE_PATH, present
from .redraft import TI
from .store import digest

CAL = TI + "/calibration"
RAW = CAL + "/human-responses-v1.1.1-raw.md"
TASTE = "taste/TASTE.md"
# Only these reviewed passages in this mixed-author draft. Never infer a new personal
# opinion from a newly added paragraph, or treat a starter-kit rule as a verdict.
ANNOTATED_DRAFT = "524dcdcabba1fac72d72860156a2601118760222f73fda44aa5e71ce2d70a423"
NOTES = [(7, 7), (13, 13), (17, 17), (21, 21), (26, 26), (30, 30),
         (34, 38), (42, 42), (46, 46), (50, 50), (53, 53)]


def taste(s):
    if not present(s.root, TASTE_PATH):
        s.issue("missing_resource", None, "Taste notes not present: " + TASTE_PATH)
        return
    text = s.text(TASTE, "Mixed AI proposals and personal annotations")
    doc = document(s, TASTE, "editorial", "mixed_draft", text=text)
    if digest(text) != ANNOTATED_DRAFT:
        s.issue("attribution", doc, "Changed mixed-author draft: review passages before assigning personal authorship.")
        return
    lines = text.splitlines(keepends=True)
    prompts = [i for i, line in enumerate(lines, 1) if re.match(r"\d+\. \*\*", line)]
    for i, (first, last) in enumerate(NOTES):
        title = f"Taste · annotation {i+1}" if i < len(prompts) else "Keegan’s closing question"
        rid = s.add("annotation", str(i+1), title, "personal", "draft_annotation",
                    "".join(lines[first-1:last]), TASTE, f"L{first}-L{last}",
                    author="Keegan", tier="verbatim_note", transform="pinned verbatim passage")
        if i < len(prompts):
            loc = prompts[i]
            rule = s.add("proposal", str(i+1), lines[loc-1].strip(), "editorial", "draft",
                         lines[loc-1], TASTE, f"L{loc}", author="AI draft", tier="proposed_taste_rule")
            s.link(rid, rule, "responds_to_not_approval")


def calibration(s):
    text = s.text(RAW, "Keegan's unedited calibration archive")
    document(s, RAW, "personal", "verbatim_archive", text=text, author="Keegan (responses)")
    path = CAL + "/normalized-results-v1.1.1.json"
    normalized = s.json(path, "Normalization, invalid prompts and paste warnings")
    lines = text.splitlines(keepends=True)
    starts = {int(m[1]): i for i, line in enumerate(lines)
              if (m := re.match(r"^(?:```)?Scenario #(\d+)\s*:", line))}
    if set(starts) != set(range(1, 9)):
        raise ValueError(f"{RAW}: check scenario boundaries")
    for group in ("scenarios", "direct_comparisons"):
        for i, obj in enumerate(normalized[group]):
            key = obj.get("scenario_id") or obj["comparison_id"]
            if group == "scenarios":
                number = int(key.split("-s")[-1])
                first = starts[number]
                last = next(j for j in range(first + 1, len(lines)) if lines[j].startswith("Missing angle"))
            else:
                first = lines.index("```text\n") + 1
                last = next(j for j in range(first, len(lines)) if lines[j].startswith("```")) - 1
            body = "".join(lines[first:last+1])
            status = "paste_warning" if obj["raw_contamination"] else obj["status"]
            raw = s.add("response", key, f"Keegan · {key}", "personal", status, body, RAW,
                        f"L{first+1}-L{last+1}", tier="verbatim_response", author="Keegan",
                        period="preserved 2026-08-11", transform="verbatim block including original errors")
            norm = s.add("calibration", key, f"Normalized · {key}", "derived", obj["status"], obj,
                         path, f"/{group}/{i}", tier="interpretation_of_response")
            s.link(norm, raw, "interprets")
            for entry in obj["board"]:
                for rid in (norm, raw):
                    s.mention(rid, [s.team(entry["drafting_team_id"]), s.player(entry["alternate_player_id"])],
                              "prompt_board_not_endorsement")
            if obj["raw_contamination"]:
                s.issue("calibration", raw, "Normalized archive flags pasted text; not a clean ranking.")
            if obj.get("invalid_reason"):
                s.issue("calibration", raw, obj["invalid_reason"])
    path = CAL + "/pairwise-preferences-v1.json"
    for i, pref in enumerate(s.json(path, "Engine-facing pairwise rule; not the raw opinion")["preferences"]):
        rid = s.add("preference", pref["preference_id"], pref["preference_id"], "model", pref["status"],
                    pref, path, f"/preferences/{i}", tier="editorial_rule")
        for comparison in normalized["direct_comparisons"]:
            if comparison["pairwise_preference_id"] == pref["preference_id"]:
                s.link(rid, "response:" + comparison["comparison_id"], "derived_from")
    path = CAL + "/evidence-matrix-v1.json"
    clusters = {"haliburton_removal": ["tyrese-haliburton"], "edwards_removal": ["anthony-edwards"],
                "gsw_replacing_wiseman": ["james-wiseman", "desmond-bane"], "avdija_at_charlotte": ["deni-avdija"]}
    for i, entry in enumerate(s.json(path, "Calibration evidence matrix and falsifiers")["rows"]):
        subjects = [s.player(p) for p in clusters[entry["cluster"]]]
        s.add("matrix", entry["link_id"], entry["claim"], "alternate", entry["activation"], entry,
              path, f"/rows/{i}", tier="rewrite:" + entry["claim_tier"], entities=subjects,
              sources=entry["source_ids"], source_role="context_only")
    path = CAL + "/fixtures-v1.1.1.json"
    fixtures = s.json(path, "Calibration test cases and exclusions")
    s.add("fixture_set", "calibration", "Regression boards, not verdicts", "model", "fixture", fixtures, path)


def evaluations(s):
    path = HEROES
    if present(s.root, path):
        golden = s.json(path, "Frozen deterministic front pages")
        for i, row in enumerate(golden["cases"]):
            s.add("hero", row["id"], row["id"], "alternate", "frozen_example", row, path, f"/cases/{i}",
                  author="deterministic_mock_v1", tier="model_output", period=golden["captured_on"],
                  entities=[s.player(pid) for pid in row["picks"]])
    else:
        s.issue("missing_resource", None, "Frozen Redraft heroes not present: " + path)
    path = "data/generated/redraft2020/lead-story-calibration-labels.json"
    report = s.json(path, "Unique provisional editorial labels, not a generated fact source")
    sample = report["source_report"]
    if sample != "data/generated/redraft2020/lead-story-calibration.json":
        raise ValueError("Unexpected editorial report location")
    samples = s.json(sample, "Board keys only to identify reviewed samples", treatment="reference")
    boards = {row["id"]: (i, row["selections"]) for i, row in enumerate(samples)}
    for i, row in enumerate(report["labels"]):
        index, picks = boards[row["id"]]
        entities = [s.player(v.split(" ", 1)[1]) for v in picks]
        rid = s.add("evaluation", row["id"], f"{row['id']} · {row['verdict']}", "editorial",
                    report["status"], dict(row, board=picks), path, f"/labels/{i}", entities=entities,
                    tier="AI_review", author=report["reviewer"], period=report["reviewed_on"])
        s.origin(rid, sample, f"/{index}/selections", "reviewed board only; no generated results imported")
    s.add("evaluation_notes", "lead-story", "Lead story review: reasoning and limitations", "editorial",
          report["status"], {k: v for k, v in report.items() if k != "labels"}, path, author=report["reviewer"])


def ingest(s):
    taste(s)
    calibration(s)
    evaluations(s)
    for file, field in (("reaction-taxonomy", None), ("story-patterns", "patterns")):
        path = f"{TI}/meta/{file}.json"
        data = s.json(path, "Team Intelligence internal editorial vocabulary")
        if field is None:
            s.add("policy", file, file, "guidance", "project_policy", data, path)
        else:
            for i, row in enumerate(data[field]):
                s.add("pattern", row["pattern_id"], row["label"], "guidance", "project_policy",
                      row, path, f"/{field}/{i}")
    for path, layer, status in [
        ("data/pack-meta.json", "verification", "pack_manifest"),
        ("data/standings/seasons.json", "verification", "standings_manifest"),
        (TI + "/source-intake/watchlist.json", "research", "intake_only"),
        ("app/chaos_pool.json", "model", "curation_only"),
    ]:
        obj = s.json(path, "Project policy and scope")
        s.add("manifest", path, path, layer, status, obj, path)
