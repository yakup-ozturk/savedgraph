"""python -m li_source --source dummy|dma|manual --range 3m"""
import argparse
import json
import logging

from li_core import parse_range, to_dict
from li_source import SOURCES, get_source


def main() -> None:
    logging.basicConfig(level=logging.INFO, format="%(levelname)s %(message)s")
    ap = argparse.ArgumentParser()
    ap.add_argument("--source", choices=SOURCES, default="dummy")
    ap.add_argument("--range", default="3m")
    args = ap.parse_args()
    items = get_source(args.source).fetch_saved(parse_range(args.range))
    print(json.dumps([to_dict(i) for i in items], ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
