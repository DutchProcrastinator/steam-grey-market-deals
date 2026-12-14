"""GG.deals Prices API: keyshop-only price lookup."""
from dataclasses import dataclass

import httpx

URL = "https://api.gg.deals/v1/prices/by-steam-app-id/"
BATCH = 100


@dataclass
class KeyshopPrice:
    appid: int
    title: str
    current: float
    historical_low: float | None
    url: str


def _num(v) -> float | None:
    try:
        return float(v) if v is not None else None
    except (TypeError, ValueError):
        return None


def parse_response(payload: dict) -> list[KeyshopPrice]:
    out = []
    for appid, entry in (payload.get("data") or {}).items():
        if not entry:
            continue
        prices = entry.get("prices") or {}
        current = _num(prices.get("currentKeyshops"))
        if current is None:
            continue
        out.append(
            KeyshopPrice(
                int(appid), entry.get("title", ""), current,
                _num(prices.get("historicalKeyshops")), entry.get("url", ""),
            )
        )
    return out


def fetch_keyshop_prices(client: httpx.Client, key: str, region: str, appids: list[int]) -> list[KeyshopPrice]:
    results: list[KeyshopPrice] = []
    for i in range(0, len(appids), BATCH):
        batch = appids[i : i + BATCH]
        r = client.get(URL, params={"ids": ",".join(map(str, batch)), "key": key, "region": region})
        if r.status_code == 429:
            raise RuntimeError("GG.deals rate limit hit; try again later")
        r.raise_for_status()
        results.extend(parse_response(r.json()))
    return results
