"""Real PostgreSQL coverage for canonical mobile uniqueness and customer-owned follow-ups."""
import os
from uuid import uuid4

import pytest
from sqlalchemy import create_engine, inspect, text
from sqlalchemy.exc import IntegrityError

import app.database as database


def test_postgres_customer_mobile_and_followup_migrations_are_safe_and_idempotent(monkeypatch):
    url = os.getenv("HBI_TEST_POSTGRES_URL")
    if not url:
        pytest.skip("HBI_TEST_POSTGRES_URL is not configured")

    admin_engine = create_engine(url, pool_pre_ping=True)
    schema = f"hbi_customer_migrations_{uuid4().hex}"
    with admin_engine.begin() as conn:
        conn.exec_driver_sql(f'CREATE SCHEMA "{schema}"')
    engine = create_engine(
        url,
        connect_args={"options": f"-csearch_path={schema}"},
        pool_pre_ping=True,
    )
    monkeypatch.setattr(database, "engine", engine)

    try:
        with engine.begin() as conn:
            conn.exec_driver_sql(
                'CREATE TABLE "Customer" (customer_id VARCHAR PRIMARY KEY, mobile VARCHAR)'
            )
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
                'case_id VARCHAR NOT NULL REFERENCES "Case"(case_id) ON DELETE CASCADE, '
                'recommendation_id VARCHAR REFERENCES "Recommendation"(recommendation_id) ON DELETE SET NULL, '
                'feedback_id VARCHAR REFERENCES "Feedback"(feedback_id) ON DELETE SET NULL, '
                'scheduled_at TIMESTAMP NOT NULL, '
                'status VARCHAR NOT NULL DEFAULT \'SCHEDULED\', '
                'created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP, '
                'created_by VARCHAR NOT NULL, '
                'updated_at TIMESTAMP, '
                'updated_by VARCHAR, '
                'completed_at TIMESTAMP, '
                'cancelled_at TIMESTAMP'
                ')'
            )
            conn.exec_driver_sql(
                'INSERT INTO "Customer" (customer_id, mobile) VALUES (%s, %s)',
                ("C-PG-1", "۰۹۱۲۳۴۵۶۷۸۹"),
            )
            conn.exec_driver_sql(
                'INSERT INTO "Customer" (customer_id, mobile) VALUES (%s, %s)',
                ("C-PG-2", "٠٩١٢٣٤٥٦٧٨٩"),
            )
            conn.exec_driver_sql(
                'INSERT INTO "Case" (case_id, customer_id) VALUES (%s, %s)',
                ("CASE-PG-1", "C-PG-1"),
            )
            conn.exec_driver_sql(
                'INSERT INTO "FollowUp" (follow_up_id, case_id, scheduled_at, created_by) '
                'VALUES (%s, %s, CURRENT_TIMESTAMP, %s)',
                ("FU-PG-1", "CASE-PG-1", "operator-pg"),
            )

        with pytest.raises(RuntimeError, match="canonical duplicate records"):
            database._ensure_customer_mobile_uniqueness()

        with engine.connect() as conn:
            original = conn.exec_driver_sql(
                'SELECT customer_id, mobile FROM "Customer" ORDER BY customer_id'
            ).all()
            assert original == [
                ("C-PG-1", "۰۹۱۲۳۴۵۶۷۸۹"),
                ("C-PG-2", "٠٩١٢٣٤٥٦٧٨٩"),
            ]
            assert conn.execute(
                text(
                    "SELECT count(*) FROM pg_indexes "
                    "WHERE schemaname = :schema AND tablename = 'Customer' "
                    "AND indexname = 'uq_customer_mobile_canonical'"
                ),
                {"schema": schema},
            ).scalar_one() == 0

        with engine.begin() as conn:
            conn.exec_driver_sql('DELETE FROM "Customer" WHERE customer_id = %s', ("C-PG-2",))
        database._ensure_customer_mobile_uniqueness()

        with pytest.raises(IntegrityError):
            with engine.begin() as conn:
                conn.exec_driver_sql(
                    'INSERT INTO "Customer" (customer_id, mobile) VALUES (%s, %s)',
                    ("C-PG-2", "09123456789"),
                )

        database._ensure_followup_customer_link()
        database._ensure_followup_customer_link()

        followup_columns = {
            item["name"]: item for item in inspect(engine).get_columns("FollowUp")
        }
        assert followup_columns["case_id"]["nullable"] is True
        assert followup_columns["customer_id"]["nullable"] is False
        customer_fks = [
            item for item in inspect(engine).get_foreign_keys("FollowUp")
            if item.get("referred_table") == "Customer"
            and item.get("constrained_columns") == ["customer_id"]
        ]
        assert len(customer_fks) == 1

        with engine.begin() as conn:
            legacy = conn.exec_driver_sql(
                'SELECT follow_up_id, case_id, customer_id FROM "FollowUp"'
            ).one()
            assert tuple(legacy) == ("FU-PG-1", "CASE-PG-1", "C-PG-1")
            conn.exec_driver_sql(
                'INSERT INTO "FollowUp" (follow_up_id, case_id, customer_id, scheduled_at, created_by) '
                'VALUES (%s, NULL, %s, CURRENT_TIMESTAMP, %s)',
                ("FU-PG-DIRECT", "C-PG-1", "operator-pg"),
            )
            assert conn.exec_driver_sql(
                'SELECT customer_id FROM "FollowUp" WHERE follow_up_id = %s',
                ("FU-PG-DIRECT",),
            ).scalar_one() == "C-PG-1"
    finally:
        engine.dispose()
        with admin_engine.begin() as conn:
            conn.exec_driver_sql(f'DROP SCHEMA IF EXISTS "{schema}" CASCADE')
        admin_engine.dispose()
