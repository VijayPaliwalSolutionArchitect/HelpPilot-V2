"""backend/tests/test_backup_restore.py — Verified SQLite Online Backup & Restore Drill."""

from __future__ import annotations
import tempfile
import time
from pathlib import Path
from app.database.connection import Database


def test_sqlite_online_backup_restore_and_integrity(test_db):
    with tempfile.TemporaryDirectory() as tmpdir:
        backup_file = str(Path(tmpdir) / "helppilot_snapshot.db")

        # 1. Measure backup duration
        t0 = time.perf_counter()
        test_db.backup_to_file(backup_file)
        backup_duration_ms = (time.perf_counter() - t0) * 1000.0

        assert Path(backup_file).exists()
        assert Path(backup_file).stat().st_size > 0
        assert backup_duration_ms < 500.0  # High-speed snapshot drill

        # 2. Restore into fresh clean database instance
        t1 = time.perf_counter()
        restored_db = Database(backup_file)
        restore_duration_ms = (time.perf_counter() - t1) * 1000.0

        assert restore_duration_ms < 500.0
        assert restored_db.integrity_check() == "ok"

        # 3. Verify row counts across critical tables
        cur_orig = test_db.conn.cursor()
        cur_rest = restored_db.conn.cursor()

        tables = ["sop_documents", "runbooks", "tickets", "executions", "approvals", "audit_logs"]
        for t in tables:
            cur_orig.execute(f"SELECT COUNT(*) FROM {t}")
            cnt_orig = cur_orig.fetchone()[0]
            cur_rest.execute(f"SELECT COUNT(*) FROM {t}")
            cnt_rest = cur_rest.fetchone()[0]
            assert cnt_orig == cnt_rest, f"Row count mismatch on table {t}: {cnt_orig} vs {cnt_rest}"

        restored_db.close()
