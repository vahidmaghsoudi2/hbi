from sqlalchemy import CheckConstraint, Column, DateTime, Index, Integer, String, Text, UniqueConstraint
from sqlalchemy.sql import func

from app.models.base import Base


class ProductProblemLinkReviewDecision(Base):
    """One immutable human review decision for one exact assessment revision."""

    __tablename__ = "ProductProblemLinkReviewDecision"

    decision_id = Column(String, primary_key=True)
    link_id = Column(String, nullable=False)
    assertion_key = Column(String, nullable=True)
    revision_no = Column(Integer, nullable=True)
    actor_id = Column(String, nullable=False)
    actor_role = Column(String, nullable=False)
    decision = Column(String, nullable=False)
    reason = Column(Text, nullable=False)
    before_state = Column(Text, nullable=True)
    after_state = Column(Text, nullable=True)
    idempotency_key = Column(String, nullable=False)
    request_fingerprint = Column(String, nullable=False)
    correlation_id = Column(String, nullable=False)
    timestamp = Column(DateTime, nullable=False, server_default=func.current_timestamp())

    __table_args__ = (
        CheckConstraint(
            "decision IN ('CONFIRM_ASSESSMENT','REQUEST_REVISION','REJECT_ASSESSMENT','DEFER_ASSESSMENT')",
            name="ck_ppl_review_decision_value",
        ),
        UniqueConstraint("link_id", name="uq_ppl_review_decision_link"),
        UniqueConstraint("idempotency_key", name="uq_ppl_review_decision_idempotency"),
        Index("ix_ppl_review_decision_assertion", "assertion_key", "revision_no"),
        Index("ix_ppl_review_decision_link_time", "link_id", "timestamp"),
    )

# Enforce the append-only contract at the SQLite storage boundary as well as
# through the absence of update/delete API operations. Test databases use the
# same metadata lifecycle, so these guards are exercised by the regression suite.
from sqlalchemy import DDL, event

event.listen(
    ProductProblemLinkReviewDecision.__table__,
    "after_create",
    DDL(
        'CREATE TRIGGER IF NOT EXISTS "trg_ppl_review_decision_no_update" '
        'BEFORE UPDATE ON "ProductProblemLinkReviewDecision" '
        "BEGIN SELECT RAISE(ABORT, 'ProductProblemLinkReviewDecision is append-only'); END"
    ).execute_if(dialect="sqlite"),
)
event.listen(
    ProductProblemLinkReviewDecision.__table__,
    "after_create",
    DDL(
        'CREATE TRIGGER IF NOT EXISTS "trg_ppl_review_decision_no_delete" '
        'BEFORE DELETE ON "ProductProblemLinkReviewDecision" '
        "BEGIN SELECT RAISE(ABORT, 'ProductProblemLinkReviewDecision is append-only'); END"
    ).execute_if(dialect="sqlite"),
)
