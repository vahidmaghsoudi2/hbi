"""Consultation unit facade tests."""
from __future__ import annotations

from app.hair_color.consultation_service import run_operator_consultation

MIN_KNOWLEDGE = {
    "status": "CANDIDATE",
    "shade_index": [
        {"series": "طبیعی", "code": "6", "code_latin": "6", "name_fa": "بلوند تیره", "level": 6},
        {"series": "خاکستری", "code": "6.1", "code_latin": "6.1", "name_fa": "بلوند خاکستری تیره", "level": 6},
    ],
    "mixing_patterns": [
        {
            "pattern_id": "P01_gray_coverage_natural",
            "confidence": "MEDIUM",
            "guidance": {"primary_series": ["طبیعی"], "principle": "gray"},
        },
        {
            "pattern_id": "P02_cool_ash_result",
            "confidence": "MEDIUM",
            "guidance": {"primary_series": ["خاکستری"], "principle": "ash"},
        },
        {
            "pattern_id": "P03_counter_orange_brass",
            "confidence": "LOW",
            "guidance": {"primary_series": ["خاکستری"], "principle": "brass"},
        },
    ],
}


def test_awaits_confirmation_before_engine():
    out = run_operator_consultation(
        case_id="SYNTHETIC-UNIT-1",
        images=[{"role": "OBSERVED_CAPTURE", "quality": "EVALUABLE"}],
        operator_observation={
            "current_level": {"value": 5, "knowledge_state": "NOT_ASKED", "source": "OPERATOR_DRAFT"},
            "gray_percent": {"value": 40, "knowledge_state": "NOT_ASKED", "source": "OPERATOR_DRAFT"},
        },
        client_wish={
            "target_level": {"value": 6, "knowledge_state": "NOT_ASKED", "source": "CLIENT_STATED"},
            "target_tone_family": {"value": "ash", "knowledge_state": "NOT_ASKED", "source": "CLIENT_STATED"},
        },
        confirmed_fields=None,
        knowledge=MIN_KNOWLEDGE,
    )
    assert out["status"] == "AWAITING_OPERATOR_CONFIRMATION"
    assert out["consultation"] is None


def test_full_unit_consult_after_confirm():
    out = run_operator_consultation(
        case_id="SYNTHETIC-UNIT-2",
        images=[
            {"role": "REFERENCE_WISH", "quality": "EVALUABLE", "source_note": "social"},
            {"role": "OBSERVED_CAPTURE", "quality": "EVALUABLE", "device_note": "zoom200"},
        ],
        operator_observation={
            "current_level": {"value": 5, "knowledge_state": "NOT_ASKED", "source": "OPERATOR_DRAFT"},
            "gray_percent": {"value": 40, "knowledge_state": "NOT_ASKED", "source": "OPERATOR_DRAFT"},
            "visible_undertone": {"value": "brass", "knowledge_state": "NOT_ASKED", "source": "OPERATOR_DRAFT"},
        },
        client_wish={
            "target_level": {"value": 6, "knowledge_state": "NOT_ASKED", "source": "CLIENT_STATED"},
            "target_tone_family": {"value": "ash", "knowledge_state": "NOT_ASKED", "source": "CLIENT_STATED"},
        },
        confirmed_fields=[
            "current_level",
            "target_level",
            "target_tone_family",
            "gray_percent",
            "visible_undertone",
        ],
        knowledge=MIN_KNOWLEDGE,
    )
    assert out["status"] == "CONSULTED"
    assert out["chemical_execution"] == "PROHIBITED"
    assert out["consultation"]["engine_state"] == "SUGGESTION_REVIEWABLE"
    assert out["consultation"]["options"]
