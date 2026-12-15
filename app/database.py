from sqlalchemy import create_engine, event, text, inspect
from sqlalchemy.orm import sessionmaker
from app.models.base import Base
import os
import re

DATABASE_URL = os.getenv("DATABASE_URL", "sqlite:///./data/hbi.db")

engine = create_engine(DATABASE_URL, connect_args={"check_same_thread": False})


def _normalize_mobile_sql(value):
    """SQLite helper: normalize Persian/Arabic digits and validate Iranian mobiles."""
    if value is None:
        return None
    translation = str.maketrans(
        "۰۱۲۳۴۵۶۷۸۹٠١٢٣٤٥٦٧٨٩",
        "01234567890123456789",
    )
    candidate = str(value).translate(translation)
    candidate = re.sub(r"[\s\-()]", "", candidate)
    return candidate if re.fullmatch(r"09[0-9]{9}", candidate) else None


@event.listens_for(engine, "connect")
def set_sqlite_pragma(dbapi_connection, connection_record):
    if engine.dialect.name != "sqlite":
        return
    dbapi_connection.create_function("hbi_normalize_mobile", 1, _normalize_mobile_sql, deterministic=True)
    cursor = dbapi_connection.cursor()
    cursor.execute("PRAGMA foreign_keys=ON")
    cursor.close()

SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

def get_db():
    db = SessionLocal()
    try:
        yield db
        db.commit()
    except Exception:
        db.rollback()
        raise
    finally:
        db.close()

def _ensure_recommendation_trace_columns():
    """Additive compatibility migration for Decision-Quality trace fields."""
    inspector = inspect(engine)
    if "Recommendation" not in inspector.get_table_names():
        return
    columns = {c["name"] for c in inspector.get_columns("Recommendation")}
    with engine.begin() as conn:
        if "evidence_refs" not in columns:
            conn.execute(text('ALTER TABLE "Recommendation" ADD COLUMN evidence_refs TEXT'))
        if "warnings" not in columns:
            conn.execute(text('ALTER TABLE "Recommendation" ADD COLUMN warnings TEXT'))
    sale_item_inspector = inspect(engine)
    if "SaleItem" not in sale_item_inspector.get_table_names():
        return
    sale_item_columns = {c["name"] for c in sale_item_inspector.get_columns("SaleItem")}
    with engine.begin() as conn:
        if "recommendation_id" not in sale_item_columns:
            conn.execute(text('ALTER TABLE "SaleItem" ADD COLUMN recommendation_id TEXT'))


def _ensure_accounting_control_columns():
    """Additive columns for payment/sale idempotency (Accounting baseline §5)."""
    inspector = inspect(engine)
    tables = inspector.get_table_names()
    with engine.begin() as conn:
        if "Payment" in tables:
            cols = {c["name"] for c in inspector.get_columns("Payment")}
            if "idempotency_key" not in cols:
                conn.execute(text('ALTER TABLE "Payment" ADD COLUMN idempotency_key TEXT'))
        if "Sale" in tables:
            cols = {c["name"] for c in inspector.get_columns("Sale")}
            if "idempotency_key" not in cols:
                conn.execute(text('ALTER TABLE "Sale" ADD COLUMN idempotency_key TEXT'))
            if "document_status" not in cols:
                conn.execute(text('ALTER TABLE "Sale" ADD COLUMN document_status TEXT DEFAULT \'ACTIVE\''))


