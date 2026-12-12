"""SQLite investigations with short-lived connections and durable mutations."""
from contextlib import closing
from dataclasses import dataclass
from datetime import datetime, timezone
from pathlib import Path
import sqlite3
from uuid import uuid4
from night_signal.archive.interface import Archive, Investigation, InvestigationDraft
from . import validation


@dataclass(frozen=True)
class Journal:
    path: str

    def list(self) -> tuple[Investigation, ...]:
        with closing(_connect(self.path)) as connection:
            rows = connection.execute("SELECT * FROM investigations ORDER BY created_at DESC, id DESC").fetchall()
        return tuple(_record(row) for row in rows)

    def create(self, draft: InvestigationDraft) -> Investigation:
        value = validation.draft(draft)
        ident = "obs-" + uuid4().hex[:12]
        created = datetime.now(timezone.utc).isoformat(timespec="microseconds").replace("+00:00", "Z")
        values = (ident, value.target_id, value.title, value.notes, "open", created,
                  value.observed_at, value.frequency, value.snr)
        with closing(_connect(self.path)) as connection, connection:
            connection.execute("INSERT INTO investigations VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)", values)
            row = connection.execute("SELECT * FROM investigations WHERE id = ?", (ident,)).fetchone()
        return _record(row)

    def update(self, investigation_id: str, notes: str, status: str) -> Investigation:
        clean_notes = validation.text(notes, "notes", 10000)
        clean_status = validation.state(status)
        with closing(_connect(self.path)) as connection, connection:
            cursor = connection.execute("UPDATE investigations SET notes = ?, status = ? WHERE id = ?",
                                        (clean_notes, clean_status, investigation_id))
            if cursor.rowcount != 1:
                raise KeyError(investigation_id)
            row = connection.execute("SELECT * FROM investigations WHERE id = ?", (investigation_id,)).fetchone()
        return _record(row)


def _connect(path: str) -> sqlite3.Connection:
    connection = sqlite3.connect(path, timeout=5)
    connection.row_factory = sqlite3.Row
    return connection


def _record(row: sqlite3.Row) -> Investigation:
    return Investigation(row["id"], row["target_id"], row["title"], row["notes"],
                         validation.state(row["status"]), row["created_at"],
                         row["observed_at"], row["frequency"], row["snr"])


def build(path: str) -> Archive:
    if not isinstance(path, str) or not path.strip() or path == ":memory:":
        raise ValueError("Archive requires a persistent SQLite file path")
    Path(path).expanduser().resolve().parent.mkdir(parents=True, exist_ok=True)
    normalized = str(Path(path).expanduser().resolve())
    with closing(_connect(normalized)) as connection, connection:
        connection.execute("""CREATE TABLE IF NOT EXISTS investigations (
            id TEXT PRIMARY KEY, target_id TEXT NOT NULL, title TEXT NOT NULL,
            notes TEXT NOT NULL, status TEXT NOT NULL CHECK(status IN ('open', 'resolved')),
            created_at TEXT NOT NULL, observed_at REAL NOT NULL,
            frequency REAL NOT NULL, snr REAL NOT NULL)""")
    return Journal(normalized)
