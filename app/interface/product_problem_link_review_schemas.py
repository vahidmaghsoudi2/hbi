from datetime import datetime
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field


ReviewDecision = Literal[
    "CONFIRM_ASSESSMENT", "REQUEST_REVISION",
    "REJECT_ASSESSMENT", "DEFER_ASSESSMENT",
]


class ProductProblemLinkReviewSubmit(BaseModel):
    decision: ReviewDecision
    reason: str = Field(min_length=1, max_length=2000)
    idempotency_key: str = Field(min_length=8, max_length=128)

    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)


class ProductProblemLinkReviewResponse(BaseModel):
    decision_id: str
    link_id: str
    assertion_key: str | None = None
    revision_no: int | None = None
    actor_id: str
    actor_role: str
    decision: ReviewDecision
    reason: str
    before_state: str | None = None
    after_state: str | None = None
    correlation_id: str
    timestamp: datetime | None = None

    model_config = ConfigDict(from_attributes=True)
