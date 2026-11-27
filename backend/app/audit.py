"""SQLite persistence for clinician accept / modify / reject actions."""

from __future__ import annotations

import sqlite3
from datetime import datetime, timezone
from pathlib import Path
from typing import Optional

from .models import AuditRecord, ReviewActionRequest, ReviewActionType

DEFAULT_DB_PATH = Path(__file__).resolve().parents[1] / "data" / "audit.db"


class AuditStore:
    def __init__(self, db_path: Path | str = DEFAULT_DB_PATH) -> None:
        self.db_path = Path(db_path)
        self.db_path.parent.mkdir(parents=True, exist_ok=True)
        self._init_db()

    def _connect(self) -> sqlite3.Connection:
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        return conn

    def _init_db(self) -> None:
        with self._connect() as conn:
            conn.execute(
                """
                CREATE TABLE IF NOT EXISTS audit_actions (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    consultation_id TEXT NOT NULL,
                    prompt_rule_id TEXT NOT NULL,
                    action TEXT NOT NULL,
                    modified_text TEXT,
                    clinician_note TEXT,
                    timestamp TEXT NOT NULL
                )
                """
            )
            conn.commit()

    def record(self, request: ReviewActionRequest) -> AuditRecord:
        ts = datetime.now(timezone.utc).isoformat()
        with self._connect() as conn:
            cur = conn.execute(
                """
                INSERT INTO audit_actions
                    (consultation_id, prompt_rule_id, action, modified_text, clinician_note, timestamp)
                VALUES (?, ?, ?, ?, ?, ?)
                """,
                (
                    request.consultation_id,
                    request.prompt_rule_id,
                    request.action.value,
                    request.modified_text,
                    request.clinician_note,
                    ts,
                ),
            )
            conn.commit()
            row_id = int(cur.lastrowid)
        return AuditRecord(
            id=row_id,
            consultation_id=request.consultation_id,
            prompt_rule_id=request.prompt_rule_id,
            action=request.action,
            modified_text=request.modified_text,
            clinician_note=request.clinician_note,
            timestamp=datetime.fromisoformat(ts),
        )

    def list_for_consultation(self, consultation_id: str) -> list[AuditRecord]:
        with self._connect() as conn:
            rows = conn.execute(
                """
                SELECT id, consultation_id, prompt_rule_id, action, modified_text, clinician_note, timestamp
                FROM audit_actions
                WHERE consultation_id = ?
                ORDER BY id ASC
                """,
                (consultation_id,),
            ).fetchall()
        return [self._row_to_record(row) for row in rows]

    def list_all(self, limit: int = 100) -> list[AuditRecord]:
        with self._connect() as conn:
            rows = conn.execute(
                """
                SELECT id, consultation_id, prompt_rule_id, action, modified_text, clinician_note, timestamp
                FROM audit_actions
                ORDER BY id DESC
                LIMIT ?
                """,
                (limit,),
            ).fetchall()
        return [self._row_to_record(row) for row in rows]

    @staticmethod
    def _row_to_record(row: sqlite3.Row) -> AuditRecord:
        return AuditRecord(
            id=row["id"],
            consultation_id=row["consultation_id"],
            prompt_rule_id=row["prompt_rule_id"],
            action=ReviewActionType(row["action"]),
            modified_text=row["modified_text"],
            clinician_note=row["clinician_note"],
            timestamp=datetime.fromisoformat(row["timestamp"]),
        )


# Module-level helper used by review handler listings in Chapter 4
_store: Optional[AuditStore] = None


def get_audit_store() -> AuditStore:
    global _store
    if _store is None:
        _store = AuditStore()
    return _store
