"""LinkedIn-IDs aus URLs lesen und Erstellzeitpunkt daraus ableiten."""
import re
from datetime import datetime, timezone

_PATTERNS = [r"urn:li:(?:activity|share|ugcPost):(\d{15,})", r"-(?:activity|share|ugcPost)-(\d{15,})", r"(\d{19})"]


def activity_id(url: str) -> str:
    for pattern in _PATTERNS:
        if m := re.search(pattern, url):
            return m.group(1)
    return ""


def posted_at(act_id: str) -> str:
    """Die oberen 41 Bit einer LinkedIn-ID sind der Erstellzeitpunkt in ms seit Epoch."""
    if not act_id:
        return ""
    return datetime.fromtimestamp((int(act_id) >> 22) / 1000, tz=timezone.utc).isoformat(timespec="seconds")


def make_activity_id(when: datetime, salt: int = 0) -> str:
    """Erzeugt eine plausible ID für Dummy-Daten (Umkehrung von posted_at)."""
    return str((int(when.timestamp() * 1000) << 22) + salt)
