"""Synthetic-only API for Bijourka mixing consultation (candidate engine).

Stateless: caller supplies case context; nothing is persisted.
Only SYNTHETIC- case identifiers are accepted (PO-66-09).
Does not authorize chemical execution or emit oxidant/time formulas.
"""
from __future__ import annotations

from typing import Any, Literal
from uuid import uuid4

from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel, ConfigDict, Field

from app.core.authorization import require_any_role
from app.hair_color.adapter import AdapterContractError, EngineExecutionFailure, HairColorAdapter
from app.hair_color.mixing_engine import MixingEngine
from app.models.user_role import ROLE_ADMIN, ROLE_PO, ROLE_REVIEWER_QA

router = APIRouter()

KnowledgeState = Literal["KNOWN", "UNKNOWN", "NOT_ASKED", "MISSING", "CONFLICT", "NOT_APPLICABLE"]


class FieldValue(BaseModel):
    model_config = ConfigDict(extra="forbid")

    value: Any | None = None
    knowledge_state: KnowledgeState = "KNOWN"


class HairColorCaseFields(BaseModel):
    model_config = ConfigDict(extra="forbid")

    current_level: FieldValue | None = None
    target_level: FieldValue | None = None
    target_tone_family: FieldValue | None = None
    gray_percent: FieldValue | None = None
    visible_undertone: FieldValue | None = None
    prior_color_history: FieldValue | None = None
    desired_result_description: FieldValue | None = None
    porosity_or_damage_notes: FieldValue | None = None


class HairMixingConsultRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")

    case_id: str = Field(..., description="Must start with SYNTHETIC-")
    case_version: int = Field(..., ge=1)
    target_version: int = Field(..., ge=1)
    operation: Literal["EVALUATE_CASE", "REEVALUATE", "ANSWER_QUESTION"] = "EVALUATE_CASE"
    hair_color: HairColorCaseFields
    evidence_ref: str = "KNOWLEDGE:bijourka_mixing_candidate_v1"
    request_id: str | None = None


def _field_dict(field: FieldValue | None) -> dict[str, Any] | None:
    if field is None:
        return {"knowledge_state": "NOT_ASKED"}
    return {"value": field.value, "knowledge_state": field.knowledge_state}


def _build_adapter_request(payload: HairMixingConsultRequest) -> dict[str, Any]:
    hc = payload.hair_color
    hair_map = {
        "current_level": _field_dict(hc.current_level),
        "target_level": _field_dict(hc.target_level),
        "target_tone_family": _field_dict(hc.target_tone_family),
        "gray_percent": _field_dict(hc.gray_percent),
        "visible_undertone": _field_dict(hc.visible_undertone),
        "prior_color_history": _field_dict(hc.prior_color_history),
        "desired_result_description": _field_dict(hc.desired_result_description),
        "porosity_or_damage_notes": _field_dict(hc.porosity_or_damage_notes),
    }
    return {
        "contract_version": "0.2-draft",
        "request_id": payload.request_id or f"REQ-SYN-MIX-{uuid4().hex[:12]}",
        "operation": payload.operation,
        "case_ref": payload.case_id,
        "case_version": payload.case_version,
        "target_version": payload.target_version,
        "case_context": {"hair_color": hair_map, "synthetic": True},
        "evidence_context": [{"evidence_ref": payload.evidence_ref}],
        "policy_context": {"chemical_execution_instructions": "PROHIBITED"},
    }


@router.post("/mixing/consult")
async def consult_hair_mixing(
    payload: HairMixingConsultRequest,
    _auth=Depends(require_any_role(ROLE_REVIEWER_QA, ROLE_PO, ROLE_ADMIN)),
):
    """Run candidate mixing engine on a synthetic case context (computed-only)."""
    if not payload.case_id.startswith("SYNTHETIC-"):
        raise HTTPException(
            status_code=422,
            detail="PO-66-09 permits synthetic case identifiers only.",
        )

    request = _build_adapter_request(payload)
    adapter = HairColorAdapter(MixingEngine())

    try:
        result = adapter.evaluate(request)
    except AdapterContractError as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc
    except EngineExecutionFailure as exc:
        raise HTTPException(
            status_code=503,
            detail={"reason_code": getattr(exc, "reason_code", "ENGINE_FAIL"), "message": str(exc)},
        ) from exc
    except FileNotFoundError as exc:
        raise HTTPException(
            status_code=503,
            detail=f"Mixing knowledge unavailable: {exc}",
        ) from exc

    return {
        "persistence": "COMPUTED_ONLY",
        "display_allowed": False,
        "client_visible": False,
        "synthetic": True,
        "case_id": payload.case_id,
        "consultation": result,
        "chemical_execution": "PROHIBITED",
    }
