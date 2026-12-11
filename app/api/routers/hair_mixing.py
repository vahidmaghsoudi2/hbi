"""Synthetic-only API for Bijourka mixing consultation (candidate engine).

Stateless: caller supplies case context; nothing is persisted.
Only SYNTHETIC- case identifiers are accepted (PO-66-09).
Permission gate: HBI_HAIR_MIXING_MODE=off|synthetic_only|candidate.
Operator bridge: image metadata + drafts → human confirm → consult.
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
from app.hair_color.operator_bridge import (
    build_operator_intake,
    confirm_fields_for_consult,
    missing_required,
)
from app.hair_color.permission_gate import (
    assert_consult_allowed,
    build_audit_event,
    resolve_mixing_mode,
)
from app.models.user_role import ROLE_ADMIN, ROLE_PO, ROLE_REVIEWER_QA

router = APIRouter()

KnowledgeState = Literal["KNOWN", "UNKNOWN", "NOT_ASKED", "MISSING", "CONFLICT", "NOT_APPLICABLE"]

_REQUIRED_INPUT_FIELDS = (
    "current_level",
    "target_level",
    "target_tone_family",
    "gray_percent",
)
_OPTIONAL_INPUT_FIELDS = (
    "visible_undertone",
    "prior_color_history",
    "desired_result_description",
    "porosity_or_damage_notes",
)
_TONE_FAMILIES = (
    "natural",
    "ash",
    "smoky",
    "olive",
    "gold",
    "beige",
    "mocha",
    "chocolate",
    "honey",
    "hazelnut",
    "cappuccino",
    "biscuit",
    "cherry",
    "wine",
    "red",
    "special",
)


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


class ImageMetaIn(BaseModel):
    model_config = ConfigDict(extra="forbid")

    role: Literal["REFERENCE_WISH", "OBSERVED_CAPTURE"]
    quality: Literal["EVALUABLE", "NOT_EVALUABLE", "UNKNOWN"] = "UNKNOWN"
    device_note: str = ""
    light_note: str = ""
    region_note: str = ""
    source_note: str = ""


class DraftFieldIn(BaseModel):
    model_config = ConfigDict(extra="forbid")

    value: Any | None = None
    knowledge_state: KnowledgeState = "NOT_ASKED"
    source: Literal["OPERATOR_DRAFT", "CLIENT_STATED", "SYSTEM_HINT", "UNSET"] = "OPERATOR_DRAFT"
    note: str = ""


class OperatorIntakeRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")

    case_id: str
    images: list[ImageMetaIn] = Field(default_factory=list)
    operator_observation: dict[str, DraftFieldIn] = Field(default_factory=dict)
    client_wish: dict[str, DraftFieldIn] = Field(default_factory=dict)


class OperatorConfirmConsultRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")

    case_id: str
    case_version: int = Field(..., ge=1)
    target_version: int = Field(..., ge=1)
    confirmed_fields: list[str]
    draft_fields: dict[str, DraftFieldIn]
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


def _run_engine(case_id: str, case_version: int, target_version: int, hair_map: dict, evidence_ref: str, request_id: str | None):
    mode = resolve_mixing_mode()
    try:
        assert_consult_allowed(case_id=case_id, mode=mode)
    except PermissionError as exc:
        raise HTTPException(status_code=403, detail=str(exc)) from exc

    request = {
        "contract_version": "0.2-draft",
        "request_id": request_id or f"REQ-SYN-MIX-{uuid4().hex[:12]}",
        "operation": "EVALUATE_CASE",
        "case_ref": case_id,
        "case_version": case_version,
        "target_version": target_version,
        "case_context": {"hair_color": hair_map, "synthetic": True},
        "evidence_context": [{"evidence_ref": evidence_ref}],
        "policy_context": {"chemical_execution_instructions": "PROHIBITED"},
    }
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
        raise HTTPException(status_code=503, detail=f"Mixing knowledge unavailable: {exc}") from exc

    audit = build_audit_event(
        case_id=case_id,
        request_id=request["request_id"],
        mode=mode,
        consultation=result,
        notes=["permission_gate_passed", f"mode={mode}", "path=operator_bridge"],
    )
    return mode, result, audit, request["request_id"]


@router.get("/mixing/input-schema")
async def hair_mixing_input_schema(
    _auth=Depends(require_any_role(ROLE_REVIEWER_QA, ROLE_PO, ROLE_ADMIN)),
):
    """Describe structured text inputs for the synthetic mixing consultation MVP."""
    return {
        "path": "text_structured_mvp",
        "endpoint": "POST /api/v1/hair/mixing/consult",
        "operator_bridge": {
            "intake": "POST /api/v1/hair/mixing/operator-intake",
            "confirm_consult": "POST /api/v1/hair/mixing/operator-confirm-consult",
        },
        "synthetic_only": True,
        "image_auto_known": False,
        "chemical_execution": "PROHIBITED",
        "mixing_mode_env": "HBI_HAIR_MIXING_MODE",
        "mixing_mode_values": ["off", "synthetic_only", "candidate"],
        "required_fields": list(_REQUIRED_INPUT_FIELDS),
        "optional_fields": list(_OPTIONAL_INPUT_FIELDS),
        "target_tone_family_values": list(_TONE_FAMILIES),
        "knowledge_states": [
            "KNOWN",
            "UNKNOWN",
            "NOT_ASKED",
            "MISSING",
            "CONFLICT",
            "NOT_APPLICABLE",
        ],
        "docs": [
            "docs/homepage/encyclopedia/hair-color/knowledge/hair_color_consultation_io_contract_v0.1.md",
            "docs/homepage/encyclopedia/hair-color/knowledge/hair_color_text_consultation_path_v1.md",
            "docs/homepage/encyclopedia/hair-color/knowledge/hair_color_operator_bridge_v1.md",
        ],
    }


@router.post("/mixing/operator-intake")
async def operator_intake(
    payload: OperatorIntakeRequest,
    _auth=Depends(require_any_role(ROLE_REVIEWER_QA, ROLE_PO, ROLE_ADMIN)),
):
    """Build draft fields from image metadata + operator/client statements (no CV KNOWN)."""
    try:
        result = build_operator_intake(
            case_id=payload.case_id,
            images=[img.model_dump() for img in payload.images],
            operator_observation={k: v.model_dump() for k, v in payload.operator_observation.items()},
            client_wish={k: v.model_dump() for k, v in payload.client_wish.items()},
        )
    except ValueError as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc
    return result.to_dict()


@router.post("/mixing/operator-confirm-consult")
async def operator_confirm_consult(
    payload: OperatorConfirmConsultRequest,
    _auth=Depends(require_any_role(ROLE_REVIEWER_QA, ROLE_PO, ROLE_ADMIN)),
):
    """After operator confirms fields, run mixing engine (synthetic-only)."""
    draft = {k: v.model_dump() for k, v in payload.draft_fields.items()}
    hair_map = confirm_fields_for_consult(draft_fields=draft, confirmed_keys=payload.confirmed_fields)
    missing = missing_required(hair_map)
    if missing:
        return {
            "persistence": "COMPUTED_ONLY",
            "synthetic": True,
            "path": "operator_bridge",
            "case_id": payload.case_id,
            "status": "NEEDS_OPERATOR_CONFIRMATION",
            "missing_required_fields": missing,
            "hair_color": hair_map,
            "consultation": None,
            "chemical_execution": "PROHIBITED",
        }

    mode, result, audit, req_id = _run_engine(
        case_id=payload.case_id,
        case_version=payload.case_version,
        target_version=payload.target_version,
        hair_map=hair_map,
        evidence_ref=payload.evidence_ref,
        request_id=payload.request_id,
    )
    return {
        "persistence": "COMPUTED_ONLY",
        "display_allowed": False,
        "client_visible": False,
        "synthetic": True,
        "mixing_mode": mode,
        "path": "operator_bridge",
        "case_id": payload.case_id,
        "request_id": req_id,
        "hair_color": hair_map,
        "consultation": result,
        "audit": audit.to_dict(),
        "chemical_execution": "PROHIBITED",
    }


@router.post("/mixing/consult")
async def consult_hair_mixing(
    payload: HairMixingConsultRequest,
    _auth=Depends(require_any_role(ROLE_REVIEWER_QA, ROLE_PO, ROLE_ADMIN)),
):
    """Run candidate mixing engine on a synthetic case context (computed-only)."""
    request = _build_adapter_request(payload)
    mode, result, audit, _req_id = _run_engine(
        case_id=payload.case_id,
        case_version=payload.case_version,
        target_version=payload.target_version,
        hair_map=request["case_context"]["hair_color"],
        evidence_ref=payload.evidence_ref,
        request_id=request["request_id"],
    )
    return {
        "persistence": "COMPUTED_ONLY",
        "display_allowed": False,
        "client_visible": False,
        "synthetic": True,
        "mixing_mode": mode,
        "path": "text_structured_mvp",
        "case_id": payload.case_id,
        "consultation": result,
        "audit": audit.to_dict(),
        "chemical_execution": "PROHIBITED",
    }
