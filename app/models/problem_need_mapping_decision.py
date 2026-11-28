from datetime import datetime, timezone

from sqlalchemy import (
    CheckConstraint, Column, DateTime, Index, Integer, String,
    UniqueConstraint, DDL, event,
)
from sqlalchemy.sql import func

from app.models.base import Base


class ProblemNeedMappingDecision(Base):
    """Append-only reviewer/PO decision attached to one exact mapping revision."""

    __tablename__ = "ProblemNeedMappingDecision"

    decision_id = Column(String, primary_key=True)
    mapping_id = Column(String, nullable=False)
    mapping_key = Column(String, nullable=False)
    mapping_version = Column(Integer, nullable=False)
    actor_id = Column(String, nullable=False)
    actor_role = Column(String, nullable=False)
    decision = Column(String, nullable=False)
    reason = Column(String, nullable=False)
    idempotency_key = Column(String, nullable=False)
    request_fingerprint = Column(String, nullable=False)
    correlation_id = Column(String, nullable=False)
    timestamp = Column(
        DateTime, nullable=False,
        default=lambda: datetime.now(timezone.utc).replace(tzinfo=None),
        server_default=func.current_timestamp(),
    )

    __table_args__ = (
        CheckConstraint(
            "decision IN ('CONFIRM_MAPPING','REQUEST_REVISION','REJECT_MAPPING','DEFER_MAPPING',"
            "'ACCEPT_MAPPING','PO_REJECT_MAPPING','PO_DEFER_MAPPING','REVOKE_MAPPING')",
            name="ck_problem_need_mapping_decision_value",
        ),
        CheckConstraint("mapping_version >= 1", name="ck_problem_need_mapping_decision_version"),
        UniqueConstraint("idempotency_key", name="uq_problem_need_mapping_decision_idempotency"),
        Index("ix_problem_need_mapping_decision_mapping", "mapping_id", "timestamp"),
        Index("ix_problem_need_mapping_decision_key", "mapping_key", "mapping_version"),
    )


event.listen(
    ProblemNeedMappingDecision.__table__, "after_create",
    DDL(
        'CREATE TRIGGER IF NOT EXISTS "trg_problem_need_mapping_decision_no_update" '
        'BEFORE UPDATE ON "ProblemNeedMappingDecision" '
        "BEGIN SELECT RAISE(ABORT, 'ProblemNeedMappingDecision is append-only'); END"
    ).execute_if(dialect="sqlite"),
)
event.listen(
    ProblemNeedMappingDecision.__table__, "after_create",
    DDL(
        'CREATE TRIGGER IF NOT EXISTS "trg_problem_need_mapping_decision_no_delete" '
        'BEFORE DELETE ON "ProblemNeedMappingDecision" '
        "BEGIN SELECT RAISE(ABORT, 'ProblemNeedMappingDecision is append-only'); END"
    ).execute_if(dialect="sqlite"),
)