def _ensure_sale_customer_optional():
    """Allow direct/walk-in sales on legacy SQLite databases without losing history."""
    if engine.dialect.name != "sqlite":
        return
    with engine.connect() as conn:
        if "Sale" not in inspect(conn).get_table_names():
            return
        info = conn.exec_driver_sql('PRAGMA table_info("Sale")').fetchall()
        customer_col = next((row for row in info if row[1] == "customer_id"), None)
        if customer_col is None or int(customer_col[3]) == 0:
            return
        ddl_row = conn.exec_driver_sql(
            "SELECT sql FROM sqlite_master WHERE type='table' AND name='Sale'"
        ).fetchone()
        if not ddl_row or not ddl_row[0]:
            raise RuntimeError("Cannot migrate Sale.customer_id: table DDL unavailable")
        import re
        ddl = ddl_row[0]
        new_ddl, replacements = re.subn(
            r'(\bcustomer_id\b\s+VARCHAR)\s+NOT\s+NULL\b',
            r'\1',
            ddl,
            count=1,
            flags=re.IGNORECASE,
        )
        if replacements != 1:
            raise RuntimeError("Cannot safely identify Sale.customer_id NOT NULL constraint")
        new_ddl, renamed = re.subn(
            r'^\s*CREATE\s+TABLE\s+(?:IF\s+NOT\s+EXISTS\s+)?["\[]?Sale["\]]?',
            'CREATE TABLE "Sale__direct_sale_new"',
            new_ddl,
            count=1,
            flags=re.IGNORECASE,
        )
        if renamed != 1:
            raise RuntimeError("Cannot safely rename Sale table DDL for rebuild")

        columns = [row[1] for row in info]
        quoted = ", ".join('"' + name.replace('"', '""') + '"' for name in columns)
        objects = conn.exec_driver_sql(
            "SELECT type, name, sql FROM sqlite_master "
            "WHERE tbl_name='Sale' AND type IN ('index','trigger') AND sql IS NOT NULL"
        ).fetchall()
        conn.commit()
        # SQLite ignores PRAGMA foreign_keys changes inside an active transaction.
        # Set it through the raw DB-API connection after committing, before SQLAlchemy
        # starts the DDL transaction, and verify that SQLite actually applied it.
        raw_connection = conn.connection.driver_connection
        pragma_cursor = raw_connection.cursor()
        try:
            pragma_cursor.execute("PRAGMA foreign_keys=OFF")
            pragma_cursor.execute("PRAGMA foreign_keys")
            foreign_keys_disabled = pragma_cursor.fetchone()[0] == 0
        finally:
            pragma_cursor.close()
        if not foreign_keys_disabled:
            raise RuntimeError("Cannot safely migrate Sale.customer_id: SQLite foreign keys remained enabled")
        try:
            conn.exec_driver_sql(new_ddl)
            conn.exec_driver_sql(
                f'INSERT INTO "Sale__direct_sale_new" ({quoted}) SELECT {quoted} FROM "Sale"'
            )
            conn.exec_driver_sql('DROP TABLE "Sale"')
            conn.exec_driver_sql('ALTER TABLE "Sale__direct_sale_new" RENAME TO "Sale"')
            for kind, _name, sql in objects:
                conn.exec_driver_sql(sql)
            conn.commit()
        except Exception:
            conn.rollback()
            raise
        finally:
            # Restore enforcement outside any SQLAlchemy-managed transaction.
            conn.commit()
            pragma_cursor = raw_connection.cursor()
            try:
                pragma_cursor.execute("PRAGMA foreign_keys=ON")
                pragma_cursor.execute("PRAGMA foreign_keys")
                foreign_keys_enabled = pragma_cursor.fetchone()[0] == 1
            finally:
                pragma_cursor.close()
            if not foreign_keys_enabled:
                raise RuntimeError("SQLite foreign-key enforcement could not be restored after Sale migration")
        violations = conn.exec_driver_sql("PRAGMA foreign_key_check").fetchall()
        if violations:
            raise RuntimeError(f"Foreign-key violations after Sale migration: {violations[:5]}")


def _ensure_customer_family_name_column():
    """Additive, backward-safe identity field for existing SQLite databases."""
    inspector = inspect(engine)
    if "Customer" not in inspector.get_table_names():
        return
    columns = {c["name"] for c in inspector.get_columns("Customer")}
    if "family_name" not in columns:
        with engine.begin() as conn:
            conn.execute(text('ALTER TABLE "Customer" ADD COLUMN family_name VARCHAR'))
    # Existing rows intentionally remain NULL: never infer a family name from
    # the legacy name field or overwrite historical identity data.


def _ensure_product_knowledge_columns():
    """Additive columns for structured roles/other attrs and domain status."""
    inspector = inspect(engine)
    if "ProductKnowledge" not in inspector.get_table_names():
        return
    columns = {c["name"] for c in inspector.get_columns("ProductKnowledge")}
    with engine.begin() as conn:
        if "other_attributes" not in columns:
            conn.execute(text('ALTER TABLE "ProductKnowledge" ADD COLUMN other_attributes TEXT'))
        if "domain_evidence_status" not in columns:
            conn.execute(
                text('ALTER TABLE "ProductKnowledge" ADD COLUMN domain_evidence_status TEXT')
            )


