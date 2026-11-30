import json
from importlib.resources import files

from li_core import SavedItem, TimeRange, activity_id, from_dict
from li_source.base import filter_range


class DummySource:
    """Liefert die Beispiel-Posts aus fixtures/dummy_saved.json (offline, für Tests und Demos)."""

    def fetch_saved(self, time_range: TimeRange) -> list[SavedItem]:
        raw = json.loads(files("li_source").joinpath("fixtures/dummy_saved.json").read_text(encoding="utf-8"))
        items = [from_dict(SavedItem, r) for r in raw]
        for item in items:
            item.activity_id = item.activity_id or activity_id(item.url)
        return filter_range(items, time_range)
