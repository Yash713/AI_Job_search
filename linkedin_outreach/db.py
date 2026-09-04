"""SQLite storage for tracked contacts and their generated drafts.

No network I/O happens here — this module only reads/writes
linkedin_outreach/data/outreach.db on disk.
"""

import sqlite3
from datetime import datetime, timezone
from pathlib import Path
from typing import Optional

from .models import ContactStatus, OutreachDraft, TargetContact

DB_DIR = Path(__file__).resolve().parent / "data"
DB_PATH = DB_DIR / "outreach.db"

SCHEMA = """
CREATE TABLE IF NOT EXISTS target_contacts (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    job_id TEXT NOT NULL,
    full_name TEXT NOT NULL,
    linkedin_profile_url TEXT NOT NULL,
    company TEXT,
    title TEXT,
    mutual_connections_notes TEXT,
    status TEXT NOT NULL DEFAULT 'drafting',
    created_at TEXT NOT NULL,
    updated_at TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS outreach_drafts (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    contact_id INTEGER NOT NULL REFERENCES target_contacts(id) ON DELETE CASCADE,
    draft_type TEXT NOT NULL,
    generated_text TEXT NOT NULL,
    character_count INTEGER NOT NULL,
    created_at TEXT NOT NULL
);
"""


def get_connection() -> sqlite3.Connection:
    DB_DIR.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    conn.executescript(SCHEMA)
    return conn


def _now() -> str:
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


def _row_to_contact(row: sqlite3.Row) -> TargetContact:
    return TargetContact(**dict(row))


def _row_to_draft(row: sqlite3.Row) -> OutreachDraft:
    return OutreachDraft(**dict(row))


def add_contact(
    job_id: str,
    full_name: str,
    linkedin_profile_url: str,
    title: Optional[str] = None,
    company: Optional[str] = None,
    mutual_connections_notes: Optional[str] = None,
) -> TargetContact:
    now = _now()
    conn = get_connection()
    try:
        cur = conn.execute(
            """
            INSERT INTO target_contacts
                (job_id, full_name, linkedin_profile_url, company, title,
                 mutual_connections_notes, status, created_at, updated_at)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                job_id,
                full_name,
                linkedin_profile_url,
                company,
                title,
                mutual_connections_notes,
                ContactStatus.DRAFTING.value,
                now,
                now,
            ),
        )
        conn.commit()
        return get_contact(cur.lastrowid)
    finally:
        conn.close()


def get_contact(contact_id: int) -> Optional[TargetContact]:
    conn = get_connection()
    try:
        row = conn.execute(
            "SELECT * FROM target_contacts WHERE id = ?", (contact_id,)
        ).fetchone()
        return _row_to_contact(row) if row else None
    finally:
        conn.close()


def list_contacts(
    job_id: Optional[str] = None, status: Optional[str] = None
) -> list[TargetContact]:
    conn = get_connection()
    try:
        query = "SELECT * FROM target_contacts WHERE 1=1"
        params: list[str] = []
        if job_id:
            query += " AND job_id = ?"
            params.append(job_id)
        if status:
            query += " AND status = ?"
            params.append(status)
        query += " ORDER BY id"
        rows = conn.execute(query, params).fetchall()
        return [_row_to_contact(r) for r in rows]
    finally:
        conn.close()


def update_contact_status(contact_id: int, status: str) -> Optional[TargetContact]:
    conn = get_connection()
    try:
        conn.execute(
            "UPDATE target_contacts SET status = ?, updated_at = ? WHERE id = ?",
            (status, _now(), contact_id),
        )
        conn.commit()
    finally:
        conn.close()
    return get_contact(contact_id)


def contact_exists(job_id: str, linkedin_profile_url: str) -> bool:
    conn = get_connection()
    try:
        row = conn.execute(
            "SELECT 1 FROM target_contacts WHERE job_id = ? AND linkedin_profile_url = ?",
            (job_id, linkedin_profile_url),
        ).fetchone()
        return row is not None
    finally:
        conn.close()


def add_draft(contact_id: int, draft_type: str, generated_text: str) -> OutreachDraft:
    conn = get_connection()
    try:
        cur = conn.execute(
            """
            INSERT INTO outreach_drafts
                (contact_id, draft_type, generated_text, character_count, created_at)
            VALUES (?, ?, ?, ?, ?)
            """,
            (contact_id, draft_type, generated_text, len(generated_text), _now()),
        )
        conn.commit()
        row = conn.execute(
            "SELECT * FROM outreach_drafts WHERE id = ?", (cur.lastrowid,)
        ).fetchone()
        return _row_to_draft(row)
    finally:
        conn.close()


def get_drafts_for_contact(contact_id: int) -> list[OutreachDraft]:
    conn = get_connection()
    try:
        rows = conn.execute(
            "SELECT * FROM outreach_drafts WHERE contact_id = ? ORDER BY id",
            (contact_id,),
        ).fetchall()
        return [_row_to_draft(r) for r in rows]
    finally:
        conn.close()
