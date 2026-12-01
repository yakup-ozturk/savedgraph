"""LinkedIn Member Data Portability API (EU/DMA). Domain ACTOR_SAVE_ITEM = saved posts (date + URL)."""
import json
import logging
import urllib.error
import urllib.request
from collections.abc import Callable

from li_core import SavedItem, TimeRange, activity_id, config
from li_source.base import filter_range

log = logging.getLogger(__name__)

API = "https://api.linkedin.com/rest"
VERSION = "202312"  # DMA endpoints only accept this version (others -> 426)
MAX_PAGES = 200


def dma_get(path: str) -> dict:
    req = urllib.request.Request(f"{API}/{path}", headers={
        "Authorization": f"Bearer {config.env('LI_ACCESS_TOKEN')}",
        "LinkedIn-Version": VERSION,
    })
    with urllib.request.urlopen(req, timeout=30) as r:
        return json.load(r)


def snapshot_rows(domain: str, get: Callable[[str], dict] = dma_get) -> list[dict]:
    """All pages of a domain; a 404 means end of pages or 'not processed yet'."""
    rows: list[dict] = []
    for start in range(MAX_PAGES):
        try:
            data = get(f"memberSnapshotData?q=criteria&domain={domain}&start={start}")
        except urllib.error.HTTPError as e:
            if e.code == 404:
                break
            if e.code == 401:
                raise SystemExit("LinkedIn API: access token missing, invalid or expired (HTTP 401) – "
                                 "generate a new one and put it into .env, see docs/linkedin-api.md") from None
            raise
        for el in data.get("elements", []):
            rows.extend(el.get("snapshotData", []))
    return rows


def domain_status(domain: str = "ACTOR_SAVE_ITEM", get: Callable[[str], dict] = dma_get) -> str:
    """Queries only page 0 – enough to tell 'ready' apart from 'not processed yet'."""
    try:
        data = get(f"memberSnapshotData?q=criteria&domain={domain}&start=0")
    except urllib.error.HTTPError as e:
        if e.code == 404:
            return "⏳ not available yet – LinkedIn is still processing your data, try again later"
        if e.code == 401:
            return "❌ access token missing, invalid or expired – generate a new one (see docs/linkedin-api.md)"
        return f"❌ HTTP {e.code}"
    n = sum(len(el.get("snapshotData", [])) for el in data.get("elements", []))
    return f"✅ ready – {n} saved posts on the first page"


def _pick(row: dict, known: str, *needles: str) -> str:
    """Known field name (as of 2026-11), otherwise a tolerant substring match in case LinkedIn renames fields."""
    if row.get(known):
        return str(row[known])
    for key, value in row.items():
        if value and any(n in key.lower() for n in needles):
            return str(value)
    return ""


def parse_rows(rows: list[dict]) -> list[SavedItem]:
    """ACTOR_SAVE_ITEM rows: {'savedItem': '<url>', 'CreatedTime': '2026-11-15 14:01:54'}."""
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
            log.info("ACTOR_SAVE_ITEM: not processed yet (No data found)")
        return filter_range(items, time_range)
