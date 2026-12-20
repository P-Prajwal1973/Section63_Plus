import hashlib
import sqlite3
import tempfile
import unittest
from pathlib import Path

from app.storage import Store


class StoreCertificateTests(unittest.TestCase):
    def setUp(self):
        self.temp_dir = tempfile.TemporaryDirectory()
        self.store = Store(Path(self.temp_dir.name) / "section63.sqlite3")

    def tearDown(self):
        self.store.connection.close()
        self.temp_dir.cleanup()

    def test_saves_certificate_hash_once_and_records_it_in_custody(self):
        self.store.create_job(
            "job-1", "EV-1234", "evidence.mp4", Path("evidence.mp4"), "e" * 64
        )
        self.store.update_job("job-1", "done", result={})

        pdf = b"%PDF-1.4 test certificate"
        expected_hash = hashlib.sha256(pdf).hexdigest()
        stored_pdf, stored_hash = self.store.save_certificate("EV-1234", pdf)

        self.assertEqual(stored_pdf, pdf)
        self.assertEqual(stored_hash, expected_hash)

        database_path = self.store.path
        self.store.connection.close()
        self.store = Store(database_path)
        self.assertEqual(
            self.store.get_certificate("EV-1234"), (pdf, expected_hash)
        )

        log = self.store.custody_log("EV-1234")
        certificate_events = [
            entry for entry in log["entries"]
            if entry["action"] == "CERTIFICATE_GENERATED"
        ]
        self.assertTrue(log["chainValid"])
        self.assertEqual(len(certificate_events), 1)
        self.assertEqual(certificate_events[0]["fileHash"], expected_hash)

        later_pdf, later_hash = self.store.save_certificate(
            "EV-1234", b"%PDF-1.4 different bytes"
        )
        self.assertEqual((later_pdf, later_hash), (pdf, expected_hash))
        self.assertEqual(len(self.store.custody_log("EV-1234")["entries"]), 2)

    def test_adds_certificate_columns_to_an_existing_database(self):
        self.store.connection.close()
        legacy_path = Path(self.temp_dir.name) / "legacy.sqlite3"
        connection = sqlite3.connect(legacy_path)
        try:
            connection.execute(
                """
                CREATE TABLE jobs (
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
                )
                """
            )
        finally:
            connection.close()
        migrated_store = Store(legacy_path)
        try:
            columns = {
                row["name"]
                for row in migrated_store.connection.execute("PRAGMA table_info(jobs)")
            }
            self.assertIn("certificate_pdf", columns)
            self.assertIn("certificate_hash", columns)
            migrated_store.create_job(
                "job-2", "EV-5678", "evidence.mp4", Path("evidence.mp4"), "f" * 64
            )
        finally:
            migrated_store.connection.close()


if __name__ == "__main__":
    unittest.main()
