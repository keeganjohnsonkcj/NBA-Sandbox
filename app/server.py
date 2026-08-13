#!/usr/bin/env python3
"""
Minimal local server for Redraft Lab: 2020.

Serves static UI + JSON APIs that call the existing headless Python logic.
No live APIs. No external LLM. No accounts.
"""

from __future__ import annotations

import json
import sys
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from typing import Any, Dict
from urllib.parse import urlparse

REPO_ROOT = Path(__file__).resolve().parents[1]
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

from logic.redraft2020 import (  # noqa: E402
    build_timeline_report_from_scenario,
    get_assumption_manifesto,
    load_data_pack,
)
from logic.redraft2020.mock_report import build_source_status  # noqa: E402
from logic.redraft2020.report_schema import HORIZON  # noqa: E402
from logic.redraft2020.scenario_landscape import (  # noqa: E402
    default_landscape_path,
    load_scenario_landscape,
)

STATIC_DIR = Path(__file__).resolve().parent / "static"
CHAOS_POOL_PATH = Path(__file__).resolve().parent / "chaos_pool.json"
DEFAULT_HOST = "127.0.0.1"
DEFAULT_PORT = 8765


def load_chaos_pool() -> Dict[str, Any]:
    """Hand-curated Chaos button pool. Inspectable JSON; not a ranking engine."""
    return json.loads(CHAOS_POOL_PATH.read_text(encoding="utf-8"))


def _scenario_landscape_payload() -> Dict[str, Any]:
    """Attach the Python-owned landscape artifact when present."""
    path = default_landscape_path()
    if not path.exists():
        return {
            "landscape_version": None,
            "meta": {
                "missing": True,
                "path": str(path.relative_to(REPO_ROOT)),
                "notes": [
                    "Scenario Landscape has not been built yet. "
                    "Run: python3 tools/build_scenario_landscape.py"
                ],
            },
            "insights": [],
        }
    return load_scenario_landscape(path)


def bootstrap_payload() -> Dict[str, Any]:
    pack = load_data_pack()
    editable = []
    for n in (1, 2, 3):
        slot = pack.pick_slot(n)
        real = pack.reality(n)
        editable.append(
            {
                "pick_number": n,
                "team_id": slot["team_id"],
                "team_name": slot["team_name"],
                "real_player_id": real["player_id"],
                "real_player_name": real["player_name"],
            }
        )
    readonly = []
    for n in range(4, 15):
        slot = pack.pick_slot(n)
        real = pack.reality(n)
        readonly.append(
            {
                "pick_number": n,
                "team_id": slot["team_id"],
                "team_name": slot["team_name"],
                "player_id": real["player_id"],
                "player_name": real["player_name"],
            }
        )
    board = [
        {
            "player_id": p["player_id"],
            "name": p["name"],
            "position": p.get("position"),
            "original_pick": p.get("original_pick"),
            "archetype_tags": p.get("archetype_tags") or [],
            "verified": bool(p.get("verified")),
        }
        for p in sorted(
            pack.curated_players.values(),
            key=lambda row: (row.get("original_pick") or 999, row["name"]),
        )
    ]
    # Famous forks inside Interesting Scenarios — emotional hooks, not landscape extremes.
    # Each selection triplet is a valid cached Top 3 key.
    presets = [
        {
            "id": "ball-to-minnesota",
            "label": "Ball to Minnesota",
            "hook": "What if Minnesota took Ball?",
            "blurb": "LaMelo at 1, Ant to Golden State, Wiseman to Charlotte.",
            "pick_line": "Ball → Ant → Wiseman",
            "selections": [
                {"pick_number": 1, "player_id": "lamelo-ball", "player_name": "LaMelo Ball"},
                {
                    "pick_number": 2,
                    "player_id": "anthony-edwards",
                    "player_name": "Anthony Edwards",
                },
                {
                    "pick_number": 3,
                    "player_id": "james-wiseman",
                    "player_name": "James Wiseman",
                },
            ],
        },
        {
            "id": "warriors-skip-wiseman",
            "label": "Warriors skip Wiseman",
            "hook": "What if Golden State didn’t fall to Wiseman?",
            "blurb": "Ant still goes 1; the Warriors take Ball instead.",
            "pick_line": "Ant → Ball → Wiseman",
            "selections": [
                {
                    "pick_number": 1,
                    "player_id": "anthony-edwards",
                    "player_name": "Anthony Edwards",
                },
                {"pick_number": 2, "player_id": "lamelo-ball", "player_name": "LaMelo Ball"},
                {
                    "pick_number": 3,
                    "player_id": "james-wiseman",
                    "player_name": "James Wiseman",
                },
            ],
        },
        {
            "id": "later-stars-top3",
            "label": "Later stars go Top 3",
            "hook": "What if Bane, Haliburton, and Maxey went 1–2–3?",
            "blurb": "The real mid-lottery stars jump the board — value ripped from later homes.",
            "pick_line": "Bane → Hali → Maxey",
            "selections": [
                {"pick_number": 1, "player_id": "desmond-bane", "player_name": "Desmond Bane"},
                {
                    "pick_number": 2,
                    "player_id": "tyrese-haliburton",
                    "player_name": "Tyrese Haliburton",
                },
                {"pick_number": 3, "player_id": "tyrese-maxey", "player_name": "Tyrese Maxey"},
            ],
        },
    ]
    return {
        "ui_title": "Redraft Lab: 2020",
        "subtitle": "Alternate-history NBA sandbox",
        "generator": "deterministic_mock_v1",
        "horizon": HORIZON,
        "editable_picks": editable,
        "readonly_picks": readonly,
        "curated_board": board,
        "presets": presets,
        "featured_forks": presets,
        "chaos_pool": load_chaos_pool(),
        "assumptions": get_assumption_manifesto()["statements"],
        "pack_verification_status": pack.pack_meta.get(
            "verification_status",
            "enriched-pending-hand-verification",
        ),
        "source_status": build_source_status(pack),
        "prediction_disclaimer": (
            "Static local sandbox. Plausible timelines — not exact season predictions."
        ),
        "scenario_landscape": _scenario_landscape_payload(),
    }


