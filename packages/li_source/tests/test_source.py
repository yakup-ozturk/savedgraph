import io
import urllib.error
from datetime import date

from li_core import parse_range
from li_source import DmaSource, DummySource, ManualSource

ALL = parse_range("2000-01-01..2100-01-01")


def test_dummy_returns_items_with_ids():
    items = DummySource().fetch_saved(ALL)
    assert len(items) == 5
    assert all(i.activity_id for i in items)


def test_dummy_filters_by_saved_date():
    recent = DummySource().fetch_saved(parse_range("3m", today=date(2026, 11, 15)))
    assert 0 < len(recent) < 5


def test_manual_source(tmp_path):
    f = tmp_path / "urls.txt"
    f.write_text("# comment\nhttps://www.linkedin.com/feed/update/urn:li:activity:7371234567890123456/ 2026-10-01\n",
                 encoding="utf-8")
    [item] = ManualSource(f).fetch_saved(ALL)
    assert item.activity_id == "7371234567890123456" and item.saved_at == "2026-10-01"


def _fake_api(pages: list[list[dict]]):
    def get(path: str) -> dict:
        start = int(path.rsplit("start=", 1)[1])
        if start >= len(pages):
            raise urllib.error.HTTPError(path, 404, "No data found", {}, io.BytesIO())
        return {"elements": [{"snapshotDomain": "ACTOR_SAVE_ITEM", "snapshotData": pages[start]}]}
    return get


def test_dma_paginates_and_dedupes():
    row = {"savedItem": "https://www.linkedin.com/feed/update/urn:li:activity:7371234567890123456", "CreatedTime": "2026-10-01 14:01:54"}
    other = {"Saved Item Url": "https://www.linkedin.com/feed/update/urn:li:activity:7371234567890123457", "Date Saved": "2026-10-02"}
    items = DmaSource(_fake_api([[row], [row, other]])).fetch_saved(ALL)
    assert [i.saved_at for i in items] == ["2026-10-01T14:01:54", "2026-10-02"]


def test_dma_not_processed_yet_returns_empty():
    assert DmaSource(_fake_api([])).fetch_saved(ALL) == []


def test_expired_token_gives_clear_message():
    import pytest

    def unauthorized(path):
        raise urllib.error.HTTPError(path, 401, "Unauthorized", {}, io.BytesIO())

    with pytest.raises(SystemExit, match="HTTP 401"):
        DmaSource(unauthorized).fetch_saved(ALL)


def test_domain_status():
    from li_source.dma import domain_status
    assert domain_status(get=_fake_api([[{"savedItem": "u1"}, {"savedItem": "u2"}]])).startswith("✅ ready – 2")
    assert domain_status(get=_fake_api([])).startswith("⏳")
