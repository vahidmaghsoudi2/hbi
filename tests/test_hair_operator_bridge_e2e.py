"""Full synthetic operator path with professional protocol."""
from __future__ import annotations

from app.hair_color.adapter import HairColorAdapter
from app.hair_color.mixing_engine import MixingEngine
from app.hair_color.operator_bridge import (
    build_operator_intake,
    confirm_fields_for_consult,
    missing_required,
)
from app.hair_color.permission_gate import assert_consult_allowed, resolve_mixing_mode


def test_instagram_reference_plus_zoom_to_consultation():
    intake = build_operator_intake(
        case_id="SYNTHETIC-GALLERY-001",
        images=[
            {"role": "REFERENCE_WISH", "quality": "EVALUABLE", "source_note": "social_network_reference"},
            {"role": "OBSERVED_CAPTURE", "quality": "EVALUABLE", "device_note": "zoom_approx_200x", "region_note": "root_mid_tip"},
        ],
        operator_observation={
            "current_level": {"value": 5, "knowledge_state": "NOT_ASKED", "source": "OPERATOR_DRAFT"},
            "gray_percent": {"value": 35, "knowledge_state": "NOT_ASKED", "source": "OPERATOR_DRAFT"},
            "visible_undertone": {"value": "brass", "knowledge_state": "NOT_ASKED", "source": "OPERATOR_DRAFT"},
        },
        client_wish={
            "target_level": {"value": 6, "knowledge_state": "NOT_ASKED", "source": "CLIENT_STATED"},
            "target_tone_family": {"value": "ash", "knowledge_state": "NOT_ASKED", "source": "CLIENT_STATED"},
        },
    )
    assert intake.ready_for_operator_confirm is True
    draft = {k: v.to_dict() for k, v in intake.draft_fields.items()}
    hair = confirm_fields_for_consult(
        draft_fields=draft,
        confirmed_keys=["current_level", "target_level", "target_tone_family", "gray_percent", "visible_undertone"],
    )
    assert missing_required(hair) == []
    mode = resolve_mixing_mode(env={})
    assert_consult_allowed(case_id="SYNTHETIC-GALLERY-001", mode=mode)
    request = {
        "contract_version": "0.3-professional",
        "request_id": "REQ-GALLERY-001",
        "operation": "EVALUATE_CASE",
        "case_ref": "SYNTHETIC-GALLERY-001",
        "case_version": 1,
        "target_version": 1,
        "case_context": {"hair_color": hair, "synthetic": True},
        "evidence_context": [{"evidence_ref": "KNOWLEDGE:bijourka_mixing_candidate_v1"}],
        "policy_context": {"professional_protocol": "ENABLED_BY_PO_20261211"},
    }
    result = HairColorAdapter(MixingEngine()).evaluate(request)
    assert result["engine_state"] == "SUGGESTION_REVIEWABLE"
    assert result["options"]
    assert "professional_protocol" in result["options"][0]
