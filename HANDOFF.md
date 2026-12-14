# Handoff

## Completed
- Built the full tool (config, Steam client, SteamSpy discovery, GG.deals client, SQLite dedup, Markdown notifier). Pushed to https://github.com/DutchProcrastinator/steam-grey-market-deals (public, GPL-3.0).
- Owned-games cache synced on every run (6 tests pass).
- This session: tuned `config.toml`: `only_near_low = true`, `near_low_pct = 25`, `discovery_extra_pages = 2` (run takes ~2.5 min).
- Did the first real (non-dry) run: 87 deals recorded in `deals.db`; an immediate dry run reported "No new deals today" (cooldown works).

## Current State
- Working tree clean after the commit; everything pushed.
- No known bugs. Wallpaper Engine appears as a "game"; the user wants to keep it.
- systemd timer deliberately NOT enabled yet (user will say when).

## Next Step
- Optional: add a Discord/Telegram notifier (implement `Notifier.send(deals)` in `src/steam_deals/notifier.py`, wire in `src/steam_deals/main.py`).
- When the user is happy with the output, enable the systemd timer.
