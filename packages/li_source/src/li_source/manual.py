from pathlib import Path

from li_core import SavedItem, TimeRange, activity_id, config
from li_source.base import filter_range


class ManualSource:
    """Liest URLs aus einer Textdatei (eine pro Zeile, optional '<url> <speicherdatum>')."""

    def __init__(self, path: Path | None = None):
        self.path = path or config.data_dir() / "manual_urls.txt"

    def fetch_saved(self, time_range: TimeRange) -> list[SavedItem]:
        if not self.path.exists():
            return []
        items = []
        for line in self.path.read_text(encoding="utf-8").splitlines():
            if not line.strip() or line.startswith("#"):
                continue
            url, _, saved_at = line.strip().partition(" ")
            items.append(SavedItem(url=url, saved_at=saved_at.strip(), activity_id=activity_id(url)))
        return filter_range(items, time_range)
