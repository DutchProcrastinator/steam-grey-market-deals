"""Settings: secrets from .env, filters from config.toml."""
import os
import tomllib
from pathlib import Path

from dotenv import load_dotenv
from pydantic import BaseModel


class Config(BaseModel):
    max_price_eur: float = 10.0
    min_reviews: int = 1000
    min_rating_pct: float = 80.0
    region: str = "nl"
    cooldown_days: int = 30
    only_near_low: bool = False
    near_low_pct: float = 10.0
    discovery_extra_pages: int = 0
    db_path: str = "deals.db"


class Secrets(BaseModel):
    steam_api_key: str
    ggdeals_api_key: str
    steam_vanity_url: str = ""
    steam_id: str = ""


def load_config(path: Path) -> Config:
    with open(path, "rb") as f:
        return Config(**tomllib.load(f))


def load_secrets(env_path: Path | None = None) -> Secrets:
    load_dotenv(env_path)
    try:
        return Secrets(
            steam_api_key=os.environ["STEAM_API_KEY"],
            ggdeals_api_key=os.environ["GGDEALS_API_KEY"],
            steam_vanity_url=os.environ.get("STEAM_VANITY_URL", ""),
            steam_id=os.environ.get("STEAM_ID", ""),
        )
    except KeyError as e:
        raise SystemExit(f"Missing {e.args[0]} in environment/.env")