def _ensure_product_problem_link_assessment_event_immutable_triggers(target_engine=None):
    """Install creator-event immutability guards even when the table predates this code."""
    target = target_engine or engine
    if target.dialect.name != "sqlite":
        return
    if "ProductProblemLinkAssessmentEvent" not in inspect(target).get_table_names():
        return

    def _install(conn):
        conn.exec_driver_sql(
            'CREATE TRIGGER IF NOT EXISTS "trg_ppl_assessment_event_no_update" '
            'BEFORE UPDATE ON "ProductProblemLinkAssessmentEvent" '
            "BEGIN SELECT RAISE(ABORT, 'ProductProblemLinkAssessmentEvent is append-only'); END"
        )
        conn.exec_driver_sql(
            'CREATE TRIGGER IF NOT EXISTS "trg_ppl_assessment_event_no_delete" '
            'BEFORE DELETE ON "ProductProblemLinkAssessmentEvent" '
            "BEGIN SELECT RAISE(ABORT, 'ProductProblemLinkAssessmentEvent is append-only'); END"
        )

    # Accept an existing Connection for tests/migrations already inside a
    # transaction; otherwise own a short transaction from the Engine.
    if hasattr(target, "exec_driver_sql"):
        _install(target)
    else:
        with target.begin() as conn:
            _install(conn)



def _ensure_customer_mobile_uniqueness():
    """Enforce canonical mobile uniqueness without rewriting historical customer data."""
    inspector = inspect(engine)
    if "Customer" not in inspector.get_table_names():
        return

    if engine.dialect.name == "postgresql":
        canonical = (
            "translate(regexp_replace(mobile, '[[:space:]()-]', '', 'g'), "
            "'۰۱۲۳۴۵۶۷۸۹٠١٢٣٤٥٦٧٨٩', '01234567890123456789')"
        )
        with engine.begin() as conn:
            duplicates = conn.execute(text(
                'SELECT ' + canonical + ' AS canonical_mobile, '
                'array_agg(customer_id ORDER BY customer_id) AS customer_ids '
                'FROM "Customer" WHERE mobile IS NOT NULL AND mobile <> \'\' '
                'AND ' + canonical + " ~ '^09[0-9]{9}$' "
                'GROUP BY ' + canonical + ' HAVING count(*) > 1'
            )).fetchall()
            if duplicates:
                raise RuntimeError(
                    "Customer mobile migration stopped: canonical duplicate records "
                    f"must be reviewed without automatic data changes: {duplicates[:10]}"
                )
            conn.execute(text(
                'CREATE UNIQUE INDEX IF NOT EXISTS "uq_customer_mobile_canonical" '
                'ON "Customer" (' + canonical + ') '
                "WHERE mobile IS NOT NULL AND mobile <> '' "
                "AND " + canonical + " ~ '^09[0-9]{9}$'"
            ))
        return

    if engine.dialect.name != "sqlite":
        raise RuntimeError(
            f"Customer mobile uniqueness is not configured for database dialect: {engine.dialect.name}"
        )

    # The expression index calls this deterministic normalizer. Register it on
    # alternate engines too, which is important for isolated migration tests.
    def register_mobile_normalizer(dbapi_connection, _connection_record):
        dbapi_connection.create_function(
            "hbi_normalize_mobile", 1, _normalize_mobile_sql, deterministic=True
        )

    if not event.contains(engine, "connect", register_mobile_normalizer):
        event.listen(engine, "connect", register_mobile_normalizer)

    with engine.begin() as conn:
        # Register on the exact DB-API connection performing this migration.
        # SQLAlchemy may hand out a connection that predates listener setup.
        conn.connection.driver_connection.create_function(
            "hbi_normalize_mobile", 1, _normalize_mobile_sql, deterministic=True
        )
        rows = conn.execute(text(
            'SELECT customer_id, mobile FROM "Customer" '
            "WHERE mobile IS NOT NULL AND mobile <> ''"
        )).fetchall()
        grouped = {}
        for customer_id, raw_mobile in rows:
            canonical = _normalize_mobile_sql(raw_mobile)
            if canonical:
                grouped.setdefault(canonical, []).append(customer_id)

        duplicates = {
            number: ids for number, ids in grouped.items() if len(ids) > 1
        }
        if duplicates:
            summary = [
                {"canonical_mobile": number, "customer_ids": ids}
                for number, ids in sorted(duplicates.items())
            ]
            raise RuntimeError(
                "Customer mobile migration stopped: canonical duplicate records "
                "must be reviewed without automatic data changes: "
                f"{summary[:10]}"
            )

        # No customer row is normalized, merged, deleted, or otherwise changed.
        conn.execute(text(
            'CREATE UNIQUE INDEX IF NOT EXISTS "uq_customer_mobile_canonical" '
            'ON "Customer" (hbi_normalize_mobile(mobile)) '
            'WHERE hbi_normalize_mobile(mobile) IS NOT NULL'
        ))

        for trigger in (
            "trg_customer_mobile_unique_insert",
            "trg_customer_mobile_unique_update",
            "trg_customer_mobile_validate_insert",
            "trg_customer_mobile_validate_update",
        ):
            conn.exec_driver_sql(f'DROP TRIGGER IF EXISTS "{trigger}"')

        conn.exec_driver_sql(
            'CREATE TRIGGER "trg_customer_mobile_validate_insert" '
            'BEFORE INSERT ON "Customer" '
            "WHEN NEW.mobile IS NOT NULL AND NEW.mobile <> '' "
            "AND (hbi_normalize_mobile(NEW.mobile) IS NULL "
            "OR NEW.mobile <> hbi_normalize_mobile(NEW.mobile)) "
            "BEGIN SELECT RAISE(ABORT, 'Customer mobile must be canonical 11-digit Iranian mobile'); END"
        )
        conn.exec_driver_sql(
            'CREATE TRIGGER "trg_customer_mobile_validate_update" '
            'BEFORE UPDATE OF mobile ON "Customer" '
            "WHEN NEW.mobile IS NOT NULL AND NEW.mobile <> '' "
            "AND (hbi_normalize_mobile(NEW.mobile) IS NULL "
            "OR NEW.mobile <> hbi_normalize_mobile(NEW.mobile)) "
            "BEGIN SELECT RAISE(ABORT, 'Customer mobile must be canonical 11-digit Iranian mobile'); END"
        )
        conn.exec_driver_sql(
            'CREATE TRIGGER "trg_customer_mobile_unique_insert" '
            'BEFORE INSERT ON "Customer" '
            "WHEN NEW.mobile IS NOT NULL AND NEW.mobile <> '' "
            "AND EXISTS (SELECT 1 FROM \"Customer\" "
            "WHERE hbi_normalize_mobile(mobile) = hbi_normalize_mobile(NEW.mobile)) "
            "BEGIN SELECT RAISE(ABORT, 'Customer mobile already exists'); END"
        )
        conn.exec_driver_sql(
            'CREATE TRIGGER "trg_customer_mobile_unique_update" '
            'BEFORE UPDATE OF mobile ON "Customer" '
            "WHEN NEW.mobile IS NOT NULL AND NEW.mobile <> '' "
            "AND EXISTS (SELECT 1 FROM \"Customer\" "
            "WHERE hbi_normalize_mobile(mobile) = hbi_normalize_mobile(NEW.mobile) "
            "AND customer_id <> NEW.customer_id) "
            "BEGIN SELECT RAISE(ABORT, 'Customer mobile already exists'); END"
        )

