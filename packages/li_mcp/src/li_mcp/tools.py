"""Tool-Logik ohne MCP-Abhängigkeit (separat testbar). server.py registriert diese Funktionen als MCP-Tools."""
from li_content import FETCHERS, enrich, load_cached
from li_content.service import save_cached
from li_core import SavedItem, activity_id, config, parse_range, to_dict
from li_media import download_images
from li_source import get_source


def list_saved(time_range: str = "3m", source: str = "dma") -> list[dict]:
    items = get_source(source).fetch_saved(parse_range(time_range))
    return [{**to_dict(i), "cached": load_cached(i.activity_id) is not None} for i in items]


def get_post(url_or_id: str, fetcher: str = "public") -> dict:
    act = activity_id(url_or_id) or url_or_id
    if cached := load_cached(act):
        return to_dict(cached)
    url = url_or_id if url_or_id.startswith("http") else f"https://www.linkedin.com/feed/update/urn:li:activity:{act}/"
    posts = enrich([SavedItem(url=url, activity_id=act)], FETCHERS[fetcher](), limit=1)
    return to_dict(posts[0]) if posts else {"error": f"Kein Inhalt für {url} gefunden (nicht öffentlich?)"}


def download_media(activity_id_: str) -> dict:
    post = load_cached(activity_id_)
    if not post:
        return {"error": "Post nicht im Cache – zuerst li_get_post aufrufen"}
    post.local_images = download_images(post, config.vault_dir() / "Assets" / "linkedin")
    save_cached(post)
    return {"activity_id": activity_id_, "local_images": post.local_images, "vault": str(config.vault_dir())}
