"""SQLite deduplication: remember what was reported and at which price."""
import sqlite3
import time


class Storage:
    def __init__(self, path: str):
        self.db = sqlite3.connect(path)
        self.db.execute(
            "CREATE TABLE IF NOT EXISTS reported ("
            "appid INTEGER PRIMARY KEY, title TEXT, price REAL, reported_at REAL)"
        )
        self.db.execute("CREATE TABLE IF NOT EXISTS owned (appid INTEGER PRIMARY KEY)")

    def sync_owned(self, fetched: set[int]) -> tuple[set[int], int]:
        """Add newly fetched owned appids to the cache. Returns (all cached, number added)."""
        cached = {r[0] for r in self.db.execute("SELECT appid FROM owned")}
        missing = fetched - cached
        self.db.executemany("INSERT INTO owned VALUES (?)", [(a,) for a in missing])
        self.db.commit()
        return cached | missing, len(missing)

    def should_report(self, appid: int, price: float, cooldown_days: int, now: float | None = None) -> bool:
        row = self.db.execute("SELECT price, reported_at FROM reported WHERE appid=?", (appid,)).fetchone()
        if row is None:
            return True
        last_price, at = row
        now = time.time() if now is None else now
        return price < last_price or now - at >= cooldown_days * 86400

    def mark_reported(self, appid: int, title: str, price: float, now: float | None = None) -> None:
        self.db.execute(
            "INSERT OR REPLACE INTO reported VALUES (?,?,?,?)",
            (appid, title, price, time.time() if now is None else now),
        )
        self.db.commit()
