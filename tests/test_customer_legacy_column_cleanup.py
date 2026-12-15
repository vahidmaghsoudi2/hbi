"""Legacy Customer schema cleanup preserves customer data and relationships."""
from __future__ import annotations

import sqlite3

from sqlalchemy import create_engine, event

import app.database as database_module


def test_customer_legacy_columns_are_removed_without_losing_relationships(monkeypatch, tmp_path):
    db_path = tmp_path / "legacy_customer.db"
    test_engine = create_engine(f"sqlite:///{db_path}")

    @event.listens_for(test_engine, "connect")
    def _enable_foreign_keys(dbapi_connection, _connection_record):
        dbapi_connection.execute("PRAGMA foreign_keys=ON")

    with test_engine.begin() as conn:
        conn.exec_driver_sql(
            """
            CREATE TABLE "Customer" (
                customer_id VARCHAR NOT NULL,
                name VARCHAR NOT NULL,
                consent_to_store_data INTEGER DEFAULT '0' NOT NULL,
                consent_date DATETIME,
                CONSTRAINT ck_customer_consent_to_store_data
                    CHECK (consent_to_store_data IN (0, 1)),
                PRIMARY KEY (customer_id)
            )
            """
        )
        conn.exec_driver_sql(
            """
            CREATE TABLE "Case" (
                case_id VARCHAR PRIMARY KEY,
                customer_id VARCHAR NOT NULL,
                FOREIGN KEY(customer_id) REFERENCES Customer(customer_id)
            )
            """
        )
        conn.exec_driver_sql(
            'CREATE INDEX "ix_customer_name" ON "Customer"(name)'
        )
        conn.exec_driver_sql(
            """
            CREATE TRIGGER "trg_customer_name_audit"
            AFTER UPDATE OF name ON "Customer"
            BEGIN
                SELECT 1;
            END
            """
        )
        conn.exec_driver_sql(
            'INSERT INTO "Customer" (customer_id, name, consent_to_store_data) '
            "VALUES ('C-LEGACY-1', 'Sara', 1)"
        )
        conn.exec_driver_sql(
            'INSERT INTO "Case" (case_id, customer_id) VALUES ("CASE-LEGACY-1", "C-LEGACY-1")'
        )

    monkeypatch.setattr(database_module, "engine", test_engine)
    database_module._remove_customer_consent_columns()
    database_module._remove_customer_consent_columns()  # migration is idempotent

    with test_engine.connect() as conn:
        columns = {row[1] for row in conn.exec_driver_sql('PRAGMA table_info("Customer")')}
        assert "consent_to_store_data" not in columns
        assert "consent_date" not in columns
        assert conn.exec_driver_sql(
            'SELECT customer_id, name FROM "Customer"'
        ).fetchone() == ("C-LEGACY-1", "Sara")
        assert conn.exec_driver_sql(
            'SELECT case_id, customer_id FROM "Case"'
        ).fetchone() == ("CASE-LEGACY-1", "C-LEGACY-1")
        objects = {
            row[0] for row in conn.exec_driver_sql(
                "SELECT name FROM sqlite_master WHERE type IN ('index', 'trigger')"
            )
        }
        assert "ix_customer_name" in objects
        assert "trg_customer_name_audit" in objects
        assert conn.exec_driver_sql("PRAGMA foreign_key_check").fetchall() == []
        raw = conn.connection.driver_connection
        cursor = raw.cursor()
        try:
            try:
                cursor.execute(
                    'INSERT INTO "Case" (case_id, customer_id) VALUES ("CASE-INVALID", "MISSING")'
                )
            except sqlite3.IntegrityError:
                pass
            else:
                raise AssertionError("Customer foreign-key enforcement was not restored")
        finally:
            cursor.close()

    test_engine.dispose()
