"""python -m li_media <activity_id> [--out DIR]   – lädt die Bilder eines gecachten Posts (data/posts/<id>.json)."""
import argparse
import logging
from pathlib import Path

from li_content import load_cached
from li_core import config
from li_media import download_images


def main() -> None:
    logging.basicConfig(level=logging.INFO, format="%(levelname)s %(message)s")
    ap = argparse.ArgumentParser()
    ap.add_argument("activity_id")
    ap.add_argument("--out", type=Path, default=None, help="Standard: <Vault>/Assets/linkedin")
    args = ap.parse_args()
    post = load_cached(args.activity_id)
    if not post:
        raise SystemExit(f"Kein gecachter Post {args.activity_id} – erst li_content ausführen")
    out = args.out or config.vault_dir() / "Assets" / "linkedin"
    for path in download_images(post, out):
        print(path)


if __name__ == "__main__":
    main()