def _remove_customer_consent_columns():
    """Remove obsolete customer data-consent columns without losing customer records."""
    if engine.dialect.name == "postgresql":
        inspector = inspect(engine)
        if "Customer" not in inspector.get_table_names():
            return
        with engine.begin() as conn:
            conn.execute(text(
                'ALTER TABLE "Customer" DROP CONSTRAINT IF EXISTS ck_customer_consent_to_store_data'
            ))
            conn.execute(text(
                'ALTER TABLE "Customer" DROP COLUMN IF EXISTS consent_to_store_data'
            ))
            conn.execute(text(
                'ALTER TABLE "Customer" DROP COLUMN IF EXISTS consent_date'
            ))
        return
    if engine.dialect.name != "sqlite":
        return

    with engine.connect() as conn:
        if "Customer" not in inspect(conn).get_table_names():
            return
        info = conn.exec_driver_sql('PRAGMA table_info("Customer")').fetchall()
        legacy_columns = {"consent_to_store_data", "consent_date"}
        present = {row[1] for row in info} & legacy_columns
        if not present:
            return

        # Recover safely from an interrupted prior attempt. The original
        # Customer table remains authoritative until the replacement is fully
        # copied and renamed, so a leftover staging table can be discarded
        # only while the original table still exists.
        table_names = set(inspect(conn).get_table_names())
        staging_table = "Customer__no_consent_new"
        if staging_table in table_names:
            if "Customer" not in table_names:
                raise RuntimeError(
                    "Customer migration recovery required: original Customer table is missing "
                    "while the staging table exists; staging data was preserved"
                )
            conn.exec_driver_sql('DROP TABLE "Customer__no_consent_new"')
            conn.commit()

        ddl_row = conn.exec_driver_sql(
            "SELECT sql FROM sqlite_master WHERE type='table' AND name='Customer'"
        ).fetchone()
        if not ddl_row or not ddl_row[0]:
            raise RuntimeError("Cannot migrate Customer consent fields: table DDL unavailable")

        ddl = ddl_row[0]

        # Parse the CREATE TABLE body by top-level commas instead of relying on
        # line-oriented regexes. SQLite may serialize legacy CHECK constraints
        # inline, unnamed, quoted, or across multiple lines depending on the
        # database's original SQLAlchemy/SQLite version.
        body_start = ddl.find("(")
        body_end = ddl.rfind(")")
        if body_start < 0 or body_end <= body_start:
            raise RuntimeError("Cannot safely parse Customer SQLite table DDL")
        body = ddl[body_start + 1:body_end]
        entries = []
        entry_start = 0
        depth = 0
        quote = None
        index = 0
        while index < len(body):
            char = body[index]
            if quote:
                if quote == "]" and char == "]":
                    quote = None
                elif quote != "]" and char == quote:
                    if index + 1 < len(body) and body[index + 1] == quote:
                        index += 1
                    else:
                        quote = None
            elif char in ("'", '"', "`"):
                quote = char
            elif char == "[":
                quote = "]"
            elif char == "(":
                depth += 1
            elif char == ")":
                depth -= 1
            elif char == "," and depth == 0:
                entries.append(body[entry_start:index])
                entry_start = index + 1
            index += 1
        entries.append(body[entry_start:])

        legacy_identifier = re.compile(
            r"\b(?:consent_to_store_data|consent_date)\b", re.IGNORECASE
        )
        retained_entries = [entry for entry in entries if not legacy_identifier.search(entry)]
        if len(retained_entries) == len(entries):
            raise RuntimeError("Customer consent columns were not found in parsed SQLite table DDL")
        ddl = ddl[:body_start + 1] + ",".join(retained_entries) + ddl[body_end:]
        if legacy_identifier.search(ddl):
            raise RuntimeError("Customer consent fields remain in rebuilt SQLite table DDL")

        ddl, renamed = re.subn(
            r'^(\s*CREATE\s+TABLE\s+(?:IF\s+NOT\s+EXISTS\s+)?["\\[]?Customer["\\]]?)',
            r'CREATE TABLE "Customer__no_consent_new"',
            ddl,
            count=1,
            flags=re.IGNORECASE,
        )
        if renamed != 1:
            raise RuntimeError("Cannot safely rename Customer table for consent removal")

        retained_columns = [row[1] for row in info if row[1] not in legacy_columns]
        quoted = ", ".join(
            '"' + name.replace('"', '""') + '"' for name in retained_columns
        )
        objects = conn.exec_driver_sql(
            "SELECT type, name, sql FROM sqlite_master "
            "WHERE tbl_name='Customer' AND type IN ('index','trigger') AND sql IS NOT NULL"
        ).fetchall()
        # SQLite rejects DROP/RENAME TABLE while a dependent view remains bound
        # to the old Customer table name. Preserve and temporarily remove only
        # views whose SQL references Customer, then restore them after the swap.
        customer_views = [
            (name, sql)
            for name, sql in conn.exec_driver_sql(
                "SELECT name, sql FROM sqlite_master "
                "WHERE type='view' AND sql IS NOT NULL"
            ).fetchall()
            if re.search(r'(?<![A-Za-z0-9_])["\x60\[]?Customer["\x60\]]?(?![A-Za-z0-9_])', sql, re.IGNORECASE)
        ]

        conn.commit()
        raw_connection = conn.connection.driver_connection
        pragma_cursor = raw_connection.cursor()
        try:
            pragma_cursor.execute("PRAGMA foreign_keys=OFF")
            pragma_cursor.execute("PRAGMA foreign_keys")
            if pragma_cursor.fetchone()[0] != 0:
                raise RuntimeError("Cannot safely migrate Customer: SQLite foreign keys remained enabled")
        finally:
            pragma_cursor.close()

        try:
            conn.exec_driver_sql(ddl)
            conn.exec_driver_sql(
                f'INSERT INTO "Customer__no_consent_new" ({quoted}) '
                f'SELECT {quoted} FROM "Customer"'
            )
            for view_name, _view_sql in customer_views:
                escaped_name = view_name.replace('"', '""')
                conn.exec_driver_sql(f'DROP VIEW "{escaped_name}"')
            conn.exec_driver_sql('DROP TABLE "Customer"')
            conn.exec_driver_sql(
                'ALTER TABLE "Customer__no_consent_new" RENAME TO "Customer"'
            )
            for _kind, _name, sql in objects:
                conn.exec_driver_sql(sql)
            for _view_name, view_sql in customer_views:
                conn.exec_driver_sql(view_sql)
            conn.commit()
        except Exception:
            conn.rollback()
            raise
        finally:
            conn.commit()
            pragma_cursor = raw_connection.cursor()
            try:
                pragma_cursor.execute("PRAGMA foreign_keys=ON")
                pragma_cursor.execute("PRAGMA foreign_keys")
                if pragma_cursor.fetchone()[0] != 1:
                    raise RuntimeError(
                        "SQLite foreign-key enforcement could not be restored after Customer migration"
                    )
            finally:
                pragma_cursor.close()

        violations = conn.exec_driver_sql("PRAGMA foreign_key_check").fetchall()
        if violations:
            raise RuntimeError(
                f"Foreign-key violations after Customer consent migration: {violations[:5]}"
            )



