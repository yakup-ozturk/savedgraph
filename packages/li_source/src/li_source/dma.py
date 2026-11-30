"""LinkedIn Member Data Portability API (EU/DMA). Domain ACTOR_SAVE_ITEM = gespeicherte Posts (Datum + URL)."""
import json
import logging
import urllib.error
import urllib.request
from collections.abc import Callable

from li_core import SavedItem, TimeRange, activity_id, config
from li_source.base import filter_range

log = logging.getLogger(__name__)

API = "https://api.linkedin.com/rest"
VERSION = "202312"  # DMA-Endpunkte akzeptieren nur diese Version (andere -> 426)
MAX_PAGES = 200


def dma_get(path: str) -> dict:
    req = urllib.request.Request(f"{API}/{path}", headers={
        "Authorization": f"Bearer {config.env('LI_ACCESS_TOKEN')}",
        "LinkedIn-Version": VERSION,
    })
    with urllib.request.urlopen(req, timeout=30) as r:
        return json.load(r)


def snapshot_rows(domain: str, get: Callable[[str], dict] = dma_get) -> list[dict]:
    """Alle Seiten einer Domain; eine 404 bedeutet Seitenende bzw. 'noch nicht verarbeitet'."""
    rows: list[dict] = []
    for start in range(MAX_PAGES):
        try:
            data = get(f"memberSnapshotData?q=criteria&domain={domain}&start={start}")
        except urllib.error.HTTPError as e:
            if e.code == 404:
                break
            raise
        for el in data.get("elements", []):
            rows.extend(el.get("snapshotData", []))
    return rows


def _pick(row: dict, known: str, *needles: str) -> str:
    """Bekanntes Feld (Stand 2026-11), sonst tolerant per Teilstring – falls LinkedIn Feldnamen ändert."""
    if row.get(known):
        return str(row[known])
    for key, value in row.items():
        if value and any(n in key.lower() for n in needles):
            return str(value)
    return ""


def parse_rows(rows: list[dict]) -> list[SavedItem]:
    """ACTOR_SAVE_ITEM-Zeilen: {'savedItem': '<url>', 'CreatedTime': '2026-11-15 14:01:54'}."""
    items: dict[str, SavedItem] = {}
    for row in rows:
        url = _pick(row, "savedItem", "url", "link", "item")
        if url and url not in items:
            saved_at = _pick(row, "CreatedTime", "date", "time").replace(" ", "T")
            items[url] = SavedItem(url=url, saved_at=saved_at, activity_id=activity_id(url))
    return list(items.values())


class DmaSource:
    def __init__(self, get: Callable[[str], dict] = dma_get):
        self.get = get

    def fetch_saved(self, time_range: TimeRange) -> list[SavedItem]:
        items = parse_rows(snapshot_rows("ACTOR_SAVE_ITEM", self.get))
        if not items:
            log.info("ACTOR_SAVE_ITEM: noch nicht verarbeitet (No data found)")
        return filter_range(items, time_range)
