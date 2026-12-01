"""SQLite status per post: new -> fetched -> analyzed -> written (or failed). Prevents duplicate processing."""
import sqlite3
from datetime import datetime, timezone
from pathlib import Path

from li_core import SavedItem, config

STATUSES = ("new", "fetched", "analyzed", "written", "failed")

SCHEMA = """
CREATE TABLE IF NOT EXISTS posts (
    activity_id TEXT PRIMARY KEY,
    url         TEXT NOT NULL,
    saved_at    TEXT,
    status      TEXT NOT NULL DEFAULT 'new',
    note_path   TEXT,
    updated_at  TEXT NOT NULL
);
"""


def _now() -> str:
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


class Store:
    def __init__(self, path: Path | str | None = None):
        path = path or config.data_dir() / "state.sqlite"
        if path != ":memory:":
            Path(path).parent.mkdir(parents=True, exist_ok=True)
        self.conn = sqlite3.connect(path)
        self.conn.row_factory = sqlite3.Row
        self.conn.executescript(SCHEMA)

    def add_saved(self, items: list[SavedItem]) -> int:
        """Insert new posts, leave known ones untouched. Returns the number of new posts."""
        before = self.conn.total_changes
        self.conn.executemany(
            "INSERT OR IGNORE INTO posts (activity_id, url, saved_at, updated_at) VALUES (?, ?, ?, ?)",
            [(i.activity_id, i.url, i.saved_at, _now()) for i in items if i.activity_id])
        self.conn.commit()
        return self.conn.total_changes - before

    def set_status(self, activity_id: str, status: str, note_path: str | None = None) -> None:
        if status not in STATUSES:
            raise ValueError(f"Unknown status {status!r}")
        self.conn.execute("UPDATE posts SET status = ?, note_path = COALESCE(?, note_path), updated_at = ? WHERE activity_id = ?",
                          (status, note_path, _now(), activity_id))
        self.conn.commit()

    def with_status(self, *statuses: str) -> list[str]:
        marks = ",".join("?" * len(statuses))
        return [r["activity_id"] for r in self.conn.execute(
            f"SELECT activity_id FROM posts WHERE status IN ({marks}) ORDER BY saved_at", statuses)]

    def status_of(self, activity_id: str) -> str | None:
        row = self.conn.execute("SELECT status FROM posts WHERE activity_id = ?", (activity_id,)).fetchone()
        return row["status"] if row else None

    def stats(self) -> dict[str, int]:
        return {r["status"]: r["n"] for r in self.conn.execute("SELECT status, COUNT(*) AS n FROM posts GROUP BY status")}
