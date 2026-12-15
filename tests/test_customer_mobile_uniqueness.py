"""Database-level canonical mobile uniqueness migration tests."""
import pytest
from sqlalchemy import create_engine

import app.database as database


def _legacy_customer_engine(path):
    engine = create_engine(f"sqlite:///{path}")
    with engine.begin() as conn:
        conn.exec_driver_sql(
            'CREATE TABLE "Customer" ('
            'customer_id VARCHAR PRIMARY KEY, '
            'name VARCHAR NOT NULL, '
            'mobile VARCHAR)'
        )
    return engine


def test_mobile_uniqueness_migration_preserves_existing_values_and_adds_canonical_index(
    monkeypatch, tmp_path
):
    engine = _legacy_customer_engine(tmp_path / "customer_mobile.db")
    with engine.begin() as conn:
        conn.exec_driver_sql(
            'INSERT INTO "Customer" (customer_id, name, mobile) VALUES (?, ?, ?)',
            ("C-1", "Legacy formatted", "۰۹۱۲۳۴۵۶۷۸۹"),
        )

    engine.dispose()  # Ensure the newly registered SQLite UDF is installed on the next connection.
    monkeypatch.setattr(database, "engine", engine)
    database._ensure_customer_mobile_uniqueness()

    with engine.connect() as conn:
        assert conn.exec_driver_sql(
            'SELECT mobile FROM "Customer" WHERE customer_id = ?',
            ("C-1",),
        ).scalar_one() == "۰۹۱۲۳۴۵۶۷۸۹"
        indexes = {
            row[1] for row in conn.exec_driver_sql('PRAGMA index_list("Customer")')
        }
        assert "uq_customer_mobile_canonical" in indexes

    with engine.begin() as conn:
        with pytest.raises(Exception):
            conn.exec_driver_sql(
                'INSERT INTO "Customer" (customer_id, name, mobile) VALUES (?, ?, ?)',
                ("C-2", "Duplicate", "09123456789"),
            )
    engine.dispose()


def test_mobile_uniqueness_migration_stops_on_legacy_canonical_duplicates_without_mutation(
    monkeypatch, tmp_path
):
    engine = _legacy_customer_engine(tmp_path / "customer_mobile_duplicates.db")
    with engine.begin() as conn:
        conn.exec_driver_sql(
            'INSERT INTO "Customer" (customer_id, name, mobile) VALUES (?, ?, ?)',
            ("C-1", "Legacy Persian digits", "۰۹۱۲۳۴۵۶۷۸۹"),
        )
        conn.exec_driver_sql(
            'INSERT INTO "Customer" (customer_id, name, mobile) VALUES (?, ?, ?)',
            ("C-2", "Legacy ASCII digits", "09123456789"),
        )

    engine.dispose()
    monkeypatch.setattr(database, "engine", engine)
    with pytest.raises(RuntimeError, match="canonical duplicate records"):
        database._ensure_customer_mobile_uniqueness()

    with engine.connect() as conn:
        rows = conn.exec_driver_sql(
            'SELECT customer_id, mobile FROM "Customer" ORDER BY customer_id'
        ).all()
        assert rows == [
            ("C-1", "۰۹۱۲۳۴۵۶۷۸۹"),
            ("C-2", "09123456789"),
        ]
        indexes = {
            row[1] for row in conn.exec_driver_sql('PRAGMA index_list("Customer")')
        }
        assert "uq_customer_mobile_canonical" not in indexes
    engine.dispose()
