import pytest

from li_core import SavedItem
from li_store import Store


@pytest.fixture
def store():
    return Store(":memory:")


def test_add_is_idempotent(store):
    items = [SavedItem(url="u1", activity_id="1", saved_at="2026-10-01"), SavedItem(url="u2", activity_id="2")]
    assert store.add_saved(items) == 2
    assert store.add_saved(items) == 0
    assert store.stats() == {"new": 2}


def test_status_flow(store):
    store.add_saved([SavedItem(url="u1", activity_id="1")])
    store.set_status("1", "written", note_path="Posts/a.md")
    store.add_saved([SavedItem(url="u1", activity_id="1")])  # erneutes Speichern setzt Status nicht zurück
    assert store.status_of("1") == "written"
    assert store.with_status("written") == ["1"]


def test_invalid_status(store):
    with pytest.raises(ValueError):
        store.set_status("1", "fertig")
