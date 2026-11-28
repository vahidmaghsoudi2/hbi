from datetime import datetime
from typing import Literal, Optional

from pydantic import BaseModel, ConfigDict, Field


RelationshipRole = Literal["presentation", "context", "clinical_anchor", "sequela"]
RelationshipStatus = Literal["CANDIDATE", "NOT_LINKED", "DEFERRED"]
Variant = Literal["COLOR", "NON_COLOR", "UNKNOWN"]


class ProductProblemLinkCreate(BaseModel):
    product_id: str = Field(min_length=1, max_length=128)
    evidence_id: str = Field(min_length=1, max_length=128)
    claim_id: str = Field(min_length=1, max_length=128)
    problem_id: str = Field(min_length=3, max_length=3, pattern=r"^P\d{2}$")
    problem_type: str = Field(min_length=1, max_length=128)
    problem_definition_ref: str = Field(min_length=1, max_length=512)
    relationship_role: RelationshipRole
    relationship_status: RelationshipStatus
    feature_basis: str = Field(min_length=1, max_length=4000)
    outcome: str = Field(min_length=1, max_length=2000)
    semantic_basis: str = Field(min_length=1, max_length=4000)
    limitations: str = Field(min_length=1, max_length=4000)
    decision_basis: str = Field(min_length=1, max_length=4000)
    reason: str = Field(min_length=1, max_length=2000)
    idempotency_key: str = Field(min_length=8, max_length=128)
    problem_map_version: str = Field(default="SKIN_PROBLEM_SPACE_MAP_V0.1", min_length=1, max_length=128)
    variant: Variant = "UNKNOWN"
    market_region: str = Field(min_length=1, max_length=64)

    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)


class ProductProblemLinkReassess(ProductProblemLinkCreate):
    expected_revision_no: Optional[int] = Field(default=None, ge=1)


class ProductProblemLinkResponse(BaseModel):
    link_id: str
    product_id: str
    variant: str
    market_region: str
    claim_id: str
    evidence_id: str
    problem_id: str
    problem_type: str
    problem_definition_ref: str
    relationship_role: str
    relationship_status: str
    feature_basis: Optional[str] = None
    outcome: Optional[str] = None
    semantic_basis: str
    limitations: str
    decision_basis: str
    problem_map_version: str
    assertion_key: Optional[str] = None
    revision_no: Optional[int] = None
    supersedes_link_id: Optional[str] = None
    created_at: Optional[datetime] = None
    updated_at: Optional[datetime] = None

    model_config = ConfigDict(from_attributes=True)

class ProductProblemCandidateItem(BaseModel):
    link_id: str
    product_id: str
    brand: str
    product_name: str
    product_market_region: Optional[str] = None
    product_identity_status: str
    product_qa_verdict: str
    product_lifecycle_status: str
    evidence_id: str
    claim_id: Optional[str] = None
    evidence_claim: str
    evidence_claim_type: Optional[str] = None
    evidence_source_type: str
    evidence_source_reference: str
    evidence_market_region: Optional[str] = None
    evidence_qa_status: Optional[str] = None
    evidence_conflict_status: Optional[str] = None
    problem_id: str
    problem_type: str
    problem_definition_ref: str
    problem_map_version: str
    relationship_role: str
    relationship_status: str
    variant: str
    market_region: str
    feature_basis: Optional[str] = None
    outcome: Optional[str] = None
    semantic_basis: str
    limitations: str
    decision_basis: str
    revision_no: Optional[int] = None
    supersedes_link_id: Optional[str] = None
    review_gate: Literal["HUMAN_REVIEW_ONLY"]
    review_status: Literal["PENDING", "REVIEW_CONFIRMED", "REVISION_REQUIRED", "REVIEW_REJECTED", "DEFERRED"]
    review_decision: Optional[str] = None
    review_actor_id: Optional[str] = None
    review_actor_role: Optional[str] = None
    review_reason: Optional[str] = None
    reviewed_at: Optional[datetime] = None
    po_authorization_status: Literal[
        "PENDING", "PILOT_SIGNAL_AUTHORIZED", "PILOT_SIGNAL_DENIED", "PILOT_SIGNAL_REVOKED"
    ] = "PENDING"
    po_authorization_decision: Optional[str] = None
    po_authorization_actor_id: Optional[str] = None
    po_authorization_reason: Optional[str] = None
    po_authorized_at: Optional[datetime] = None
    problem_gate_blockers: list[str]
    problem_gate_status: Literal["BLOCKED", "REVIEWABLE_NOT_APPROVED"]
    product_gate_blockers: list[str]
    product_gate_status: Literal["BLOCKED", "REVIEWABLE_NOT_APPROVED"]


class ProductProblemCandidateRetrievalResponse(BaseModel):
    problem_id: str
    problem_map_version: str
    retrieval_mode: Literal["CURRENT_CANDIDATES_ONLY"]
    market_scope_mode: Literal["MARKET_NEUTRAL"]
    market_filter_applied: Literal[False]
    requested_market_region: Optional[str] = None
    review_gate: Literal["HUMAN_REVIEW_ONLY"]
    recommendation_eligible: Literal[False]
    candidate_count: int
    excluded_integrity_count: int
    candidates: list[ProductProblemCandidateItem]
