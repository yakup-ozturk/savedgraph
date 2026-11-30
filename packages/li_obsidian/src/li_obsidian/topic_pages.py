"""Themenseiten aus dem aktuellen Inhalt neu aufbauen.

Jede Themenseite hat einen vom Tool verwalteten Block (zwischen AUTO_START/AUTO_END), der bei jedem Lauf
neu entsteht: Ober-/Unterthemen und Synonyme aus config/topics.yaml, Posts mit Kernaussage, Aktualitäts-Übersicht.
Alles unterhalb von AUTO_END gehört dem Nutzer und bleibt erhalten.
"""
import json
import re
from collections import Counter
from pathlib import Path

from li_obsidian.topics import TopicIndex

AUTO_START = "<!-- li:auto:start – wird bei jedem Lauf neu erzeugt -->"
AUTO_END = "<!-- li:auto:end – ab hier eigene Notizen -->"
STATUS_ICON = {"aktuell": "🟢", "teilweise-veraltet": "🟡", "veraltet": "🔴", "unklar": "⚪"}
_LINK = re.compile(r"\[\[([^\]|]+)")


def _safe(name: str) -> str:
    name = re.sub(r'[\\/:*?"<>|#^\[\]]', "", name).strip()
    return re.sub(r"\s+", " ", name)[:80].rstrip(" .")


def scan_posts(vault: Path) -> list[dict]:
    """Liest Frontmatter, Titel und Kernaussage aller Post-Notizen."""
    posts = []
    for path in sorted((vault / "Posts").rglob("*.md")):
        text = path.read_text(encoding="utf-8")
        if not text.startswith("---"):
            continue
        front_raw, body = text[3:].split("\n---", 1) if "\n---" in text[3:] else ("", text)
        front = {}
        for line in front_raw.strip().splitlines():
            key, _, value = line.partition(":")
            try:
                front[key.strip()] = json.loads(value.strip())
            except json.JSONDecodeError:
                front[key.strip()] = value.strip()
        title = next((l[2:].strip() for l in body.splitlines() if l.startswith("# ")), path.stem)
        key_message = body.split("## Kernaussage", 1)[1].strip().split("\n")[0] if "## Kernaussage" in body else ""
        posts.append({
            "path": path, "note": path.stem, "title": title, "key_message": key_message,
            "topics": [m.group(1) for t in front.get("themen", []) if (m := _LINK.search(str(t)))],
            "author": (m.group(1) if (m := _LINK.search(str(front.get("autor", "")))) else ""),
            "posted": str(front.get("gepostet", "")), "status": str(front.get("status", "unklar")),
            "successor": str(front.get("nachfolger", "")),
        })
    return posts


def normalize_post_topics(posts: list[dict], index: TopicIndex) -> None:
    """Synonyme in bestehenden Post-Notizen auf den kanonischen Namen umschreiben (Frontmatter + Themenzeile)."""
    for p in posts:
        canonical = index.normalize(p["topics"])
        if canonical == p["topics"]:
            continue
        text = p["path"].read_text(encoding="utf-8")
        links = [f"[[{t}]]" for t in canonical]
        text = re.sub(r"^themen: .*$", lambda _: f"themen: {json.dumps(links, ensure_ascii=False)}", text, count=1, flags=re.M)
        text = re.sub(r"(## Verknüpfte Themen\n).*", lambda m: m.group(1) + " · ".join(links), text, count=1)
        p["path"].write_text(text, encoding="utf-8")
        p["topics"] = canonical


def remove_obsolete_pages(topic_dir: Path, used: set[str], index: TopicIndex) -> None:
    """Themenseiten löschen, die nur noch Synonym sind oder als Vorschlag keinen Post mehr haben –
    aber nur, wenn der Nutzer unterhalb von AUTO_END nichts eingetragen hat."""
    for path in topic_dir.glob("*.md"):
        name = path.stem
        is_alias = index.info(name) and index.info(name)["name"] != name
        unused_proposal = not index.info(name) and name not in used
        if not (is_alias or unused_proposal):
            continue
        text = path.read_text(encoding="utf-8")
        if AUTO_END in text and not text.split(AUTO_END, 1)[1].strip():
            path.unlink()


