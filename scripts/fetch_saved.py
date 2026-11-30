"""Holt gespeicherte Posts (Domain ACTOR_SAVE_ITEM) und schreibt sie dedupliziert nach data/saved_items.json.

Aufruf: python scripts/fetch_saved.py
"""
import urllib.error

from _common import DATA, dma_get, log, read_json, write_json

OUT = DATA / "saved_items.json"
MAX_PAGES = 200


def pick(row: dict, *needles: str) -> str:
    """Erstes Feld, dessen Name einen der Begriffe enthält (Feldnamen der Domain sind nicht dokumentiert)."""
    for key, value in row.items():
        if any(n in key.lower() for n in needles) and value:
            return str(value)
    return ""


def fetch_all() -> list[dict]:
    rows: list[dict] = []
    for start in range(MAX_PAGES):
        try:
            data = dma_get(f"memberSnapshotData?q=criteria&domain=ACTOR_SAVE_ITEM&start={start}")
        except urllib.error.HTTPError as e:
            if e.code == 404:  # Seitenende bzw. Domain noch nicht verarbeitet
                break
            raise
        for el in data.get("elements", []):
            rows.extend(el.get("snapshotData", []))
    return rows


def main() -> None:
    rows = fetch_all()
    if not rows:
        log.info("ACTOR_SAVE_ITEM: noch nicht verarbeitet (No data found) – später erneut versuchen")
        return
    existing = {i["url"]: i for i in read_json(OUT, [])}
    new = 0
    for row in rows:
        url = pick(row, "url", "link")
        if not url or url in existing:
            continue
        existing[url] = {"url": url, "saved_at": pick(row, "date", "time"), "raw": row}
        new += 1
    write_json(OUT, list(existing.values()))
    log.info("%d Einträge von der API, %d neu, %d gesamt -> %s", len(rows), new, len(existing), OUT)


if __name__ == "__main__":
    main()
