from datetime import date, datetime, timezone

import pytest

from li_core import Analysis, Post, activity_id, from_dict, parse_range, posted_at, to_dict
from li_core.ids import make_activity_id


def test_relative_range():
    r = parse_range("3m", today=date(2026, 11, 15))
    assert r.start == date(2026, 8, 17) and r.end == date(2026, 11, 15)


def test_explicit_range_and_contains():
    r = parse_range("2026-08-01..2026-09-30")
    assert r.contains("2026-08-15T10:00:00+00:00")
    assert not r.contains("2026-10-01")
    assert r.contains("")  # fehlendes Datum wird nicht verworfen


def test_invalid_range():
    with pytest.raises(ValueError):
        parse_range("letzte Woche")


@pytest.mark.parametrize("url", [
    "https://www.linkedin.com/posts/max-muster_rag-activity-7371234567890123456-AbCd",
    "https://www.linkedin.com/feed/update/urn:li:activity:7371234567890123456/",
])
def test_activity_id(url):
    assert activity_id(url) == "7371234567890123456"


def test_posted_at_roundtrip():
    when = datetime(2026, 9, 12, 8, 0, tzinfo=timezone.utc)
    assert posted_at(make_activity_id(when)).startswith("2026-09-12T08:00")


def test_model_roundtrip_ignores_unknown_keys():
    post = Post(activity_id="1", url="u", images=["a.jpg"])
    assert from_dict(Post, {**to_dict(post), "neu": 1}) == post
    assert from_dict(Analysis, {"activity_id": "1", "title": "t", "summary": "s"}).currency_status == "unklar"
