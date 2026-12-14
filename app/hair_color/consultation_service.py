"""Hair-color mixing consultation unit facade — professional protocol enabled."""
from __future__ import annotations

from typing import Any, Mapping
from uuid import uuid4

from app.hair_color.adapter import HairColorAdapter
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

CONTRACT = "0.3-professional"


def run_operator_consultation(
    *,
    case_id: str,
    case_version: int = 1,
    target_version: int = 1,
    images: list[Mapping[str, Any]] | None = None,
    operator_observation: Mapping[str, Any] | None = None,
    client_wish: Mapping[str, Any] | None = None,
    confirmed_fields: list[str] | None = None,
    evidence_ref: str = "KNOWLEDGE:bijourka_mixing_candidate_v1",
    request_id: str | None = None,
    knowledge: dict[str, Any] | None = None,
) -> dict[str, Any]:
    intake = build_operator_intake(
        case_id=case_id,
        images=list(images or []),
        operator_observation=dict(operator_observation or {}),
        client_wish=dict(client_wish or {}),
    )
    intake_dict = intake.to_dict()

    if not intake.ready_for_operator_confirm:
        return {
            "unit": "hair_color_mixing_consultation",
            "status": "BLOCKED_INTAKE",
            "persistence": "COMPUTED_ONLY",
            "synthetic": True,
            "intake": intake_dict,
            "consultation": None,
        }

    if not confirmed_fields:
        return {
            "unit": "hair_color_mixing_consultation",
            "status": "AWAITING_OPERATOR_CONFIRMATION",
            "persistence": "COMPUTED_ONLY",
            "synthetic": True,
            "intake": intake_dict,
            "consultation": None,
            "next_step": {
                "action": "OPERATOR_CONFIRM_FIELDS",
                "message_fa": "فیلدهای سطح، ته‌رنگ، سفید و هدف را پس از مشاهده تأیید کنید.",
            },
        }

    draft = {k: v.to_dict() for k, v in intake.draft_fields.items()}
    hair = confirm_fields_for_consult(draft_fields=draft, confirmed_keys=list(confirmed_fields))
    missing = missing_required(hair)
    if missing:
        return {
            "unit": "hair_color_mixing_consultation",
            "status": "NEEDS_FIELDS",
            "persistence": "COMPUTED_ONLY",
            "synthetic": True,
            "hair_color": hair,
            "missing_required_fields": missing,
            "consultation": None,
        }

    mode = resolve_mixing_mode()
    assert_consult_allowed(case_id=case_id, mode=mode)

    rid = request_id or f"REQ-UNIT-{uuid4().hex[:12]}"
    request = {
        "contract_version": CONTRACT,
        "request_id": rid,
        "operation": "EVALUATE_CASE",
        "case_ref": case_id,
        "case_version": case_version,
        "target_version": target_version,
        "case_context": {"hair_color": hair, "synthetic": True},
        "evidence_context": [{"evidence_ref": evidence_ref}],
        "policy_context": {"professional_protocol": "ENABLED_BY_PO_20261211"},
    }
    engine = MixingEngine(knowledge=knowledge) if knowledge is not None else MixingEngine()
    result = HairColorAdapter(engine).evaluate(request)
    audit = build_audit_event(
        case_id=case_id,
        request_id=rid,
        mode=mode,
        consultation=result,
        notes=["unit=hair_color_mixing_consultation", "protocol=professional"],
    )

    return {
        "unit": "hair_color_mixing_consultation",
        "status": "CONSULTED",
        "persistence": "COMPUTED_ONLY",
        "synthetic": True,
        "mixing_mode": mode,
        "professional_protocol": True,
        "intake": intake_dict,
        "hair_color": hair,
        "consultation": result,
        "audit": audit.to_dict(),
    }
