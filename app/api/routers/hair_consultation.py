"""Synthetic-only API for Hair Color Consultation Engine v1.

Provides risk assessment + three scenarios (conservative / balanced / not_recommended).
Stateless and SYNTHETIC- only (PO-66-09).
Does not emit chemical execution instructions.
"""
from __future__ import annotations

from typing import Any, Literal
from uuid import uuid4

from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel, ConfigDict, Field

from app.core.authorization import require_any_role
from app.hair_color.consultation_engine import ConsultationEngine
from app.hair_color.permission_gate import assert_consult_allowed, resolve_mixing_mode
from app.models.user_role import ROLE_ADMIN, ROLE_PO, ROLE_REVIEWER_QA

router = APIRouter()


class ConsultationCaseInput(BaseModel):
    model_config = ConfigDict(extra="forbid")

    current_level: float | None = Field(None, description="سطح فعلی ساقه یا کلی")
    current_level_root: float | None = Field(None, description="سطح ریشه")
    target_level: float | None = Field(None, description="سطح هدف")
    target_shade: str | None = Field(None, description="کد یا نام رنگ هدف، مثلاً 7.53 یا شکلاتی")
    gray_percent: float | None = Field(None, ge=0, le=100)
    porosity: Literal["low", "medium", "high"] | None = "medium"
    thickness: Literal["fine", "medium", "coarse"] | None = "medium"
    previous_color: str | None = Field(None, description="رنگ قبلی، مثلاً شرابی")
    last_color_days_ago: int | None = Field(None, ge=0)
    chemical_history: list[str] = Field(default_factory=list)
    notes: str | None = None


class HairConsultationRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")

    case_id: str = Field(..., description="Must start with SYNTHETIC-")
    case_version: int = Field(1, ge=1)
    hair: ConsultationCaseInput
    request_id: str | None = None


@router.get("/consultation/input-schema")
async def consultation_input_schema(
    _auth=Depends(require_any_role(ROLE_REVIEWER_QA, ROLE_PO, ROLE_ADMIN)),
):
    """Describe inputs for the V1 consultation decision engine."""
    return {
        "endpoint": "POST /api/v1/hair/consultation/evaluate",
        "synthetic_only": True,
        "chemical_execution": "PROHIBITED",
        "purpose": "Risk assessment + three scenarios (conservative / balanced / not_recommended)",
        "required_hints": [
            "previous_color یا chemical_history",
            "target_shade یا target_level",
            "current_level یا current_level_root",
        ],
        "optional_fields": [
            "gray_percent",
            "porosity",
            "thickness",
            "last_color_days_ago",
            "notes",
        ],
        "docs": [
            "docs/homepage/encyclopedia/hair-color/knowledge/consultation_protocol_v1.md",
            "app/hair_color/consultation_engine.py",
        ],
    }


@router.post("/consultation/evaluate")
async def evaluate_consultation(
    payload: HairConsultationRequest,
    _auth=Depends(require_any_role(ROLE_REVIEWER_QA, ROLE_PO, ROLE_ADMIN)),
):
    """Run V1 consultation decision engine on a synthetic case (computed-only)."""
    mode = resolve_mixing_mode()
    try:
        assert_consult_allowed(case_id=payload.case_id, mode=mode)
    except PermissionError as exc:
        raise HTTPException(status_code=403, detail=str(exc)) from exc

    case_dict: dict[str, Any] = payload.hair.model_dump(exclude_none=True)
    engine = ConsultationEngine()
    result = engine.evaluate(case_dict)

    request_id = payload.request_id or f"REQ-SYN-CONSULT-{uuid4().hex[:12]}"

    return {
        "persistence": "COMPUTED_ONLY",
        "display_allowed": False,
        "client_visible": False,
        "synthetic": True,
        "mode": mode,
        "case_id": payload.case_id,
        "request_id": request_id,
        "consultation": result.to_dict(),
        "consultation_text_fa": result.format_fa(),
        "chemical_execution": "PROHIBITED",
        "requires_operator_approval": True,
    }
