"""Zeitraum-Eingaben: '3m', '90d', '2w', '1y' oder '2026-08-01..2026-11-15'."""
import re
from dataclasses import dataclass
from datetime import date, datetime, timedelta

_UNITS = {"d": 1, "w": 7, "m": 30, "y": 365}


@dataclass(frozen=True)
class TimeRange:
    start: date
    end: date

    def contains(self, iso: str) -> bool:
        """Leere/ungültige Datumsangaben zählen als 'im Zeitraum', damit nichts still verloren geht."""
        if not iso:
            return True
        try:
            day = datetime.fromisoformat(iso.replace("Z", "+00:00")).date()
        except ValueError:
            return True
        return self.start <= day <= self.end


def parse_range(spec: str, today: date | None = None) -> TimeRange:
    today = today or date.today()
    spec = spec.strip()
    if m := re.fullmatch(r"(\d+)\s*([dwmy])", spec):
        return TimeRange(today - timedelta(days=int(m.group(1)) * _UNITS[m.group(2)]), today)
    if ".." in spec:
        left, right = (s.strip() for s in spec.split("..", 1))
        return TimeRange(date.fromisoformat(left) if left else date.min, date.fromisoformat(right) if right else today)
    raise ValueError(f"Unbekannter Zeitraum: {spec!r} (Beispiele: 3m, 90d, 2026-08-01..2026-11-15)")
