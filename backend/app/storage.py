import hashlib
import json
import sqlite3
from datetime import datetime, timezone
from pathlib import Path
from typing import Any


def utc_now() -> str:
    return datetime.now(timezone.utc).isoformat()


class Store:
    def __init__(self, path: Path):
        path.parent.mkdir(parents=True, exist_ok=True)
        self.path = path
        self.connection = sqlite3.connect(path, check_same_thread=False)
        self.connection.row_factory = sqlite3.Row
        self.connection.execute("PRAGMA journal_mode=WAL")
        self.connection.executescript(
            """
            CREATE TABLE IF NOT EXISTS jobs (
                job_id TEXT PRIMARY KEY,
                evidence_id TEXT NOT NULL UNIQUE,
                file_name TEXT NOT NULL,
                file_path TEXT NOT NULL,
                file_hash TEXT NOT NULL,
                status TEXT NOT NULL,
                result_json TEXT,
                error TEXT,
                created_at TEXT NOT NULL,
                updated_at TEXT NOT NULL
            );
            CREATE TABLE IF NOT EXISTS custody (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                evidence_id TEXT NOT NULL,
                timestamp TEXT NOT NULL,
                action TEXT NOT NULL,
                file_hash TEXT NOT NULL,
                prev_hash TEXT NOT NULL,
                entry_hash TEXT NOT NULL
            );
            """
        )
        self.connection.commit()

    def create_job(self, job_id, evidence_id, file_name, file_path, file_hash):
        now = utc_now()
        self.connection.execute(
            "INSERT INTO jobs VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)",
            (job_id, evidence_id, file_name, str(file_path), file_hash,
             "processing", None, None, now, now),
        )
        self.connection.commit()
        self.add_custody(evidence_id, "FILE_RECEIVED", file_hash)

    def update_job(self, job_id, status, result=None, error=None):
        self.connection.execute(
            "UPDATE jobs SET status=?, result_json=?, error=?, updated_at=? WHERE job_id=?",
            (status, json.dumps(result) if result is not None else None, error,
             utc_now(), job_id),
        )
        self.connection.commit()

    def get_job(self, job_id):
        return self.connection.execute(
            "SELECT * FROM jobs WHERE job_id=?", (job_id,)
        ).fetchone()

    def add_custody(self, evidence_id, action, file_hash):
        previous = self.connection.execute(
            "SELECT entry_hash FROM custody WHERE evidence_id=? ORDER BY id DESC LIMIT 1",
            (evidence_id,),
        ).fetchone()
        prev_hash = previous["entry_hash"] if previous else "0" * 64
        timestamp = utc_now()
        entry_hash = hashlib.sha256(
            f"{evidence_id}|{timestamp}|{action}|{file_hash}|{prev_hash}".encode()
        ).hexdigest()
        self.connection.execute(
            "INSERT INTO custody (evidence_id,timestamp,action,file_hash,prev_hash,entry_hash) "
            "VALUES (?, ?, ?, ?, ?, ?)",
            (evidence_id, timestamp, action, file_hash, prev_hash, entry_hash),
        )
        self.connection.commit()

    def custody_log(self, evidence_id):
        rows = self.connection.execute(
            "SELECT id,timestamp,action,file_hash,prev_hash,entry_hash "
            "FROM custody WHERE evidence_id=? ORDER BY id",
            (evidence_id,),
        ).fetchall()
        valid = True
        previous = "0" * 64
        entries = []
        for row in rows:
            expected = hashlib.sha256(
                f"{evidence_id}|{row['timestamp']}|{row['action']}|"
                f"{row['file_hash']}|{row['prev_hash']}".encode()
            ).hexdigest()
            valid = valid and row["prev_hash"] == previous and row["entry_hash"] == expected
            previous = row["entry_hash"]
            entries.append({
                "id": row["id"], "timestamp": row["timestamp"], "action": row["action"],
                "fileHash": row["file_hash"], "prevHash": row["prev_hash"],
            })
        return {"chainValid": valid, "entries": entries}

    def get_evidence(self, evidence_id):
        return self.connection.execute(
            "SELECT * FROM jobs WHERE evidence_id=?", (evidence_id,)
        ).fetchone()
