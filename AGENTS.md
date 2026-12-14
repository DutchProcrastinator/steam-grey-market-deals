# steam-grey-market-deals

Python 3.11+ CLI (`steam-deals`) that finds cheap, well-reviewed, unowned Steam games on grey-market keyshops via GG.deals. License: GPL-3.0-or-later.

## Layout
- `src/steam_deals/`: `main.py` (orchestration), `steam_client.py`, `discovery.py` (SteamSpy), `ggdeals_client.py`, `storage.py` (SQLite), `notifier.py`, `config.py`.
- Secrets in `.env` (gitignored), filters in `config.toml`, state in `deals.db` (gitignored).

## Commands
- Setup: `python3 -m venv .venv && .venv/bin/pip install -e '.[dev]'`
- Test: `.venv/bin/pytest`
- Run: `.venv/bin/steam-deals [--dry-run]`

## Rules
- Keyshop prices only (`currentKeyshops` / `historicalKeyshops`); never use retail prices.
- Each run first syncs owned games into the `owned` cache table (add-only), then searches.
- Abort if the owned-games response is empty (private profile), or everything looks like a deal.
- Dedup: skip a game within `cooldown_days` unless its price dropped. `--dry-run` doesn't record reports.
- Only SteamSpy's top-100 lists are searched unless `discovery_extra_pages` > 0 (1 req/min each).
- Extend output by implementing `Notifier.send(deals)`.
