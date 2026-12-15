"""SQLite database-level regression tests for canonical customer mobile uniqueness."""
import pytest
from sqlalchemy import create_engine
from sqlalchemy.exc import IntegrityError

import app.database as database


def _customer_engine(path):
    engine = create_engine(f"sqlite:///{path}")
    with engine.begin() as conn:
        conn.exec_driver_sql(
            'CREATE TABLE "Customer" (customer_id VARCHAR PRIMARY KEY, mobile VARCHAR)'
        )
    return engine


def test_sqlite_mobile_migration_preserves_legacy_values_and_enforces_canonical_unique_index(
    monkeypatch, tmp_path
):
    engine = _customer_engine(tmp_path / "customer_mobile.db")
    original_mobile = "۰۹۱۲-۳۴۵۶۷۸۹"
    with engine.begin() as conn:
        conn.exec_driver_sql(
            'INSERT INTO "Customer" (customer_id, mobile) VALUES (?, ?)',
            ("C-LEGACY", original_mobile),
        )

    monkeypatch.setattr(database, "engine", engine)
    database._ensure_customer_mobile_uniqueness()

    with engine.connect() as conn:
        stored = conn.exec_driver_sql(
            'SELECT mobile FROM "Customer" WHERE customer_id = ?', ("C-LEGACY",)
        ).scalar_one()
        assert stored == original_mobile
        indexes = {
            row[1] for row in conn.exec_driver_sql('PRAGMA index_list("Customer")')
        }
        assert "uq_customer_mobile_canonical" in indexes

    # A differently formatted Persian/Arabic/ASCII equivalent cannot be
    # inserted, even when bypassing CustomerService and the API layer.
    with pytest.raises(IntegrityError):
        with engine.begin() as conn:
            conn.exec_driver_sql(
                'INSERT INTO "Customer" (customer_id, mobile) VALUES (?, ?)',
                ("C-DUPLICATE", "09123456789"),
            )

    # Guest records and blank legacy mobile values remain outside uniqueness.
    with engine.begin() as conn:
        conn.exec_driver_sql(
            'INSERT INTO "Customer" (customer_id, mobile) VALUES (?, ?)',
            ("C-GUEST-1", None),
        )
        conn.exec_driver_sql(
            'INSERT INTO "Customer" (customer_id, mobile) VALUES (?, ?)',
            ("C-GUEST-2", ""),
        )
    engine.dispose()


def test_sqlite_mobile_migration_fails_closed_on_existing_canonical_duplicates(
    monkeypatch, tmp_path
):
    engine = _customer_engine(tmp_path / "customer_mobile_duplicates.db")
    with engine.begin() as conn:
        conn.exec_driver_sql(
            'INSERT INTO "Customer" (customer_id, mobile) VALUES (?, ?)',
            ("C-DUP-1", "۰۹۱۲۳۴۵۶۷۸۹"),
        )
        conn.exec_driver_sql(
            'INSERT INTO "Customer" (customer_id, mobile) VALUES (?, ?)',
            ("C-DUP-2", "٠٩١٢٣٤٥٦٧٨٩"),
        )

    monkeypatch.setattr(database, "engine", engine)
    with pytest.raises(RuntimeError, match="canonical duplicate records"):
        database._ensure_customer_mobile_uniqueness()

    with engine.connect() as conn:
        rows = conn.exec_driver_sql(
            'SELECT customer_id, mobile FROM "Customer" ORDER BY customer_id'
        ).all()
        assert rows == [
            ("C-DUP-1", "۰۹۱۲۳۴۵۶۷۸۹"),
            ("C-DUP-2", "٠٩١٢٣٤٥٦٧٨٩"),
        ]
        indexes = {
            row[1] for row in conn.exec_driver_sql('PRAGMA index_list("Customer")')
        }
        assert "uq_customer_mobile_canonical" not in indexes
    engine.dispose()


def test_sqlite_unique_mobile_index_serializes_concurrent_duplicate_inserts(
    monkeypatch, tmp_path
):
    from concurrent.futures import ThreadPoolExecutor
    from threading import Barrier

    engine = _customer_engine(tmp_path / "customer_mobile_concurrent.db")
    monkeypatch.setattr(database, "engine", engine)
    database._ensure_customer_mobile_uniqueness()
    barrier = Barrier(2)

    def insert_same_mobile(customer_id):
        barrier.wait(timeout=5)
        try:
            with engine.begin() as conn:
                conn.exec_driver_sql(
                    'INSERT INTO "Customer" (customer_id, mobile) VALUES (?, ?)',
                    (customer_id, "09123456789"),
                )
            return "inserted"
        except IntegrityError:
            return "duplicate"

    with ThreadPoolExecutor(max_workers=2) as pool:
        outcomes = list(pool.map(insert_same_mobile, ("C-RACE-1", "C-RACE-2")))

    assert sorted(outcomes) == ["duplicate", "inserted"]
    with engine.connect() as conn:
        assert conn.exec_driver_sql(
            'SELECT count(*) FROM "Customer" WHERE mobile = ?', ("09123456789",)
        ).scalar_one() == 1
    engine.dispose()
