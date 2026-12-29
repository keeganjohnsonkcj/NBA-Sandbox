"""Financial observations stay on their published basis. Only the existing calculator does math."""

import re
from datetime import date

from .optional import FINANCE, skip
from .store import digest, encode

RULES = "knowledge/cap-rules/season-thresholds.json"
CONTRACTS = "knowledge/contracts/haliburton-contracts.csv"
CALCULATOR = "tools/cap_calculator.py"
BOOKS = ("knowledge/contracts/team-payrolls.json", "knowledge/contracts/step5-team-payrolls.json")
EVENTS = ("knowledge/transactions/haliburton-cap-events.json", "knowledge/transactions/step5-cap-events.json")
CASE_INPUT = "scenarios/haliburton-never-traded/cap-inputs.json"
TITLES = {
    "haliburton-sabonis-2022": "Sacramento / Indiana · Haliburton and Sabonis",
    "siakam-2024": "Indiana acquires Pascal Siakam",
    "bane-2025": "Orlando acquires Desmond Bane from Memphis",
    "lowry-2021": "Miami / Toronto · Kyle Lowry sign-and-trade",
}


def payrolls(s, limits):
    calc = s.calc
    seen = {}
    for path in BOOKS:
        for i, book in enumerate(s.json(path, "Payroll snapshots, not transaction-date books")):
            calc.require_sources(book)
            season, code = book["season"], book["team"]
            key = f"{code}:{season}"
            team = s.team(code)
            s.team_season(team, season)
            if key in seen:
                if seen[key] == book:
                    s.origin("payroll:" + key, path, f"/{i}", "duplicate snapshot")
                    continue
                s.issue("conflict", "payroll:" + key, "Additional snapshot; compare date and basis: " + path)
                key += ":" + digest(encode(book))[:16]
            seen[key] = book
            rid = s.add("payroll", key, f"{code} {season} · {book['basis']}", "measurement",
                        "transcribed", book, path, f"/{i}", season=season, tier="provider_snapshot",
                        sources=book["sources"], retrieved=book["retrieved_on"], entities=[team])
            room = calc.summarize_book(book, limits[season])["room"]
            derived = s.add("room", key, f"{code} {season} · payroll comparison", "derived",
                            "reference_only", room, CALCULATOR, "summarize_book", season=season,
                            entities=[team], transform="provider room or compatible threshold minus total")
            s.link(derived, rid, "input")
            s.link(derived, "threshold:" + season, "input")
            for line, value in room.items():
                if value["status"] == "unknown":
                    s.issue("missing_basis", derived, f"{line}: no compatible payroll basis for {code} {season}")


def transactions(s):
    calc = s.calc
    for path in EVENTS:
        for key, row in s.json(path, "Trade participants and reported contract amounts").items():
            calc.require_sources(row)
            date.fromisoformat(row["date"])
            players = [leg["player_id"] for leg in row["legs"]]
            if not players or len(players) != len(set(players)):
                raise ValueError(f"Missing or duplicate participant: {key}")
            trade_year = re.search(r"trade occurred in (\d{4}-\d\d)", row["salary_basis"])
            season = trade_year[1] if trade_year else row["season"]
            values = {k: v for k, v in row.items() if k in ("date", "draft_assets")}
            values["participants"] = [{k: leg[k] for k in ("player_id", "from", "to")} for leg in row["legs"]]
            rid = s.add("transaction", key, TITLES.get(key, key), "history", "cited", values, path, "/" + key,
                        tier="recorded_exchange", period=row["date"], season=season,
                        sources=row["sources"], retrieved=row["retrieved_on"],
                        transform="named transfers only; not necessarily the entire package")
            for i, leg in enumerate(row["legs"]):
                if type(leg["amount"]) is not int or leg["amount"] <= 0:
                    raise ValueError(f"Invalid event amount in {key}: leg {i}")
                player = s.player(leg["player_id"])
                sender, recipient = s.team(leg["from"]), s.team(leg["to"])
                s.move(rid, player, sender, recipient)
                leg_id = s.add("trade_hit", key + ":" + leg["player_id"],
                               f"{s.names[player]} · {leg['from']} to {leg['to']} · {row['salary_basis']}",
                               "measurement", "transcribed", dict(leg, basis=row["salary_basis"],
                               transaction_season=season), path, f"/{key}/legs/{i}", season=row["season"],
                               period=row["date"], tier="reported_cap_hit", entities=[player, sender, recipient],
                               sources=row["sources"], retrieved=row["retrieved_on"])
                s.link(leg_id, rid, "amount_basis_for")
            if "prior_leg" in row:
                note = s.add("financial_note", key, f"{key} · prior leg and matching assumptions",
                             "research", "conditional", {k: row[k] for k in ("prior_leg", "compare_without")},
                             path, "/" + key, season=season, sources=row["sources"],
                             retrieved=row["retrieved_on"], tier="mixed_context")
                s.link(note, rid, "matching_context")
            codes = sorted({leg[side] for leg in row["legs"] for side in ("from", "to")})
            for code in codes:
                result = calc.transaction_comparison(row, code)
                comparison = s.add("comparison", f"{key}:{code}", f"{code} · {key} named hits only",
                                   "derived", "conditional", result, CALCULATOR, "transaction_comparison",
                                   season=row["season"], period=row["date"], entities=[s.team(code)],
                                   tier="listed_contracts_not_legality", sources=row["sources"],
                                   retrieved=row["retrieved_on"], transform="existing calculator; excludes later moves")
                s.link(comparison, rid, "input")
                s.mention(comparison, [s.player(leg["player_id"]) for leg in result["legs"]], "named_hit")


