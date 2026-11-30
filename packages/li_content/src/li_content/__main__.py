"""python -m li_content <url> [<url> ...] [--fetcher public|dummy] [--no-cache]

Holt Autor, Text und Bilder eines oder mehrerer Posts und gibt sie als JSON aus.
"""
import argparse
import json
import logging
import tempfile
from pathlib import Path

from li_content import FETCHERS, enrich
from li_core import SavedItem, activity_id, to_dict


def main() -> None:
    logging.basicConfig(level=logging.INFO, format="%(levelname)s %(message)s")
    ap = argparse.ArgumentParser()
    ap.add_argument("urls", nargs="+")
    ap.add_argument("--fetcher", choices=FETCHERS, default="public")
    ap.add_argument("--no-cache", action="store_true", help="nicht in data/posts schreiben")
    args = ap.parse_args()
    items = [SavedItem(url=u, activity_id=activity_id(u)) for u in args.urls]
    directory = Path(tempfile.mkdtemp()) if args.no_cache else None
    posts = enrich(items, FETCHERS[args.fetcher](), limit=len(items), directory=directory)
    print(json.dumps([to_dict(p) for p in posts], ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
