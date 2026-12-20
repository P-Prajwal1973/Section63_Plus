import hashlib
import json
import sqlite3
import threading
from datetime import datetime, timezone
from pathlib import Path


def utc_now() -> str:
    return datetime.now(timezone.utc).isoformat()


class Store:
    def __init__(self, path: Path):
        path.parent.mkdir(parents=True, exist_ok=True)
        self.path = path
        self._lock = threading.RLock()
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
        columns = {
            row["name"] for row in self.connection.execute("PRAGMA table_info(jobs)")
        }
        if "certificate_pdf" not in columns:
            self.connection.execute("ALTER TABLE jobs ADD COLUMN certificate_pdf BLOB")
        if "certificate_hash" not in columns:
            self.connection.execute("ALTER TABLE jobs ADD COLUMN certificate_hash TEXT")
        self.connection.commit()

    def create_job(self, job_id, evidence_id, file_name, file_path, file_hash):
        now = utc_now()
        with self._lock:
            self.connection.execute(
                "INSERT INTO jobs "
                "(job_id,evidence_id,file_name,file_path,file_hash,status,result_json,error,created_at,updated_at) "
                "VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)",
                (job_id, evidence_id, file_name, str(file_path), file_hash,
                 "processing", None, None, now, now),
            )
            self.connection.commit()
            self.add_custody(evidence_id, "FILE_RECEIVED", file_hash)

    def update_job(self, job_id, status, result=None, error=None):
        with self._lock:
            self.connection.execute(
                "UPDATE jobs SET status=?, result_json=?, error=?, updated_at=? WHERE job_id=?",
                (status, json.dumps(result) if result is not None else None, error,
                 utc_now(), job_id),
            )
            self.connection.commit()

    def get_job(self, job_id):
        with self._lock:
            return self.connection.execute(
                "SELECT * FROM jobs WHERE job_id=?", (job_id,)
            ).fetchone()

    def add_custody(self, evidence_id, action, file_hash):
        with self._lock:
            self._append_custody(evidence_id, action, file_hash)
            self.connection.commit()

    def _append_custody(self, evidence_id, action, file_hash):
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

    def custody_log(self, evidence_id):
        with self._lock:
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
        with self._lock:
            return self.connection.execute(
                "SELECT * FROM jobs WHERE evidence_id=?", (evidence_id,)
            ).fetchone()

    def get_certificate(self, evidence_id):
        with self._lock:
            row = self.connection.execute(
                "SELECT certificate_pdf,certificate_hash FROM jobs WHERE evidence_id=?",
                (evidence_id,),
            ).fetchone()
            if row is None or row["certificate_pdf"] is None:
                return None
            return bytes(row["certificate_pdf"]), row["certificate_hash"]

    def save_certificate(self, evidence_id, certificate_pdf):
        certificate_hash = hashlib.sha256(certificate_pdf).hexdigest()
        with self._lock:
            self.connection.execute("BEGIN IMMEDIATE")
            try:
                existing = self.connection.execute(
                    "SELECT certificate_pdf,certificate_hash FROM jobs WHERE evidence_id=?",
                    (evidence_id,),
                ).fetchone()
                if existing is None:
                    raise ValueError(f"Evidence not found: {evidence_id}")
                if existing["certificate_pdf"] is not None:
                    self.connection.commit()
                    return bytes(existing["certificate_pdf"]), existing["certificate_hash"]
                self.connection.execute(
                    "UPDATE jobs SET certificate_pdf=?,certificate_hash=? WHERE evidence_id=?",
                    (certificate_pdf, certificate_hash, evidence_id),
                )
                self._append_custody(evidence_id, "CERTIFICATE_GENERATED", certificate_hash)
                self.connection.commit()
            except Exception:
                self.connection.rollback()
                raise
        return certificate_pdf, certificate_hash