def ingest(s):
    if skip(s, "Finance pack", FINANCE):
        return
    from tools import cap_calculator as calc

    s.calc = calc
    s.register(CALCULATOR, "Existing calculator; transformation, not an independent source")
    s.register(CONTRACTS, "Contract schedules including alternate accounting bases")
    s.register(RULES, "League lines by season and applicable rule")
    limits, _, contracts, _ = calc.load_data(s.root)
    for season, row in limits.items():
        rid = s.add("threshold", season, season + " · league limits", "measurement", "transcribed",
                    row, RULES, "/" + season, season=season, sources=row["sources"],
                    retrieved=row["retrieved_on"], tier="published_limits")
        if row.get("expanded_matching"):
            rule = row["expanded_matching"]
            s.cite(rid, rule["source_url"], retrieved=rule["retrieved_on"], role="matching_rule")
    for line, ((pid, season, schedule), row) in enumerate(contracts.items(), 2):
        key = pid + ":" + schedule
        player = s.player(pid)
        contract = s.entity("schedule", key, f"{s.names[player]} · {schedule}")
        rid = s.add("contract", f"{key}:{season}", f"{s.names[contract]} · {season}", "measurement",
                    "transcribed", row, CONTRACTS, f"L{line}", entities=[player, contract],
                    tier="schedule_not_team_book", season=season, sources=[row["source_url"]],
                    retrieved=row["retrieved_on"], transform="cap_calculator.load_data; blank amounts = null")
        if row["cap_hit"] is None or (row["option"] and not row["option_exercised_on"]):
            s.issue("missing_input", rid, "Unrecorded cap hit or option exercise date; not zero.")
    payrolls(s, limits)
    transactions(s)
    if CASE_INPUT not in s.files and not (s.root / CASE_INPUT).is_file():
        s.issue("missing_resource", None, "Haliburton cap-input plan not present: " + CASE_INPUT)
        return
    if "haliburton-never-traded" not in s.cases:
        s.issue("missing_resource", None, "Haliburton case missing; cap-input plan not attached.")
        return
    calc = s.calc
    plan = s.json(CASE_INPUT, "Unresolved financial prerequisites in the Haliburton branch")
    case = s.cases["haliburton-never-traded"]
    for i, move in enumerate(plan["later_moves"]):
        calc.require_sources(move)
        rid = s.add("cap_need", clean_move(move), move["move"], "unknown", "open", move,
                    CASE_INPUT, f"/later_moves/{i}", period=move["date"], season=move["season"],
                    tier="alternate_inputs", entities=[case, s.team(move["team"])],
                    sources=[move["source_url"]], retrieved=move["retrieved_on"])
        s.issue("missing_input", rid, move["needs"])
        if move.get("matching_event"):
            s.link(rid, "transaction:" + move["matching_event"], "historical_comparison")
        if move.get("base_comparison"):
            b = move["base_comparison"]
            for field in ("before", "after"):
                s.link(rid, f"contract:{b['player_id']}:{b[field]}:{move['season']}", field)
    if not plan["alternate_full_books"]:
        s.issue("missing_input", "case:haliburton-never-traded", "No complete alternate payroll books.")


def clean_move(move):
    return f"{move['team']}:{move['date']}:{digest(move['move'])[:10]}"
