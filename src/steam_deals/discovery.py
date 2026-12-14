"""Candidate discovery via SteamSpy + review filtering."""
import time
from dataclasses import dataclass

import httpx

SPY = "https://steamspy.com/api.php"


@dataclass
class Candidate:
    appid: int
    name: str
    positive: int
    negative: int

    @property
    def reviews(self) -> int:
        return self.positive + self.negative

    @property
    def rating_pct(self) -> float:
        return 100 * self.positive / self.reviews if self.reviews else 0.0


def fetch_pool(client: httpx.Client, extra_pages: int = 0) -> dict[int, Candidate]:
    requests = [{"request": "top100in2weeks"}, {"request": "top100forever"}]
    requests += [{"request": "all", "page": p} for p in range(extra_pages)]
    pool: dict[int, Candidate] = {}
    for i, params in enumerate(requests):
        if i:
            time.sleep(60 if params["request"] == "all" else 1)  # SteamSpy rate limits
        r = client.get(SPY, params=params, timeout=60)
        r.raise_for_status()
        for appid, g in r.json().items():
            pool[int(appid)] = Candidate(
                int(appid), g.get("name", ""), int(g.get("positive", 0)), int(g.get("negative", 0))
            )
    return pool


def filter_candidates(
    pool: dict[int, Candidate], owned: set[int], min_reviews: int, min_rating_pct: float
) -> list[Candidate]:
    return [
        c
        for c in pool.values()
        if c.appid not in owned and c.reviews >= min_reviews and c.rating_pct >= min_rating_pct
    ]
