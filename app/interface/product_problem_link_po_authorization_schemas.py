from datetime import datetime
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field


POAuthorizationDecision = Literal[
    "AUTHORIZE_PILOT_SIGNAL", "DENY_PILOT_SIGNAL", "REVOKE_PILOT_SIGNAL",
]


class ProductProblemLinkPOAuthorizationSubmit(BaseModel):
    decision: POAuthorizationDecision
    reason: str = Field(min_length=1, max_length=2000)
    idempotency_key: str = Field(min_length=8, max_length=128)

    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)


class ProductProblemLinkPOAuthorizationResponse(BaseModel):
    authorization_id: str
    link_id: str
    assertion_key: str | None = None
    revision_no: int | None = None
    actor_id: str
    actor_role: Literal["PO"]
    decision: POAuthorizationDecision
    reason: str
    correlation_id: str
    timestamp: datetime | None = None

    model_config = ConfigDict(from_attributes=True)
