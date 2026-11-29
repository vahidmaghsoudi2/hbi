from datetime import datetime
from typing import Literal, Optional

from pydantic import BaseModel, ConfigDict, Field


MappingDecision = Literal[
    "CONFIRM_MAPPING", "REQUEST_REVISION", "REJECT_MAPPING", "DEFER_MAPPING",
    "ACCEPT_MAPPING", "PO_REJECT_MAPPING", "PO_DEFER_MAPPING", "REVOKE_MAPPING",
]


class ProblemNeedMappingCreate(BaseModel):
    problem_id: str = Field(min_length=3, max_length=3, pattern=r"^P\d{2}$")
    problem_definition_ref: str = Field(min_length=1, max_length=512)
    canonical_need_id: str = Field(min_length=1, max_length=64)
    source_problem_map_version: str = Field(min_length=1, max_length=128)
    owner: str = Field(min_length=2, max_length=160)
    rationale: str = Field(min_length=20, max_length=4000)
    evidence_reference: str = Field(min_length=3, max_length=2000)
    idempotency_key: str = Field(min_length=8, max_length=128)

    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)


class ProblemNeedMappingDecisionSubmit(BaseModel):
    decision: MappingDecision
    reason: str = Field(min_length=10, max_length=2000)
    idempotency_key: str = Field(min_length=8, max_length=128)

    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)


class ProblemNeedMappingResponse(BaseModel):
    mapping_id: str
    mapping_key: str
    mapping_version: int
    problem_id: str
    problem_definition_ref: str
    canonical_need_id: str
    canonical_need_surface: str
    source_problem_map_version: str
    owner: str
    owner_actor_id: str
    rationale: str
    evidence_reference: str
    created_at: Optional[datetime] = None
    mapping_status: Literal[
        "PENDING_REVIEW", "REVIEW_CONFIRMED", "REVISION_REQUIRED",
        "REVIEW_REJECTED", "DEFERRED", "PO_ACCEPTED", "PO_REJECTED",
        "PO_DEFERRED", "PO_REVOKED",
    ] = "PENDING_REVIEW"
    latest_decision: Optional[str] = None
    latest_decision_actor_id: Optional[str] = None
    latest_decision_actor_role: Optional[str] = None
    latest_decision_reason: Optional[str] = None
    latest_decision_at: Optional[datetime] = None

    model_config = ConfigDict(from_attributes=True)


class ProblemNeedMappingDecisionResponse(BaseModel):
    decision_id: str
    mapping_id: str
    mapping_key: str
    mapping_version: int
    actor_id: str
    actor_role: str
    decision: MappingDecision
    reason: str
    correlation_id: str
    timestamp: Optional[datetime] = None

    model_config = ConfigDict(from_attributes=True)
