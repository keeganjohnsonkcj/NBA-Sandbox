# Offline collectors

These scripts are **not part of the app**. They exist so a human can pull raw data
locally, review it, and hand-curate it into `data/`.

## Hard boundary

- `app/` and `logic/` must never import `nba_api`, `sportsipy`, `requests`, or `pandas`.
- The running app **and** the offline export read only static JSON from `data/` (export embeds a snapshot).
- `logic/tests/test_knowledge_layer.py` / offline boundary tests enforce the runtime import ban.

## Workflow

1. Run a collector locally: `python3 tools/collectors/nba_api_starter.py`
2. Read the output yourself. Do not pipe it straight into `data/`.
3. Hand-write the curated fields into the relevant `data/**.json` file.
4. Update `data/sources/verification-notes.json` with the dataset entry and
   flip `verified` only after a human citation pass.

## Rate limits

`sportsipy_starter.py` throttles itself to stay under Sports Reference's
~20 requests/minute ceiling. `nba_api_starter.py` sets browser-like headers
because `stats.nba.com` blocks default Python user agents. Respect both.

## Dependencies

Collector dependencies live in `requirements-collectors.txt`. The app itself has
no third-party dependencies and runs on the Python standard library.
