"""Backs up all memberChangeLogs events to data/changelog/<id>.json (LinkedIn keeps them for 28 days only).

Usage: python scripts/fetch_changelog.py   (run at least weekly)
"""
from _common import DATA, dma_get, log, read_json, write_json

OUT = DATA / "changelog"
STATE = OUT / "_state.json"
COUNT = 50  # API maximum
MAX_PAGES = 100


def main() -> None:
    state = read_json(STATE, {})
    start_time = state.get("last_processed_at")
    saved = 0
    latest = start_time or 0
    for page in range(MAX_PAGES):
        query = f"memberChangeLogs?q=memberAndApplication&count={COUNT}&start={page * COUNT}"
        if start_time:
            query += f"&startTime={start_time}"  # inclusive -> the last event comes again and is deduplicated by id
        events = dma_get(query).get("elements", [])
        for ev in events:
            path = OUT / f"{ev['id']}.json"
            if not path.exists():
                write_json(path, ev)
                saved += 1
            latest = max(latest, ev.get("processedAt", 0))
        if len(events) < COUNT:
            break
    write_json(STATE, {"last_processed_at": latest or None})
    log.info("%d new changelog events saved -> %s", saved, OUT)


if __name__ == "__main__":
    main()
