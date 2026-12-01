"""Parse the public post view (no login/cookie): JSON-LD preferred, og: meta tags as fallback."""
import html
import json
import logging
import re
import urllib.error
import urllib.request

from li_core import Post, SavedItem, posted_at

log = logging.getLogger(__name__)
USER_AGENT = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/130.0 Safari/537.36"
POST_TYPES = ("SocialMediaPosting", "DiscussionForumPosting", "Article")
# Login/landing page instead of the post (login wall): author/text are generic LinkedIn strings.
# German variants are kept because LinkedIn localizes the page based on the visitor.
LOGIN_AUTHORS = {"sign in", "sign up", "linkedin", "join linkedin", "anmelden", "registrieren"}
LOGIN_TEXT_MARKERS = ("million members", "professional community", "Manage your professional identity",
                      "Mio. Mitglieder", "Plattform für Ihre berufliche Identität")


def is_login_wall(data: dict) -> bool:
    return data["author"].strip().lower() in LOGIN_AUTHORS or any(m in data["text"] for m in LOGIN_TEXT_MARKERS)


def fetch_html(url: str) -> str:
    req = urllib.request.Request(url, headers={"User-Agent": USER_AGENT, "Accept-Language": "en-US,en;q=0.9"})
    with urllib.request.urlopen(req, timeout=30) as r:
        return r.read().decode("utf-8", errors="replace")


def _meta(page: str, prop: str) -> str:
    p = re.escape(prop)
    m = re.search(rf'<meta[^>]+(?:property|name)="{p}"[^>]+content="([^"]*)"', page) \
        or re.search(rf'<meta[^>]+content="([^"]*)"[^>]+(?:property|name)="{p}"', page)
    return html.unescape(m.group(1)) if m else ""


def _json_ld(page: str) -> dict:
    for block in re.findall(r'<script[^>]+type="application/ld\+json"[^>]*>(.*?)</script>', page, re.S):
        try:
            data = json.loads(block)
        except json.JSONDecodeError:
            continue
        for item in data if isinstance(data, list) else [data]:
            if isinstance(item, dict) and item.get("@type") in POST_TYPES:
                return item
    return {}


def parse(page: str) -> dict:
    ld = _json_ld(page)
    author = ld.get("author") or {}
    if isinstance(author, list):
        author = author[0] if author else {}
    images = ld.get("image") or []
    if isinstance(images, (dict, str)):
        images = [images]
    urls = [i.get("url") if isinstance(i, dict) else i for i in images]
    if og := _meta(page, "og:image"):
        urls.append(og)
    return {
        "author": author.get("name", "") or _meta(page, "og:title").split("|")[0].split(" on LinkedIn")[0].strip(),
        "author_url": author.get("url", ""),
        "text": ld.get("articleBody") or ld.get("text") or _meta(page, "og:description"),
        "images": list(dict.fromkeys(u for u in urls if u)),
        "date_published": ld.get("datePublished", ""),
    }


class PublicFetcher:
    """Tries the original URL, then the embed view. Returns None if no text was found."""

    def __init__(self, fetch=fetch_html):
        self.fetch = fetch

    def fetch_post(self, item: SavedItem) -> Post | None:
        candidates = [item.url]
        if item.activity_id:
            candidates.append(f"https://www.linkedin.com/embed/feed/update/urn:li:activity:{item.activity_id}")
        for url in candidates:
            try:
                data = parse(self.fetch(url))
            except urllib.error.HTTPError as e:
                log.warning("HTTP %s for %s", e.code, url)
                continue
            if data["text"] and is_login_wall(data):
                log.warning("Login page instead of post at %s", url)
                continue
            if data["text"]:
                return Post(activity_id=item.activity_id, url=item.url, author=data["author"], author_url=data["author_url"],
                            text=data["text"], images=data["images"], saved_at=item.saved_at,
                            posted_at=posted_at(item.activity_id) or data["date_published"])
        return None