def _ensure_followup_customer_link():
    """Backfill customer ownership and allow case-independent follow-ups without data loss."""
    inspector = inspect(engine)
    if "FollowUp" not in inspector.get_table_names():
        return

    if engine.dialect.name == "postgresql":
        columns = {item["name"]: item for item in inspector.get_columns("FollowUp")}
        with engine.begin() as conn:
            if "customer_id" not in columns:
                conn.execute(text('ALTER TABLE "FollowUp" ADD COLUMN customer_id VARCHAR'))
            conn.execute(text(
                'UPDATE "FollowUp" AS f SET customer_id = c.customer_id '
                'FROM "Case" AS c WHERE f.case_id = c.case_id AND f.customer_id IS NULL'
            ))
            missing = conn.execute(text(
                'SELECT f.follow_up_id FROM "FollowUp" AS f '
                'LEFT JOIN "Customer" AS c ON c.customer_id = f.customer_id '
                'WHERE c.customer_id IS NULL LIMIT 10'
            )).scalars().all()
            if missing:
                raise RuntimeError(
                    "FollowUp customer-link migration stopped: records cannot be linked "
                    f"to a customer without changing data: {missing}"
                )
            if columns.get("customer_id", {}).get("nullable", True):
                conn.execute(text(
                    'ALTER TABLE "FollowUp" ALTER COLUMN customer_id SET NOT NULL'
                ))
            if columns.get("case_id", {}).get("nullable") is False:
                conn.execute(text(
                    'ALTER TABLE "FollowUp" ALTER COLUMN case_id DROP NOT NULL'
                ))
            foreign_keys = inspector.get_foreign_keys("FollowUp")
            has_customer_fk = any(
                item.get("referred_table") == "Customer"
                and item.get("constrained_columns") == ["customer_id"]
                for item in foreign_keys
            )
            if not has_customer_fk:
                conn.execute(text(
                    'ALTER TABLE "FollowUp" ADD CONSTRAINT fk_followup_customer_id '
                    'FOREIGN KEY (customer_id) REFERENCES "Customer"(customer_id) ON DELETE RESTRICT'
                ))
            checks = {
                item.get("name") for item in inspector.get_check_constraints("FollowUp")
            }
            if "ck_followup_case_or_customer" not in checks:
                conn.execute(text(
                    'ALTER TABLE "FollowUp" ADD CONSTRAINT ck_followup_case_or_customer '
                    'CHECK (case_id IS NOT NULL OR customer_id IS NOT NULL)'
                ))
            conn.execute(text(
                'CREATE INDEX IF NOT EXISTS "ix_FollowUp_customer_id" '
                'ON "FollowUp" (customer_id)'
            ))
        return

    if engine.dialect.name != "sqlite":
        raise RuntimeError(
            f"FollowUp customer-link migration is not configured for database dialect: {engine.dialect.name}"
        )

    with engine.connect() as conn:
        table_names = set(inspect(conn).get_table_names())
        if "FollowUp" not in table_names:
            return
        info = conn.exec_driver_sql('PRAGMA table_info("FollowUp")').fetchall()
        columns = {row[1]: row for row in info}
        ddl_row = conn.exec_driver_sql(
            "SELECT sql FROM sqlite_master WHERE type='table' AND name='FollowUp'"
        ).fetchone()
        if not ddl_row or not ddl_row[0]:
            raise RuntimeError("Cannot migrate FollowUp customer link: table DDL unavailable")
        ddl = ddl_row[0]
        customer_is_required = "customer_id" in columns and int(columns["customer_id"][3]) == 1
        case_is_optional = "case_id" in columns and int(columns["case_id"][3]) == 0
        has_check = "ck_followup_case_or_customer" in ddl
        foreign_keys = conn.exec_driver_sql('PRAGMA foreign_key_list("FollowUp")').fetchall()
        has_customer_fk = any(row[2] == "Customer" and row[3] == "customer_id" for row in foreign_keys)
        indexes = {
            row[1] for row in conn.exec_driver_sql('PRAGMA index_list("FollowUp")').fetchall()
        }
        has_customer_index = "ix_FollowUp_customer_id" in indexes
        if (
            customer_is_required and case_is_optional and has_check
            and has_customer_fk and has_customer_index
        ):
            return

        staging_table = "FollowUp__customer_link_new"
        if staging_table in table_names:
            # The original table remains authoritative until the replacement is
            # copied and renamed. Never discard a staging table if the source is gone.
            if "FollowUp" not in table_names:
                raise RuntimeError(
                    "FollowUp migration recovery required: original table is missing; "
                    "staging data was preserved"
                )
            conn.exec_driver_sql('DROP TABLE "FollowUp__customer_link_new"')
            conn.commit()

        if "customer_id" in columns:
            unresolved = conn.exec_driver_sql(
                'SELECT f.follow_up_id FROM "FollowUp" AS f '
                'LEFT JOIN "Case" AS c ON c.case_id = f.case_id '
                'LEFT JOIN "Customer" AS customer_row '
                'ON customer_row.customer_id = COALESCE(f.customer_id, c.customer_id) '
                'WHERE customer_row.customer_id IS NULL LIMIT 10'
            ).scalars().all()
        else:
            unresolved = conn.exec_driver_sql(
                'SELECT f.follow_up_id FROM "FollowUp" AS f '
                'LEFT JOIN "Case" AS c ON c.case_id = f.case_id '
                'LEFT JOIN "Customer" AS customer_row ON customer_row.customer_id = c.customer_id '
                'WHERE customer_row.customer_id IS NULL LIMIT 10'
            ).scalars().all()
        if unresolved:
            raise RuntimeError(
                "FollowUp customer-link migration stopped: records cannot be linked "
                f"to a customer without changing data: {unresolved}"
            )

        objects = conn.exec_driver_sql(
            "SELECT type, name, sql FROM sqlite_master "
            "WHERE tbl_name='FollowUp' AND type IN ('index','trigger') AND sql IS NOT NULL"
        ).fetchall()
        conn.commit()
        raw_connection = conn.connection.driver_connection
        pragma_cursor = raw_connection.cursor()
        try:
            pragma_cursor.execute("PRAGMA foreign_keys=OFF")
            pragma_cursor.execute("PRAGMA foreign_keys")
            if pragma_cursor.fetchone()[0] != 0:
                raise RuntimeError(
                    "Cannot safely migrate FollowUp: SQLite foreign keys remained enabled"
                )
        finally:
            pragma_cursor.close()

        try:
            conn.exec_driver_sql(
                'CREATE TABLE "FollowUp__customer_link_new" ('
                'follow_up_id VARCHAR NOT NULL PRIMARY KEY, '
                'case_id VARCHAR, '
                'customer_id VARCHAR NOT NULL, '
                'recommendation_id VARCHAR, '
                'feedback_id VARCHAR, '
                'scheduled_at DATETIME NOT NULL, '
                'status VARCHAR DEFAULT \'SCHEDULED\' NOT NULL, '
                'created_at DATETIME DEFAULT CURRENT_TIMESTAMP NOT NULL, '
                'created_by VARCHAR NOT NULL, '
                'updated_at DATETIME DEFAULT CURRENT_TIMESTAMP, '
                'updated_by VARCHAR, '
                'completed_at DATETIME, '
                'cancelled_at DATETIME, '
                'CONSTRAINT ck_followup_case_or_customer '
                'CHECK (case_id IS NOT NULL OR customer_id IS NOT NULL), '
                'FOREIGN KEY(case_id) REFERENCES "Case"(case_id) ON DELETE CASCADE, '
                'FOREIGN KEY(customer_id) REFERENCES "Customer"(customer_id) ON DELETE RESTRICT, '
                'FOREIGN KEY(recommendation_id) REFERENCES "Recommendation"(recommendation_id) ON DELETE SET NULL, '
                'FOREIGN KEY(feedback_id) REFERENCES "Feedback"(feedback_id) ON DELETE SET NULL'
                ')'
            )
            if "customer_id" in columns:
                customer_expression = "COALESCE(f.customer_id, c.customer_id)"
            else:
                customer_expression = "c.customer_id"
            conn.exec_driver_sql(
                'INSERT INTO "FollowUp__customer_link_new" ('
                'follow_up_id, case_id, customer_id, recommendation_id, feedback_id, '
                'scheduled_at, status, created_at, created_by, updated_at, updated_by, '
                'completed_at, cancelled_at) '
                'SELECT f.follow_up_id, f.case_id, ' + customer_expression + ', '
                'f.recommendation_id, f.feedback_id, f.scheduled_at, f.status, '
                'f.created_at, f.created_by, f.updated_at, f.updated_by, '
                'f.completed_at, f.cancelled_at '
                'FROM "FollowUp" AS f LEFT JOIN "Case" AS c ON c.case_id = f.case_id'
            )
            conn.exec_driver_sql('DROP TABLE "FollowUp"')
            conn.exec_driver_sql(
                'ALTER TABLE "FollowUp__customer_link_new" RENAME TO "FollowUp"'
            )
            for _kind, _name, sql in objects:
                conn.exec_driver_sql(sql)
            conn.exec_driver_sql(
                'CREATE INDEX IF NOT EXISTS "ix_FollowUp_customer_id" ON "FollowUp" ("customer_id")'
            )
            # Validate the rebuilt table and every dependent FK before commit.
            # Any violation rolls the complete rebuild back to the untouched source.
            violations = conn.exec_driver_sql("PRAGMA foreign_key_check").fetchall()
            if violations:
                raise RuntimeError(
                    "Foreign-key violations during FollowUp customer-link migration: "
                    f"{violations[:5]}"
                )
            conn.commit()
        except Exception:
            conn.rollback()
            raise
        finally:
            conn.commit()
            pragma_cursor = raw_connection.cursor()
            try:
                pragma_cursor.execute("PRAGMA foreign_keys=ON")
                pragma_cursor.execute("PRAGMA foreign_keys")
                if pragma_cursor.fetchone()[0] != 1:
                    raise RuntimeError(
                        "SQLite foreign-key enforcement could not be restored after FollowUp migration"
                    )
            finally:
                pragma_cursor.close()

        violations = conn.exec_driver_sql("PRAGMA foreign_key_check").fetchall()
        if violations:
            raise RuntimeError(
                f"Foreign-key violations after FollowUp customer-link migration: {violations[:5]}"
            )


def init_db():
    from app.models import product, product_knowledge, product_problem_link, product_problem_link_review_decision, evidence, evidence_mutation_log, customer, case, recommendation, inventory, sale, sale_item, category, stock_movement, payment, sale_return, operational_fx_rate, product_mutation_log, duplicate_check_audit, user_role, profile_fact, admin_credential, feedback, follow_up, outcome_assessment
    Base.metadata.create_all(bind=engine)
    _ensure_followup_customer_link()
    _remove_customer_consent_columns()
    _ensure_customer_mobile_uniqueness()
    _ensure_product_problem_link_assessment_event_immutable_triggers()
    _ensure_customer_family_name_column()
    _ensure_recommendation_trace_columns()
    _ensure_accounting_control_columns()
    _ensure_sale_customer_optional()
    _ensure_product_knowledge_columns()
    with engine.connect() as conn:
        conn.execute(text("CREATE VIEW IF NOT EXISTS CustomerPurchaseHistory AS SELECT c.customer_id, si.product_id, si.quantity, s.created_at AS purchase_date FROM Sale s JOIN SaleItem si ON s.sale_id = si.sale_id JOIN Customer c ON s.customer_id = c.customer_id"))
        conn.commit()
