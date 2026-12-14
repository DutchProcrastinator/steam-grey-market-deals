# steam-grey-market-deals

Daily finder for cheap, well-reviewed Steam games on **grey-market keyshops** (G2A, Kinguin, Eneba, Instant Gaming, … via [GG.deals](https://gg.deals/api/)) that you don't own yet. Official retail prices are ignored.

## How it works
1. Every run first fetches your owned games (Steam Web API) and adds any missing ones to the local SQLite cache.
2. Builds a candidate pool from SteamSpy (top 100 recent/all-time, optionally more pages) filtered by review count and % positive.
3. Looks up `currentKeyshops` / `historicalKeyshops` on GG.deals in batches of 100.
4. Filters by max price (and optionally "near historical low"), checks the app is a full game (not DLC/software), skips anything reported within the cooldown unless the price dropped, and prints a Markdown table.

## Setup
```bash
python3 -m venv .venv && .venv/bin/pip install -e .
cp .env.example .env   # fill in STEAM_API_KEY, GGDEALS_API_KEY, STEAM_VANITY_URL
$EDITOR config.toml
.venv/bin/steam-deals --dry-run
```
Your Steam profile's **Game details** must be public, otherwise the run aborts.

## Scheduling
Cron: `0 9 * * * cd /path/to/steam-grey-market-deals && .venv/bin/steam-deals`
Or use the units in `systemd/` (edit the paths, copy to `~/.config/systemd/user/`, `systemctl --user enable --now steam-deals.timer`).

## Extending
Implement `Notifier.send(deals)` in `notifier.py` (Discord, Telegram, email) and pass it to `run()`.

## Notes
- The GG.deals API reports prices per region; keys' region locks aren't exposed, so check the GG.deals link before buying.
- Tests: `.venv/bin/pytest`.

License: GPL-3.0
