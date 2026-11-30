"""Reichert gespeicherte Post-URLs über die öffentliche Post-Ansicht an (ohne Login/Cookie).

Quellen: data/saved_items.json (API) + data/manual_urls.txt (eine URL pro Zeile, zum Testen).
Ergebnis-Cache: data/posts/<activity-id>.json – bereits gecachte Posts werden nicht erneut abgerufen.

Aufruf: python scripts/enrich_posts.py [--limit N] [URL ...]
"""
import argparse
import html
import json
import random
import re
import time
import urllib.error
import urllib.request
from datetime import datetime, timezone

from _common import DATA, log, read_json, write_json

CACHE = DATA / "posts"
USER_AGENT = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/130.0 Safari/537.36"
PAUSE_S = (5, 10)

ID_PATTERNS = [r"urn:li:(?:activity|share|ugcPost):(\d{15,})", r"-(?:activity|share|ugcPost)-(\d{15,})", r"(\d{19})"]


def activity_id(url: str) -> str | None:
    for pattern in ID_PATTERNS:
        if m := re.search(pattern, url):
            return m.group(1)
    return None


def posted_at(act_id: str) -> str:
    """LinkedIn-IDs enthalten den Erstellzeitpunkt in den oberen 41 Bit (ms seit Epoch)."""
    ms = int(act_id) >> 22
    return datetime.fromtimestamp(ms / 1000, tz=timezone.utc).isoformat()


def fetch_html(url: str) -> str:
    req = urllib.request.Request(url, headers={"User-Agent": USER_AGENT, "Accept-Language": "de-DE,de;q=0.9,en;q=0.8"})
    with urllib.request.urlopen(req, timeout=30) as r:
        return r.read().decode("utf-8", errors="replace")


def meta(page: str, prop: str) -> str:
    m = re.search(rf'<meta[^>]+(?:property|name)="{re.escape(prop)}"[^>]+content="([^"]*)"', page) \
        or re.search(rf'<meta[^>]+content="([^"]*)"[^>]+(?:property|name)="{re.escape(prop)}"', page)
    return html.unescape(m.group(1)) if m else ""


def json_ld(page: str) -> dict:
    for block in re.findall(r'<script[^>]+type="application/ld\+json"[^>]*>(.*?)</script>', page, re.S):
        try:
            data = json.loads(block)
        except json.JSONDecodeError:
            continue
        for item in data if isinstance(data, list) else [data]:
            if isinstance(item, dict) and item.get("@type") in ("SocialMediaPosting", "DiscussionForumPosting", "Article"):
                return item
    return {}


def parse(page: str) -> dict:
    ld = json_ld(page)
    author = ld.get("author") or {}
    if isinstance(author, list):
        author = author[0] if author else {}
    images = ld.get("image") or []
    if isinstance(images, (dict, str)):
        images = [images]
    image_urls = [i.get("url") if isinstance(i, dict) else i for i in images]
    if og := meta(page, "og:image"):
        image_urls.append(og)
    return {
        "author": author.get("name", "") or meta(page, "og:title").split("|")[0].split(" on LinkedIn")[0].strip(),
        "author_url": author.get("url", ""),
        "text": ld.get("articleBody") or ld.get("text") or meta(page, "og:description"),
        "images": list(dict.fromkeys(u for u in image_urls if u)),
        "date_published": ld.get("datePublished", ""),
        "has_json_ld": bool(ld),
    }


def enrich(url: str) -> dict:
    act_id = activity_id(url)
    candidates = [url]
    if act_id:
        candidates.append(f"https://www.linkedin.com/embed/feed/update/urn:li:activity:{act_id}")
    last_error = ""
    for candidate in candidates:
        try:
            result = parse(fetch_html(candidate))
        except urllib.error.HTTPError as e:
            last_error = f"HTTP {e.code} bei {candidate}"
            continue
        if result["text"]:
            return {"url": url, "fetched_from": candidate, "activity_id": act_id,
                    "posted_at": posted_at(act_id) if act_id else result["date_published"],
                    "fetched_at": datetime.now(timezone.utc).isoformat(), **result}
        last_error = f"kein Text gefunden bei {candidate}"
    return {"url": url, "activity_id": act_id, "error": last_error}


def collect_urls(cli_urls: list[str]) -> list[str]:
    urls = [i["url"] for i in read_json(DATA / "saved_items.json", [])]
    manual = DATA / "manual_urls.txt"
    if manual.exists():
        urls += [l.strip() for l in manual.read_text(encoding="utf-8").splitlines() if l.strip() and not l.startswith("#")]
    return list(dict.fromkeys(cli_urls + urls))


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("urls", nargs="*")
    ap.add_argument("--limit", type=int, default=10)
    args = ap.parse_args()

    todo = []
    for url in collect_urls(args.urls):
        key = activity_id(url) or re.sub(r"\W+", "_", url)[-80:]
        if not (CACHE / f"{key}.json").exists():
            todo.append((key, url))
    log.info("%d URLs ohne Cache, verarbeite max. %d", len(todo), args.limit)
    for n, (key, url) in enumerate(todo[: args.limit]):
        if n:
            time.sleep(random.uniform(*PAUSE_S))
        result = enrich(url)
        if "error" in result:
            log.warning("%s: %s", url, result["error"])  # Fehler nicht cachen -> nächster Lauf versucht erneut
            continue
        write_json(CACHE / f"{key}.json", result)
        log.info("OK %s | %s | %d Bild(er) | %d Zeichen", key, result["author"], len(result["images"]), len(result["text"]))


if __name__ == "__main__":
    main()
