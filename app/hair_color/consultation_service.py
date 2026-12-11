"""Hair-color mixing consultation unit facade (synthetic, fail-closed).

Owns the operational path for this domain unit:
operator evidence → field confirmation → MixingEngine → audit envelope.

Does not persist, does not process real client ids, does not emit chemistry.
"""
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
    """One-shot unit path for gallery-style synthetic consultation."""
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
            "chemical_execution": "PROHIBITED",
            "intake": intake_dict,
            "consultation": None,
            "next_step": {
                "action": "FIX_IMAGE_OR_DATA",
                "message_fa": "تصویر غیرقابل ارزیابی یا مانع intake؛ تصویر مجدد یا تکمیل داده لازم است.",
            },
        }

    if not confirmed_fields:
        return {
            "unit": "hair_color_mixing_consultation",
            "status": "AWAITING_OPERATOR_CONFIRMATION",
            "persistence": "COMPUTED_ONLY",
            "synthetic": True,
            "chemical_execution": "PROHIBITED",
            "intake": intake_dict,
            "consultation": None,
            "next_step": {
                "action": "OPERATOR_CONFIRM_FIELDS",
                "message_fa": "پس از مشاهده مرجع و زوم، فیلدهای سطح، ته‌رنگ، سفید و هدف را تأیید کنید.",
                "required_fields": [
                    "current_level",
                    "target_level",
                    "target_tone_family",
                    "gray_percent",
                ],
            },
        }

    draft = {k: v.to_dict() for k, v in intake.draft_fields.items()}
    # Allow caller overrides inside operator_observation / client_wish already in draft
    hair = confirm_fields_for_consult(draft_fields=draft, confirmed_keys=list(confirmed_fields))
    missing = missing_required(hair)
    if missing:
        return {
            "unit": "hair_color_mixing_consultation",
            "status": "NEEDS_FIELDS",
            "persistence": "COMPUTED_ONLY",
            "synthetic": True,
            "chemical_execution": "PROHIBITED",
            "intake": intake_dict,
            "hair_color": hair,
            "missing_required_fields": missing,
            "consultation": None,
            "next_step": {
                "action": "COMPLETE_REQUIRED_FIELDS",
                "message_fa": "فیلدهای الزامی هنوز کامل یا تأیید نشده‌اند.",
                "fields": missing,
            },
        }

    mode = resolve_mixing_mode()
    assert_consult_allowed(case_id=case_id, mode=mode)

    rid = request_id or f"REQ-UNIT-{uuid4().hex[:12]}"
    request = {
        "contract_version": "0.2-draft",
        "request_id": rid,
        "operation": "EVALUATE_CASE",
        "case_ref": case_id,
        "case_version": case_version,
        "target_version": target_version,
        "case_context": {"hair_color": hair, "synthetic": True},
        "evidence_context": [{"evidence_ref": evidence_ref}],
        "policy_context": {"chemical_execution_instructions": "PROHIBITED"},
    }
    engine = MixingEngine(knowledge=knowledge) if knowledge is not None else MixingEngine()
    result = HairColorAdapter(engine).evaluate(request)
    audit = build_audit_event(
        case_id=case_id,
        request_id=rid,
        mode=mode,
        consultation=result,
        notes=["unit=hair_color_mixing_consultation", "path=operator_facade"],
    )

    return {
        "unit": "hair_color_mixing_consultation",
        "status": "CONSULTED",
        "persistence": "COMPUTED_ONLY",
        "display_allowed": False,
        "client_visible": False,
        "synthetic": True,
        "mixing_mode": mode,
        "chemical_execution": "PROHIBITED",
        "intake": intake_dict,
        "hair_color": hair,
        "consultation": result,
        "audit": audit.to_dict(),
    }
