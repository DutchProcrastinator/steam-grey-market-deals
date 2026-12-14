"""Steam Web API: vanity resolve + owned games, plus store type check."""
import httpx

API = "https://api.steampowered.com"


def resolve_vanity(client: httpx.Client, key: str, vanity: str) -> str:
    r = client.get(f"{API}/ISteamUser/ResolveVanityURL/v1/", params={"key": key, "vanityurl": vanity})
    r.raise_for_status()
    resp = r.json()["response"]
    if resp.get("success") != 1:
        raise RuntimeError(f"Could not resolve vanity URL {vanity!r}: {resp.get('message')}")
    return resp["steamid"]


def get_owned_appids(client: httpx.Client, key: str, steamid: str) -> set[int]:
    r = client.get(
        f"{API}/IPlayerService/GetOwnedGames/v1/",
        params={"key": key, "steamid": steamid, "include_appinfo": 0, "include_played_free_games": 1},
    )
    r.raise_for_status()
    resp = r.json().get("response", {})
    if "games" not in resp:
        # Private game details return an empty response; refuse to continue, or
        # every owned game would be reported as a deal.
        raise RuntimeError("No owned games returned: is 'Game details' public on the Steam profile?")
    return {g["appid"] for g in resp["games"]}


def is_full_game(client: httpx.Client, appid: int) -> bool:
    """True if the store lists the app as type 'game' (not DLC/software/etc.)."""
    r = client.get("https://store.steampowered.com/api/appdetails", params={"appids": appid, "filters": "basic"})
    r.raise_for_status()
    entry = r.json().get(str(appid), {})
    return bool(entry.get("success")) and entry.get("data", {}).get("type") == "game"
