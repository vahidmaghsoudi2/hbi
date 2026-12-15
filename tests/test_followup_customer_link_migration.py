"""Safe SQLite migration tests for customer-owned, optionally case-linked follow-ups."""
import pytest
from sqlalchemy import create_engine

import app.database as database


def _legacy_followup_engine(path):
    engine = create_engine(f"sqlite:///{path}")
    with engine.begin() as conn:
        conn.exec_driver_sql('CREATE TABLE "Customer" (customer_id VARCHAR PRIMARY KEY)')
        conn.exec_driver_sql(
            'CREATE TABLE "Case" (case_id VARCHAR PRIMARY KEY, customer_id VARCHAR NOT NULL)'
        )
        conn.exec_driver_sql(
            'CREATE TABLE "Recommendation" (recommendation_id VARCHAR PRIMARY KEY)'
        )
        conn.exec_driver_sql(
            'CREATE TABLE "Feedback" (feedback_id VARCHAR PRIMARY KEY)'
        )
        conn.exec_driver_sql(
            'CREATE TABLE "FollowUp" ('
            'follow_up_id VARCHAR PRIMARY KEY, '
            'case_id VARCHAR NOT NULL, '
            'recommendation_id VARCHAR, '
            'feedback_id VARCHAR, '
            'scheduled_at DATETIME NOT NULL, '
            'status VARCHAR NOT NULL DEFAULT \'SCHEDULED\', '
            'created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP, '
            'created_by VARCHAR NOT NULL, '
            'updated_at DATETIME, '
            'updated_by VARCHAR, '
            'completed_at DATETIME, '
            'cancelled_at DATETIME, '
            'FOREIGN KEY(case_id) REFERENCES "Case"(case_id) ON DELETE CASCADE, '
            'FOREIGN KEY(recommendation_id) REFERENCES "Recommendation"(recommendation_id) ON DELETE SET NULL, '
            'FOREIGN KEY(feedback_id) REFERENCES "Feedback"(feedback_id) ON DELETE SET NULL'
            ')'
        )
        conn.exec_driver_sql('INSERT INTO "Customer" (customer_id) VALUES (?)', ("C-1",))
        conn.exec_driver_sql(
            'INSERT INTO "Case" (case_id, customer_id) VALUES (?, ?)', ("CASE-1", "C-1")
        )
    return engine


def test_followup_migration_backfills_customer_and_preserves_case_history(monkeypatch, tmp_path):
    engine = _legacy_followup_engine(tmp_path / "followups.db")
    with engine.begin() as conn:
        conn.exec_driver_sql(
            'INSERT INTO "FollowUp" (follow_up_id, case_id, scheduled_at, status, created_by) '
            'VALUES (?, ?, ?, ?, ?)',
            ("FU-1", "CASE-1", "2026-12-30 10:00:00", "SCHEDULED", "operator-1"),
        )

    monkeypatch.setattr(database, "engine", engine)
    database._ensure_followup_customer_link()

    with engine.connect() as conn:
        columns = {
            row[1]: {"notnull": row[3]}
            for row in conn.exec_driver_sql('PRAGMA table_info("FollowUp")')
        }
        assert columns["case_id"]["notnull"] == 0
        assert columns["customer_id"]["notnull"] == 1
        row = conn.exec_driver_sql(
            'SELECT follow_up_id, case_id, customer_id, scheduled_at, status, created_by '
            'FROM "FollowUp" WHERE follow_up_id = ?',
            ("FU-1",),
        ).one()
        assert tuple(row) == (
            "FU-1", "CASE-1", "C-1", "2026-12-30 10:00:00", "SCHEDULED", "operator-1"
        )
        assert conn.exec_driver_sql("PRAGMA foreign_key_check").all() == []

    with engine.begin() as conn:
        conn.exec_driver_sql(
            'INSERT INTO "FollowUp" (follow_up_id, case_id, customer_id, scheduled_at, status, created_by) '
            'VALUES (?, NULL, ?, ?, ?, ?)',
            ("FU-DIRECT", "C-1", "2027-01-10 09:00:00", "SCHEDULED", "operator-2"),
        )
        assert conn.exec_driver_sql(
            'SELECT customer_id FROM "FollowUp" WHERE follow_up_id = ?', ("FU-DIRECT",)
        ).scalar_one() == "C-1"
    engine.dispose()


def test_followup_migration_stops_without_mutating_orphaned_legacy_rows(monkeypatch, tmp_path):
    engine = _legacy_followup_engine(tmp_path / "followups_orphan.db")
    with engine.begin() as conn:
        conn.exec_driver_sql(
            'INSERT INTO "Case" (case_id, customer_id) VALUES (?, ?)',
            ("CASE-ORPHAN", "C-MISSING"),
        )
        conn.exec_driver_sql(
            'INSERT INTO "FollowUp" (follow_up_id, case_id, scheduled_at, status, created_by) '
            'VALUES (?, ?, ?, ?, ?)',
            ("FU-ORPHAN", "CASE-ORPHAN", "2026-12-30 10:00:00", "SCHEDULED", "operator-1"),
        )

    monkeypatch.setattr(database, "engine", engine)
    with pytest.raises(RuntimeError, match="cannot be linked to a customer"):
        database._ensure_followup_customer_link()

    with engine.connect() as conn:
        columns = {row[1] for row in conn.exec_driver_sql('PRAGMA table_info("FollowUp")')}
        assert "customer_id" not in columns
        assert conn.exec_driver_sql(
            'SELECT follow_up_id, case_id FROM "FollowUp"'
        ).all() == [("FU-ORPHAN", "CASE-ORPHAN")]
    engine.dispose()
