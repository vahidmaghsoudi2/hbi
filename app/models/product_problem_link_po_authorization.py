from datetime import datetime, timezone

from sqlalchemy import CheckConstraint, Column, DateTime, Index, Integer, String, Text, UniqueConstraint
from sqlalchemy.sql import func

from app.models.base import Base


class ProductProblemLinkPOAuthorization(Base):
    """Append-only PO disposition for one exact ProductProblemLink revision.

    This record authorizes or blocks a future pilot signal only. It never changes
    ProductProblemLink.relationship_status or Recommendation eligibility.
    """

    __tablename__ = "ProductProblemLinkPOAuthorization"

    authorization_id = Column(String, primary_key=True)
    link_id = Column(String, nullable=False)
    assertion_key = Column(String, nullable=True)
    revision_no = Column(Integer, nullable=True)
    actor_id = Column(String, nullable=False)
    actor_role = Column(String, nullable=False)
    decision = Column(String, nullable=False)
    reason = Column(Text, nullable=False)
    idempotency_key = Column(String, nullable=False)
    request_fingerprint = Column(String, nullable=False)
    correlation_id = Column(String, nullable=False)
    timestamp = Column(DateTime, nullable=False, default=lambda: datetime.now(timezone.utc).replace(tzinfo=None), server_default=func.current_timestamp())

    __table_args__ = (
        CheckConstraint(
            "decision IN ('AUTHORIZE_PILOT_SIGNAL','DENY_PILOT_SIGNAL','REVOKE_PILOT_SIGNAL')",
            name="ck_ppl_po_authorization_decision",
        ),
        CheckConstraint("actor_role = 'PO'", name="ck_ppl_po_authorization_actor_role"),
        UniqueConstraint("idempotency_key", name="uq_ppl_po_authorization_idempotency"),
        Index("ix_ppl_po_authorization_link_time", "link_id", "timestamp"),
        Index("ix_ppl_po_authorization_assertion_revision", "assertion_key", "revision_no"),
    )


# The audit ledger is immutable at the SQLite storage boundary.
from sqlalchemy import DDL, event

event.listen(
    ProductProblemLinkPOAuthorization.__table__,
    "after_create",
    DDL(
        'CREATE TRIGGER IF NOT EXISTS "trg_ppl_po_authorization_no_update" '
        'BEFORE UPDATE ON "ProductProblemLinkPOAuthorization" '
        "BEGIN SELECT RAISE(ABORT, 'ProductProblemLinkPOAuthorization is append-only'); END"
    ).execute_if(dialect="sqlite"),
)
event.listen(
    ProductProblemLinkPOAuthorization.__table__,
    "after_create",
    DDL(
        'CREATE TRIGGER IF NOT EXISTS "trg_ppl_po_authorization_no_delete" '
        'BEFORE DELETE ON "ProductProblemLinkPOAuthorization" '
        "BEGIN SELECT RAISE(ABORT, 'ProductProblemLinkPOAuthorization is append-only'); END"
    ).execute_if(dialect="sqlite"),
)
