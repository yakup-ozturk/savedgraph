"""Data models shared by all packages. Deliberately just dataclasses + JSON, no dependencies."""
from __future__ import annotations

from dataclasses import asdict, dataclass, field, fields


@dataclass
class SavedItem:
    """A saved post as returned by a source (reference only, no content)."""
    url: str
    saved_at: str = ""          # ISO date when the post was saved
    activity_id: str = ""


@dataclass
class Post:
    """Content of a post (enriched by li_content)."""
    activity_id: str
    url: str
    author: str = ""
    author_url: str = ""
    text: str = ""
    images: list[str] = field(default_factory=list)        # remote URLs
    local_images: list[str] = field(default_factory=list)  # paths relative to the vault
    posted_at: str = ""
    saved_at: str = ""


@dataclass
class Analysis:
    """Result of the analysis (produced by the post-analysis skill)."""
    activity_id: str
    title: str
    summary: str                  # summary of the text
    image_summary: str = ""       # what the image shows
    key_message: str = ""         # the author's core statement
    learnings: list[str] = field(default_factory=list)
    topics: list[str] = field(default_factory=list)          # names from config/topics.yaml
    currency_status: str = "unclear"   # current | partially-outdated | outdated | unclear
    currency_note: str = ""
    successor: str = ""           # newer architecture/tool, if any
    sources: list[str] = field(default_factory=list)


def to_dict(obj) -> dict:
    return asdict(obj)


def from_dict(cls, data: dict):
    """Ignore unknown keys so older/newer JSON files stay readable."""
    names = {f.name for f in fields(cls)}
    return cls(**{k: v for k, v in data.items() if k in names})
