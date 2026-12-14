# Handoff

## Completed
- Built the full tool (config, Steam client, SteamSpy discovery, GG.deals client, SQLite dedup, Markdown notifier, systemd timer). Live run verified; 9 deals found.
- Pushed to https://github.com/DutchProcrastinator/steam-grey-market-deals (public, GPL-3.0).
- Added owned-games cache synced on every run (`storage.py`, `main.py`, README, test). 6 tests pass.

## Current State
- UNCOMMITTED: the owned-games cache change (`src/steam_deals/storage.py`, `src/steam_deals/main.py`, `tests/test_core.py`, `README.md`).
- `deals.db` currently holds 13,860 cached owned games; no reported deals recorded yet (only dry runs).
- No known bugs. Wallpaper Engine appears as a "game" (Steam type); ignorable.

## Next Step
- Commit and push the owned-cache change, then do a first real (non-dry) run and consider enabling the systemd timer.
- Optional: raise `discovery_extra_pages` for a broader pool; add a Discord/Telegram notifier. Files: `config.toml`, `src/steam_deals/notifier.py`.
