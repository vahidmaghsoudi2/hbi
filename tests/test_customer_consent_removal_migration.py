"""SQLite migration coverage for removing legacy customer consent fields."""
from sqlalchemy import create_engine, inspect

import app.database as database


def test_customer_consent_migration_removes_inline_legacy_check_and_preserves_rows(monkeypatch, tmp_path):
    db_path = tmp_path / "legacy_consent.db"
    legacy_engine = create_engine(f"sqlite:///{db_path}")
    with legacy_engine.begin() as conn:
        conn.exec_driver_sql(
            'CREATE TABLE "Customer" ('
            'customer_id VARCHAR PRIMARY KEY, '
            'name VARCHAR NOT NULL, '
            'mobile VARCHAR, '
            'consent_to_store_data BOOLEAN NOT NULL DEFAULT 1, '
            'consent_date DATETIME, '
            'CHECK ("consent_to_store_data" IN (0, 1))'
            ')'
        )
        conn.exec_driver_sql(
            'INSERT INTO "Customer" '
            '(customer_id, name, mobile, consent_to_store_data, consent_date) '
            'VALUES (?, ?, ?, ?, ?)',
            ("CUST_OLD_1", "Legacy Customer", "09130009999", 1, "2026-01-01"),
        )
        conn.exec_driver_sql(
            'CREATE VIEW "CustomerPurchaseHistory" AS '
            'SELECT customer_id, name FROM "Customer"'
        )
        # Simulate a leftover staging table from a previously interrupted startup.
        conn.exec_driver_sql(
            'CREATE TABLE "Customer__no_consent_new" (customer_id VARCHAR PRIMARY KEY, name VARCHAR)'
        )
        conn.exec_driver_sql(
            'INSERT INTO "Customer__no_consent_new" (customer_id, name) VALUES (?, ?)',
            ("STALE_PARTIAL", "Must not replace original"),
        )

    monkeypatch.setattr(database, "engine", legacy_engine)
    database._remove_customer_consent_columns()

    columns = {column["name"] for column in inspect(legacy_engine).get_columns("Customer")}
    assert "consent_to_store_data" not in columns
    assert "consent_date" not in columns
    with legacy_engine.connect() as conn:
        row = conn.exec_driver_sql(
            'SELECT customer_id, name, mobile FROM "Customer"'
        ).one()
        ddl = conn.exec_driver_sql(
            "SELECT sql FROM sqlite_master WHERE type='table' AND name='Customer'"
        ).scalar_one()
        assert conn.exec_driver_sql("PRAGMA foreign_key_check").fetchall() == []
        view_row = conn.exec_driver_sql(
            'SELECT customer_id, name FROM "CustomerPurchaseHistory"'
        ).one()
    assert tuple(view_row) == ("CUST_OLD_1", "Legacy Customer")
    assert tuple(row) == ("CUST_OLD_1", "Legacy Customer", "09130009999")
    assert "consent_to_store_data" not in ddl.lower()
    assert "consent_date" not in ddl.lower()
    legacy_engine.dispose()
