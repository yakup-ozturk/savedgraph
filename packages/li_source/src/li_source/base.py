from typing import Protocol

from li_core import SavedItem, TimeRange


class Source(Protocol):
    """Jede Quelle liefert gespeicherte Posts im Zeitraum (gefiltert nach Speicherdatum)."""

    def fetch_saved(self, time_range: TimeRange) -> list[SavedItem]: ...


def filter_range(items: list[SavedItem], time_range: TimeRange) -> list[SavedItem]:
    return [i for i in items if time_range.contains(i.saved_at)]
