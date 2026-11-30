"""Bilder eines Posts in den Vault laden: <assets>/<activity_id>_<n>.<ext>; vorhandene Dateien werden übersprungen."""
import logging
import mimetypes
import urllib.request
from pathlib import Path, PurePosixPath
from urllib.parse import urlparse

from li_core import Post

log = logging.getLogger(__name__)
USER_AGENT = "Mozilla/5.0 (Windows NT 10.0; Win64; x64)"
EXTENSIONS = {"image/jpeg": ".jpg", "image/png": ".png", "image/gif": ".gif", "image/webp": ".webp"}


def _extension(url: str, content_type: str) -> str:
    if ext := EXTENSIONS.get(content_type.split(";")[0].strip()):
        return ext
    suffix = PurePosixPath(urlparse(url).path).suffix.lower()
    return suffix if suffix in EXTENSIONS.values() else ".jpg"


def download_images(post: Post, assets_dir: Path, rel_prefix: str = "Assets/linkedin") -> list[str]:
    """Gibt Pfade relativ zum Vault zurück (für Obsidian-Links). Fehler bei einzelnen Bildern brechen nicht ab."""
    assets_dir.mkdir(parents=True, exist_ok=True)
    result = []
    for n, url in enumerate(post.images, start=1):
        existing = sorted(assets_dir.glob(f"{post.activity_id}_{n}.*"))
        if existing:
            result.append(f"{rel_prefix}/{existing[0].name}")
            continue
        try:
            req = urllib.request.Request(url, headers={"User-Agent": USER_AGENT})
            with urllib.request.urlopen(req, timeout=30) as r:
                data = r.read()
                content_type = r.headers.get("Content-Type", "") or mimetypes.guess_type(url)[0] or ""
        except Exception as e:  # noqa: BLE001 – ein kaputtes Bild soll den Lauf nicht stoppen
            log.warning("Bild %s von %s nicht geladen: %s", n, post.activity_id, e)
            continue
        name = f"{post.activity_id}_{n}{_extension(url, content_type)}"
        (assets_dir / name).write_bytes(data)
        result.append(f"{rel_prefix}/{name}")
    return result
