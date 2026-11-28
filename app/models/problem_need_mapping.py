from datetime import datetime, timezone

from sqlalchemy import (
    CheckConstraint, Column, DateTime, Index, Integer, String, Text,
    UniqueConstraint, DDL, event,
)
from sqlalchemy.sql import func

from app.models.base import Base


class ProblemNeedMapping(Base):
    """Immutable proposal linking one exact Skin Problem Map item to a canonical Need."""

    __tablename__ = "ProblemNeedMapping"

    mapping_id = Column(String, primary_key=True)
    mapping_key = Column(String, nullable=False)
    mapping_version = Column(Integer, nullable=False)
    problem_id = Column(String, nullable=False)
    problem_definition_ref = Column(String, nullable=False)
    canonical_need_id = Column(String, nullable=False)
    canonical_need_surface = Column(String, nullable=False)
    source_problem_map_version = Column(String, nullable=False)
    owner = Column(String, nullable=False)
    owner_actor_id = Column(String, nullable=False)
    rationale = Column(Text, nullable=False)
    evidence_reference = Column(Text, nullable=False)
    idempotency_key = Column(String, nullable=False)
    request_fingerprint = Column(String, nullable=False)
    created_at = Column(
        DateTime, nullable=False,
        default=lambda: datetime.now(timezone.utc).replace(tzinfo=None),
        server_default=func.current_timestamp(),
    )

    __table_args__ = (
        CheckConstraint("mapping_version >= 1", name="ck_problem_need_mapping_version"),
        CheckConstraint("problem_id GLOB 'P[0-9][0-9]'", name="ck_problem_need_mapping_problem_id"),
        UniqueConstraint("mapping_key", "mapping_version", name="uq_problem_need_mapping_version"),
        UniqueConstraint("idempotency_key", name="uq_problem_need_mapping_idempotency"),
        Index("ix_problem_need_mapping_problem", "problem_id"),
        Index("ix_problem_need_mapping_need", "canonical_need_id"),
        Index("ix_problem_need_mapping_key", "mapping_key"),
    )


event.listen(
    ProblemNeedMapping.__table__, "after_create",
    DDL(
        'CREATE TRIGGER IF NOT EXISTS "trg_problem_need_mapping_no_update" '
        'BEFORE UPDATE ON "ProblemNeedMapping" '
        "BEGIN SELECT RAISE(ABORT, 'ProblemNeedMapping is append-only'); END"
    ).execute_if(dialect="sqlite"),
)
event.listen(
    ProblemNeedMapping.__table__, "after_create",
    DDL(
        'CREATE TRIGGER IF NOT EXISTS "trg_problem_need_mapping_no_delete" '
        'BEFORE DELETE ON "ProblemNeedMapping" '
        "BEGIN SELECT RAISE(ABORT, 'ProblemNeedMapping is append-only'); END"
    ).execute_if(dialect="sqlite"),
)
