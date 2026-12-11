"""Operator bridge tests: evidence metadata → confirm → consult path."""
from __future__ import annotations

import pytest

from app.hair_color.operator_bridge import (
    build_operator_intake,
    confirm_fields_for_consult,
    missing_required,
)


def test_rejects_non_synthetic_case():
    with pytest.raises(ValueError, match="SYNTHETIC"):
        build_operator_intake(
            case_id="REAL-1",
            images=[],
            operator_observation={},
            client_wish={},
        )


def test_not_evaluable_image_blocks_confirm_readiness():
    result = build_operator_intake(
        case_id="SYNTHETIC-OP-1",
        images=[{"role": "OBSERVED_CAPTURE", "quality": "NOT_EVALUABLE", "device_note": "zoom200"}],
        operator_observation={},
        client_wish={},
    )
    assert result.ready_for_operator_confirm is False
    assert any("NOT_EVALUABLE" in r for r in result.blocking_reasons)


def test_system_hint_cannot_be_known():
    result = build_operator_intake(
        case_id="SYNTHETIC-OP-2",
        images=[{"role": "REFERENCE_WISH", "quality": "EVALUABLE", "source_note": "social"}],
        operator_observation={},
        client_wish={
            "target_tone_family": {
                "value": "ash",
                "knowledge_state": "KNOWN",
                "source": "SYSTEM_HINT",
            }
        },
    )
    assert result.draft_fields["target_tone_family"].knowledge_state == "NOT_ASKED"


def test_confirm_promotes_only_listed_fields():
    draft = {
        "current_level": {"value": 5, "knowledge_state": "NOT_ASKED"},
        "target_level": {"value": 6, "knowledge_state": "NOT_ASKED"},
        "target_tone_family": {"value": "ash", "knowledge_state": "NOT_ASKED"},
        "gray_percent": {"value": 40, "knowledge_state": "NOT_ASKED"},
    }
    hair = confirm_fields_for_consult(
        draft_fields=draft,
        confirmed_keys=["current_level", "target_level", "target_tone_family", "gray_percent"],
    )
    assert missing_required(hair) == []
    assert hair["current_level"]["knowledge_state"] == "KNOWN"


def test_unconfirmed_known_is_downgraded():
    draft = {
        "current_level": {"value": 5, "knowledge_state": "KNOWN"},
        "target_level": {"value": 6, "knowledge_state": "KNOWN"},
        "target_tone_family": {"value": "ash", "knowledge_state": "KNOWN"},
        "gray_percent": {"value": 40, "knowledge_state": "KNOWN"},
    }
    hair = confirm_fields_for_consult(draft_fields=draft, confirmed_keys=[])
    assert hair["current_level"]["knowledge_state"] == "NOT_ASKED"
    assert missing_required(hair)
