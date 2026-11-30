"""Schreibt Post-, Autoren- und Themennotizen in den Obsidian-Vault.

Post-Notizen gehören dem Tool und werden bei erneutem Lauf überschrieben.
Autoren- und Themennotizen werden nur angelegt, nie überschrieben (eigene Ergänzungen bleiben erhalten).
"""
import json
import re
from pathlib import Path

from li_core import Analysis, Post
from li_obsidian.topic_pages import refresh_topics
from li_obsidian.topics import TopicIndex

FOLDERS = ["Posts", "Autoren", "Themen", "Assets/linkedin", "_Dashboards"]
MY_NOTES = "## Meine Notizen"
STATUS_ICON = {"aktuell": "🟢", "teilweise-veraltet": "🟡", "veraltet": "🔴", "unklar": "⚪"}

DASHBOARD = """# LinkedIn Dashboard

> Benötigt das Community-Plugin **Dataview**.

## Neueste gespeicherte Posts
```dataview
TABLE autor, gepostet, status, themen
FROM "Posts"
SORT gespeichert DESC
LIMIT 25
```

## Veraltet oder teilweise veraltet
```dataview
TABLE autor, nachfolger, gepostet
FROM "Posts"
WHERE status = "veraltet" OR status = "teilweise-veraltet"
```

## Posts je Thema
```dataview
TABLE length(rows) AS Anzahl
FROM "Posts"
FLATTEN themen AS thema
GROUP BY thema
SORT length(rows) DESC
```

## Offene Learnings
```dataview
TASK
FROM "Posts"
WHERE !completed
```
"""


def _safe(name: str, max_len: int = 80) -> str:
    name = re.sub(r'[\\/:*?"<>|#^\[\]]', "", name).strip()
    return re.sub(r"\s+", " ", name)[:max_len].rstrip(" .")


def _yaml_value(value) -> str:
    return json.dumps(value, ensure_ascii=False)  # JSON ist gültiges YAML und quotet [[Links]] korrekt


def init_vault(vault: Path) -> None:
    for folder in FOLDERS:
        (vault / folder).mkdir(parents=True, exist_ok=True)
    dashboard = vault / "_Dashboards" / "Übersicht.md"
    if not dashboard.exists():
        dashboard.write_text(DASHBOARD, encoding="utf-8")


def note_path(post: Post, analysis: Analysis) -> str:
    day = (post.posted_at or post.saved_at or "0000-00-00")[:10]
    return f"Posts/{day[:4]}/{day} – {_safe(post.author or 'Unbekannt', 40)} – {_safe(analysis.title, 60)}.md"


def render_post(post: Post, analysis: Analysis, topics: list[str], my_notes: str = "", tags: list[str] | None = None) -> str:
    author = _safe(post.author or "Unbekannt", 40)
    front = {
        "urn": f"urn:li:activity:{post.activity_id}",
        "autor": f"[[{author}]]",
        "gepostet": post.posted_at[:10],
        "gespeichert": post.saved_at[:10],
        "themen": [f"[[{t}]]" for t in topics],
        "status": analysis.currency_status,
        "nachfolger": analysis.successor,
        "quelle": post.url,
    }
    lines = ["---", *(f"{k}: {_yaml_value(v)}" for k, v in front.items()), f"tags: {_yaml_value(tags or ['linkedin'])}", "---", "",
             f"# {analysis.title}", "",
             f"**Autor:** [[{author}]] · **Gepostet:** {post.posted_at[:10] or '?'} · "
             f"**Gespeichert:** {post.saved_at[:10] or '?'} · [Original]({post.url})", ""]
    lines += [f"![[{img}]]" for img in post.local_images] + ([""] if post.local_images else [])
    lines += ["## Zusammenfassung", analysis.summary, ""]
    if analysis.image_summary:
        lines += ["## Was das Bild zeigt", analysis.image_summary, ""]
    lines += ["## Kernaussage", analysis.key_message, "",
              "## Was ich daraus lernen sollte", *(f"- [ ] {l}" for l in analysis.learnings), "",
              "## Verknüpfte Themen", " · ".join(f"[[{t}]]" for t in topics), "",
              f"## Aktualität: {STATUS_ICON.get(analysis.currency_status, '⚪')} {analysis.currency_status}"]
    if analysis.currency_note:
        lines.append(analysis.currency_note)
    if analysis.successor:
        lines.append(f"**Neuerer Ansatz:** {analysis.successor}")
    if analysis.sources:
        lines += ["", "**Quellen:**", *(f"- {s}" for s in analysis.sources)]
    lines += ["", "## Originaltext", *(f"> {l}" if l else ">" for l in post.text.splitlines()), "",
              MY_NOTES, my_notes or "_Eigene Gedanken hier – bleiben beim nächsten Lauf erhalten._", ""]
    return "\n".join(lines)


def _ensure_author(vault: Path, post: Post) -> None:
    author = _safe(post.author or "Unbekannt", 40)
    path = vault / "Autoren" / f"{author}.md"
    if not path.exists():
        profile = f"[LinkedIn-Profil]({post.author_url})\n\n" if post.author_url else ""
        path.write_text(f"---\ntags: [linkedin-autor]\n---\n# {author}\n\n{profile}"
                        f"```dataview\nLIST FROM \"Posts\" WHERE contains(string(autor), \"{author}\")\n```\n", encoding="utf-8")


def write_post(vault: Path, post: Post, analysis: Analysis, index: TopicIndex | None = None) -> str:
    """Schreibt die Post-Notiz, legt die Autorennotiz an und baut die Themenseiten neu auf.
    Gibt den Pfad relativ zum Vault zurück."""
    index = index or TopicIndex.load()
    init_vault(vault)
    topics = index.normalize(analysis.topics)
    rel = note_path(post, analysis)
    my_notes = ""
    for old in (vault / "Posts").rglob("*.md"):  # bestehende Notiz desselben Posts: eigene Notizen retten, ggf. umbenennen
        text = old.read_text(encoding="utf-8")
        if f"urn:li:activity:{post.activity_id}" not in text[:300]:
            continue
        if MY_NOTES in text:
            my_notes = text.split(MY_NOTES, 1)[1].strip()
        if old.as_posix() != (vault / rel).as_posix():
            old.unlink()
    (vault / rel).parent.mkdir(parents=True, exist_ok=True)
    (vault / rel).write_text(render_post(post, analysis, topics, my_notes, index.tags_for(topics, analysis.currency_status)),
                             encoding="utf-8")
    _ensure_author(vault, post)
    refresh_topics(vault, index)
    return rel