def refresh_post_tags(vault: Path, posts: list[dict], index: TopicIndex) -> None:
    """Tags jeder Post-Notiz aus Themen + Status neu berechnen (z. B. nach Änderung an topics.yaml)."""
    for p in posts:
        path = p["path"]
        text = path.read_text(encoding="utf-8")
        new_line = f"tags: {json.dumps(index.tags_for(index.normalize(p['topics']), p['status']), ensure_ascii=False)}"
        updated = re.sub(r"^tags: .*$", lambda _: new_line, text, count=1, flags=re.M)
        if updated != text:
            path.write_text(updated, encoding="utf-8")


def render_block(topic: str, posts: list[dict], children: list[str], index: TopicIndex) -> str:
    info = index.info(topic)
    lines = [AUTO_START]
    if parent := info.get("parent"):
        lines.append(f"**Oberthema:** [[{parent}]]  ")
    if children:
        lines.append("**Unterthemen:** " + " · ".join(f"[[{c}]]" for c in children) + "  ")
    if aliases := info.get("aliases"):
        lines.append("**Synonyme:** " + ", ".join(aliases))
    if not info:
        lines.append("> [!warning] Vorgeschlagenes Thema – noch nicht in `config/topics.yaml` bestätigt.")
    lines += ["", f"## Posts ({len(posts)})"]
    if posts:
        counts = Counter(p["status"] for p in posts)
        lines.append("Aktualität: " + " · ".join(f"{STATUS_ICON.get(s, '⚪')} {n} {s}" for s, n in counts.most_common()))
        lines.append("")
        for p in sorted(posts, key=lambda p: p["posted"], reverse=True):
            meta = ", ".join(x for x in (f"[[{p['author']}]]" if p["author"] else "", p["posted"]) if x)
            successor = f" → abgelöst durch **{p['successor']}**" if p["successor"] else ""
            lines.append(f"- {STATUS_ICON.get(p['status'], '⚪')} [[{p['note']}|{p['title']}]] ({meta}){successor}")
            if p["key_message"]:
                lines.append(f"  - {p['key_message']}")
    else:
        lines.append("_Keine direkten Posts" + (" – siehe Unterthemen._" if children else "._"))
    lines.append(AUTO_END)
    return "\n".join(lines)


def refresh_topics(vault: Path, index: TopicIndex) -> list[str]:
    """Baut alle Themenseiten neu auf (verwendete Themen, deren Oberthemen und bereits vorhandene Seiten)
    und aktualisiert die Tags aller Post-Notizen."""
    posts = scan_posts(vault)
    normalize_post_topics(posts, index)
    by_topic: dict[str, list[dict]] = {}
    for p in posts:
        for t in p["topics"]:
            by_topic.setdefault(t, []).append(p)
    topic_dir = vault / "Themen"
    topic_dir.mkdir(parents=True, exist_ok=True)
    remove_obsolete_pages(topic_dir, set(by_topic), index)
    names = set(by_topic) | {path.stem for path in topic_dir.glob("*.md")}
    names |= {a for t in list(names) for a in index.ancestors(t)}
    refresh_post_tags(vault, posts, index)
    children: dict[str, list[str]] = {}
    for name in names:
        if parent := index.info(name).get("parent"):
            children.setdefault(parent, []).append(name)

    for name in sorted(names):
        path = topic_dir / f"{_safe(name)}.md"
        user_part = ""
        if path.exists():
            old = path.read_text(encoding="utf-8")
            user_part = old.split(AUTO_END, 1)[1].strip() if AUTO_END in old else ""
        front = "---\ntags: [linkedin-thema]\n" + ("" if index.info(name) else "status: vorschlag\n") + "---"
        block = render_block(name, by_topic.get(name, []), sorted(children.get(name, [])), index)
        path.write_text(f"{front}\n# {name}\n\n{block}\n\n{user_part}\n".rstrip() + "\n", encoding="utf-8")
    return sorted(names)
