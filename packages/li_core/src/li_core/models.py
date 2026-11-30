"""Gemeinsame Datenmodelle aller Pakete. Bewusst nur dataclasses + JSON, keine Abhängigkeiten."""
from __future__ import annotations

from dataclasses import asdict, dataclass, field, fields


@dataclass
class SavedItem:
    """Ein gespeicherter Post, wie ihn die Quelle liefert (nur Verweis, kein Inhalt)."""
    url: str
    saved_at: str = ""          # ISO-Datum, wann gespeichert
    activity_id: str = ""


@dataclass
class Post:
    """Inhalt eines Posts (aus li_content angereichert)."""
    activity_id: str
    url: str
    author: str = ""
    author_url: str = ""
    text: str = ""
    images: list[str] = field(default_factory=list)        # Remote-URLs
    local_images: list[str] = field(default_factory=list)  # Pfade relativ zum Vault
    posted_at: str = ""
    saved_at: str = ""


@dataclass
class Analysis:
    """Ergebnis der Analyse (wird vom Skill post-analysis erzeugt)."""
    activity_id: str
    title: str
    summary: str                  # Zusammenfassung Text
    image_summary: str = ""       # was das Bild zeigt
    key_message: str = ""         # was der Inhalt aussagt
    learnings: list[str] = field(default_factory=list)
    topics: list[str] = field(default_factory=list)          # Namen aus config/topics.yaml
    currency_status: str = "unklar"   # aktuell | teilweise-veraltet | veraltet | unklar
    currency_note: str = ""
    successor: str = ""           # neuere Architektur/Anwendung, falls vorhanden
    sources: list[str] = field(default_factory=list)


def to_dict(obj) -> dict:
    return asdict(obj)


def from_dict(cls, data: dict):
    """Unbekannte Keys ignorieren, damit ältere/neuere JSON-Dateien lesbar bleiben."""
    names = {f.name for f in fields(cls)}
    return cls(**{k: v for k, v in data.items() if k in names})
