"""Full synthetic operator path: reference wish + zoom observe → confirm → consult."""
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
    """Mirrors gallery flow without auto vision KNOWN values."""
    intake = build_operator_intake(
        case_id="SYNTHETIC-GALLERY-001",
        images=[
            {
                "role": "REFERENCE_WISH",
                "quality": "EVALUABLE",
                "source_note": "social_network_reference",
                "device_note": "phone_screenshot",
            },
            {
                "role": "OBSERVED_CAPTURE",
                "quality": "EVALUABLE",
                "source_note": "gallery_zoom",
                "device_note": "zoom_approx_200x",
                "region_note": "root_mid_tip",
                "light_note": "neutral_indoor",
            },
        ],
        operator_observation={
            "current_level": {
                "value": 5,
                "knowledge_state": "NOT_ASKED",
                "source": "OPERATOR_DRAFT",
                "note": "after zoom view",
            },
            "gray_percent": {
                "value": 35,
                "knowledge_state": "NOT_ASKED",
                "source": "OPERATOR_DRAFT",
            },
            "visible_undertone": {
                "value": "brass",
                "knowledge_state": "NOT_ASKED",
                "source": "OPERATOR_DRAFT",
            },
        },
        client_wish={
            "target_level": {
                "value": 6,
                "knowledge_state": "NOT_ASKED",
                "source": "CLIENT_STATED",
            },
            "target_tone_family": {
                "value": "ash",
                "knowledge_state": "NOT_ASKED",
                "source": "CLIENT_STATED",
                "note": "wants cool look like reference photo",
            },
        },
    )

    assert intake.ready_for_operator_confirm is True
    assert intake.blocking_reasons == ()
    assert len(intake.images) == 2

    draft = {k: v.to_dict() for k, v in intake.draft_fields.items()}
    # Operator confirms after reviewing images — only then KNOWN
    hair = confirm_fields_for_consult(
        draft_fields=draft,
        confirmed_keys=[
            "current_level",
            "target_level",
            "target_tone_family",
            "gray_percent",
            "visible_undertone",
        ],
    )
    assert missing_required(hair) == []

    mode = resolve_mixing_mode(env={})
    assert_consult_allowed(case_id="SYNTHETIC-GALLERY-001", mode=mode)

    request = {
        "contract_version": "0.2-draft",
        "request_id": "REQ-GALLERY-001",
        "operation": "EVALUATE_CASE",
        "case_ref": "SYNTHETIC-GALLERY-001",
        "case_version": 1,
        "target_version": 1,
        "case_context": {"hair_color": hair, "synthetic": True},
        "evidence_context": [{"evidence_ref": "KNOWLEDGE:bijourka_mixing_candidate_v1"}],
        "policy_context": {"chemical_execution_instructions": "PROHIBITED"},
    }
    result = HairColorAdapter(MixingEngine()).evaluate(request)

    assert result["engine_state"] in {
        "SUGGESTION_REVIEWABLE",
        "NEEDS_MORE_INFORMATION",
        "STOP_OR_REFER_WITH_REASON",
    }
    if result["engine_state"] == "SUGGESTION_REVIEWABLE":
        assert result["options"]
        assert all("suggested_shade_codes" in o for o in result["options"])