class Handler(BaseHTTPRequestHandler):
    server_version = "RedraftLab2020/0.1"

    def log_message(self, fmt: str, *args: Any) -> None:
        sys.stderr.write("%s - %s\n" % (self.address_string(), fmt % args))

    def _send(self, code: int, body: bytes, content_type: str) -> None:
        self.send_response(code)
        self.send_header("Content-Type", content_type)
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(body)

    def _send_json(self, code: int, payload: Dict[str, Any]) -> None:
        raw = json.dumps(payload, indent=2).encode("utf-8")
        self._send(code, raw, "application/json; charset=utf-8")

    def do_GET(self) -> None:  # noqa: N802
        path = urlparse(self.path).path
        if path == "/api/bootstrap":
            try:
                self._send_json(200, bootstrap_payload())
            except Exception as exc:  # noqa: BLE001
                self._send_json(500, {"ok": False, "errors": [str(exc)]})
            return

        if path in {"/", "/index.html"}:
            return self._serve_static("index.html", "text/html; charset=utf-8")
        if path == "/app.css":
            return self._serve_static("app.css", "text/css; charset=utf-8")
        if path in {"/app.js", "/api-adapter.js"}:
            return self._serve_static(
                path.lstrip("/"), "application/javascript; charset=utf-8"
            )

        self._send_json(404, {"ok": False, "errors": ["Not found"]})

    def do_POST(self) -> None:  # noqa: N802
        path = urlparse(self.path).path
        if path != "/api/report":
            self._send_json(404, {"ok": False, "errors": ["Not found"]})
            return
        length = int(self.headers.get("Content-Length") or 0)
        try:
            raw = self.rfile.read(length) if length else b"{}"
            payload = json.loads(raw.decode("utf-8") or "{}")
        except json.JSONDecodeError:
            self._send_json(400, {"ok": False, "errors": ["Invalid JSON body"]})
            return

        selections = payload.get("selections")
        if not isinstance(selections, list):
            self._send_json(
                400,
                {"ok": False, "errors": ["Body must include selections: [...]"]},
            )
            return

        scenario = {
            "scenario_id": payload.get("scenario_id") or "ui-top3",
            "mode": "top3",
            "year": 2020,
            "selections": selections,
        }
        try:
            envelope = build_timeline_report_from_scenario(scenario)
        except Exception as exc:  # noqa: BLE001
            self._send_json(500, {"ok": False, "errors": [str(exc)]})
            return

        status = 200 if envelope.get("ok") else 400
        self._send_json(status, envelope)

    def _serve_static(self, name: str, content_type: str) -> None:
        path = STATIC_DIR / name
        if not path.exists():
            self._send_json(404, {"ok": False, "errors": [f"Missing {name}"]})
            return
        self._send(200, path.read_bytes(), content_type)


def main() -> int:
    host = DEFAULT_HOST
    port = DEFAULT_PORT
    if len(sys.argv) > 1:
        port = int(sys.argv[1])
    server = ThreadingHTTPServer((host, port), Handler)
    url = f"http://{host}:{port}/"
    print(f"Redraft Lab: 2020 — local demo")
    print(f"Open: {url}")
    print("Ctrl+C to stop")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\nStopped.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
