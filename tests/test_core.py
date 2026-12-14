from steam_deals.discovery import Candidate, filter_candidates
from steam_deals.ggdeals_client import parse_response
from steam_deals.main import near_low
from steam_deals.notifier import Deal, render_markdown
from steam_deals.storage import Storage


def test_filter_candidates():
    pool = {
        1: Candidate(1, "ok", 900, 100),
        2: Candidate(2, "few reviews", 90, 5),
        3: Candidate(3, "bad", 500, 500),
        4: Candidate(4, "owned", 900, 100),
    }
    assert [c.appid for c in filter_candidates(pool, {4}, 1000, 80)] == [1]


def test_parse_response_keyshops_only():
    payload = {"success": True, "data": {
        "1": {"title": "A", "url": "u1", "prices": {"currentKeyshops": "4.50", "historicalKeyshops": "3.99", "currentRetail": "20"}},
        "2": {"title": "B", "url": "u2", "prices": {"currentKeyshops": None, "currentRetail": "5"}},
        "3": None,
    }}
    res = parse_response(payload)
    assert len(res) == 1 and res[0].current == 4.5 and res[0].historical_low == 3.99


def test_near_low():
    assert near_low(4.0, 3.9, 10) and not near_low(5.0, 3.9, 10) and not near_low(1, None, 10)


def test_dedup(tmp_path):
    s = Storage(str(tmp_path / "t.db"))
    assert s.should_report(1, 5.0, 30, now=0)
    s.mark_reported(1, "A", 5.0, now=0)
    day = 86400
    assert not s.should_report(1, 5.0, 30, now=10 * day)
    assert s.should_report(1, 4.0, 30, now=10 * day)   # price dropped
    assert s.should_report(1, 5.0, 30, now=31 * day)   # cooldown over


def test_markdown():
    out = render_markdown([Deal(1, "A|B", 90, 1234, 4.5, None, "http://x")])
    assert "A/B" in out and "90% (1,234)" in out and "n/a" in out


def test_sync_owned(tmp_path):
    s = Storage(str(tmp_path / "t.db"))
    assert s.sync_owned({1, 2}) == ({1, 2}, 2)
    assert s.sync_owned({2, 3}) == ({1, 2, 3}, 1)  # cache keeps earlier games
