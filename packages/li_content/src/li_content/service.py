"""Reichert SavedItems mit Inhalt an – mit Datei-Cache und Pause zwischen echten Abrufen."""
import json
import logging
import random
import time
from pathlib import Path
from typing import Protocol

from li_core import Post, SavedItem, config, from_dict, to_dict

log = logging.getLogger(__name__)


class Fetcher(Protocol):
    def fetch_post(self, item: SavedItem) -> Post | None: ...


def cache_dir() -> Path:
    return config.data_dir() / "posts"


def load_cached(activity_id: str, directory: Path | None = None) -> Post | None:
    path = (directory or cache_dir()) / f"{activity_id}.json"
    return from_dict(Post, json.loads(path.read_text(encoding="utf-8"))) if path.exists() else None


def save_cached(post: Post, directory: Path | None = None) -> None:
    directory = directory or cache_dir()
    directory.mkdir(parents=True, exist_ok=True)
    (directory / f"{post.activity_id}.json").write_text(json.dumps(to_dict(post), ensure_ascii=False, indent=2), encoding="utf-8")


def enrich(items: list[SavedItem], fetcher: Fetcher, *, limit: int = 10, pause: tuple[float, float] = (5, 10),
           directory: Path | None = None) -> list[Post]:
    """Gibt alle Posts zurück (Cache + neu geholt). Fehlschläge werden nicht gecacht -> nächster Lauf versucht erneut."""
    posts, fetched = [], 0
    for item in items:
        if cached := load_cached(item.activity_id, directory):
            posts.append(cached)
            continue
        if fetched >= limit:
            continue
        if fetched and pause[1] > 0:
            time.sleep(random.uniform(*pause))
        fetched += 1
        post = fetcher.fetch_post(item)
        if post is None:
            log.warning("Kein Inhalt für %s", item.url)
            continue
        save_cached(post, directory)
        posts.append(post)
    log.info("%d Posts (%d neu abgerufen)", len(posts), fetched)
    return posts
