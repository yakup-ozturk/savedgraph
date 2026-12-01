"""Writes post, author and topic notes into the Obsidian vault.

Post notes belong to the tool and are overwritten on every run (except the "My notes" section).
Author and topic notes are only created, never overwritten (your own additions are preserved).
"""
import json
import re
from pathlib import Path

from li_core import Analysis, Post
from li_obsidian.topic_pages import refresh_topics
from li_obsidian.topics import TopicIndex

FOLDERS = ["Posts", "Authors", "Topics", "Assets/linkedin", "_Dashboards"]
MY_NOTES = "## My notes"
STATUS_ICON = {"current": "🟢", "partially-outdated": "🟡", "outdated": "🔴", "unclear": "⚪"}

DASHBOARD = """# LinkedIn Dashboard

> Requires the community plugin **Dataview**.

## Latest saved posts
```dataview
TABLE author, posted, status, topics
FROM "Posts"
SORT saved DESC
LIMIT 25
```

## Outdated or partially outdated
```dataview
TABLE author, successor, posted
FROM "Posts"
WHERE status = "outdated" OR status = "partially-outdated"
```

## Posts per topic
```dataview
TABLE length(rows) AS Count
FROM "Posts"
FLATTEN topics AS topic
GROUP BY topic
SORT length(rows) DESC
```

## Open learnings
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
    return json.dumps(value, ensure_ascii=False)  # JSON is valid YAML and quotes [[links]] correctly


def init_vault(vault: Path) -> None:
    for folder in FOLDERS:
        (vault / folder).mkdir(parents=True, exist_ok=True)
    dashboard = vault / "_Dashboards" / "Overview.md"
    if not dashboard.exists():
        dashboard.write_text(DASHBOARD, encoding="utf-8")


def note_path(post: Post, analysis: Analysis) -> str:
    day = (post.posted_at or post.saved_at or "0000-00-00")[:10]
    return f"Posts/{day[:4]}/{day} – {_safe(post.author or 'Unknown', 40)} – {_safe(analysis.title, 60)}.md"


def render_post(post: Post, analysis: Analysis, topics: list[str], my_notes: str = "", tags: list[str] | None = None) -> str:
    author = _safe(post.author or "Unknown", 40)
    front = {
        "urn": f"urn:li:activity:{post.activity_id}",
        "author": f"[[{author}]]",
        "posted": post.posted_at[:10],
        "saved": post.saved_at[:10],
        "topics": [f"[[{t}]]" for t in topics],
        "status": analysis.currency_status,
        "successor": analysis.successor,
        "source": post.url,
    }
    lines = ["---", *(f"{k}: {_yaml_value(v)}" for k, v in front.items()), f"tags: {_yaml_value(tags or ['linkedin'])}", "---", "",
             f"# {analysis.title}", "",
             f"**Author:** [[{author}]] · **Posted:** {post.posted_at[:10] or '?'} · "
             f"**Saved:** {post.saved_at[:10] or '?'} · [Original]({post.url})", ""]
    lines += [f"![[{img}]]" for img in post.local_images] + ([""] if post.local_images else [])
    lines += ["## Summary", analysis.summary, ""]
    if analysis.image_summary:
        lines += ["## What the image shows", analysis.image_summary, ""]
    lines += ["## Key message", analysis.key_message, "",
              "## What I should learn", *(f"- [ ] {l}" for l in analysis.learnings), "",
              "## Related topics", " · ".join(f"[[{t}]]" for t in topics), "",
              f"## Currency: {STATUS_ICON.get(analysis.currency_status, '⚪')} {analysis.currency_status}"]
    if analysis.currency_note:
        lines.append(analysis.currency_note)
    if analysis.successor:
        lines.append(f"**Newer approach:** {analysis.successor}")
    if analysis.sources:
        lines += ["", "**Sources:**", *(f"- {s}" for s in analysis.sources)]
    lines += ["", "## Original text", *(f"> {l}" if l else ">" for l in post.text.splitlines()), "",
              MY_NOTES, my_notes or "_Your own thoughts go here – they are kept on the next run._", ""]
    return "\n".join(lines)


def _ensure_author(vault: Path, post: Post) -> None:
    author = _safe(post.author or "Unknown", 40)
    path = vault / "Authors" / f"{author}.md"
    if not path.exists():
        profile = f"[LinkedIn profile]({post.author_url})\n\n" if post.author_url else ""
        path.write_text(f"---\ntags: [linkedin-author]\n---\n# {author}\n\n{profile}"
                        f"```dataview\nLIST FROM \"Posts\" WHERE contains(string(author), \"{author}\")\n```\n", encoding="utf-8")


def write_post(vault: Path, post: Post, analysis: Analysis, index: TopicIndex | None = None) -> str:
    """Writes the post note, creates the author note and rebuilds the topic pages.
    Returns the path relative to the vault."""
    index = index or TopicIndex.load()
    init_vault(vault)
    topics = index.normalize(analysis.topics)
    rel = note_path(post, analysis)
    my_notes = ""
    for old in (vault / "Posts").rglob("*.md"):  # existing note of the same post: keep my notes, rename if needed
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
