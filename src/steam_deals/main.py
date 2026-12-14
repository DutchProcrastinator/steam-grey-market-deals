"""CLI entrypoint: find cheap, popular, unowned Steam games on grey-market keyshops."""
import argparse
import sys
from pathlib import Path

import httpx

from . import discovery, ggdeals_client, steam_client
from .config import Config, Secrets, load_config, load_secrets
from .notifier import Deal, Notifier, StdoutNotifier
from .storage import Storage


def near_low(price: float, low: float | None, pct: float) -> bool:
    return low is not None and price <= low * (1 + pct / 100)


def find_deals(client: httpx.Client, cfg: Config, secrets: Secrets, storage: Storage) -> list[Deal]:
    steamid = secrets.steam_id or steam_client.resolve_vanity(client, secrets.steam_api_key, secrets.steam_vanity_url)
    fetched = steam_client.get_owned_appids(client, secrets.steam_api_key, steamid)
    owned, added = storage.sync_owned(fetched)
    print(f"Owned games: {len(fetched)} on Steam, {added} new added to cache ({len(owned)} cached).", file=sys.stderr)
    pool = discovery.fetch_pool(client, cfg.discovery_extra_pages)
    cands = {c.appid: c for c in discovery.filter_candidates(pool, owned, cfg.min_reviews, cfg.min_rating_pct)}
    prices = ggdeals_client.fetch_keyshop_prices(client, secrets.ggdeals_api_key, cfg.region, list(cands))

    deals = []
    for p in sorted(prices, key=lambda p: p.current):
        if p.current > cfg.max_price_eur:
            continue
        if cfg.only_near_low and not near_low(p.current, p.historical_low, cfg.near_low_pct):
            continue
        if not storage.should_report(p.appid, p.current, cfg.cooldown_days):
            continue
        if not steam_client.is_full_game(client, p.appid):
            continue
        c = cands[p.appid]
        deals.append(Deal(p.appid, p.title or c.name, c.rating_pct, c.reviews, p.current, p.historical_low, p.url))
    return deals


def run(cfg: Config, secrets: Secrets, notifier: Notifier, dry_run: bool = False) -> None:
    storage = Storage(cfg.db_path)
    with httpx.Client(timeout=30) as client:
        deals = find_deals(client, cfg, secrets, storage)
    notifier.send(deals)
    if not dry_run:
        for d in deals:
            storage.mark_reported(d.appid, d.title, d.price)


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--config", type=Path, default=Path("config.toml"))
    ap.add_argument("--env", type=Path, default=None, help="path to .env (default: search upward)")
    ap.add_argument("--dry-run", action="store_true", help="don't record deals as reported")
    args = ap.parse_args()
    run(load_config(args.config), load_secrets(args.env), StdoutNotifier(), args.dry_run)


if __name__ == "__main__":
    main()
