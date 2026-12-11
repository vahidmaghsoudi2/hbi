"""Professional mixing consultation path tests."""
from __future__ import annotations

from app.hair_color.adapter import HairColorAdapter
from app.hair_color.mixing_engine import MixingEngine

MIN_KNOWLEDGE = {
    "status": "CANDIDATE",
    "shade_index": [
        {"series": "طبیعی", "code": "6", "code_latin": "6", "name_fa": "بلوند تیره", "level": 6},
        {"series": "خاکستری", "code": "6.1", "code_latin": "6.1", "name_fa": "بلوند خاکستری تیره", "level": 6},
    ],
    "mixing_patterns": [
        {
            "pattern_id": "P01_gray_coverage_natural",
            "intent": "gray_coverage",
            "confidence": "MEDIUM",
            "guidance": {"primary_series": ["طبیعی"], "principle": "Natural base."},
        },
        {
            "pattern_id": "P02_cool_ash_result",
            "intent": "cool_ash",
            "confidence": "MEDIUM",
            "guidance": {"primary_series": ["خاکستری"], "principle": "Ash cool."},
        },
    ],
}


def _build_adapter_request(*, case_id: str, hair_color: dict) -> dict:
    return {
        "contract_version": "0.3-professional",
        "request_id": "REQ-SYN-MIX-TEST",
        "operation": "EVALUATE_CASE",
        "case_ref": case_id,
        "case_version": 1,
        "target_version": 1,
        "case_context": {"hair_color": hair_color, "synthetic": True},
        "evidence_context": [{"evidence_ref": "KNOWLEDGE:bijourka_mixing_candidate_v1"}],
        "policy_context": {"professional_protocol": "ENABLED_BY_PO_20261211"},
    }


def test_synthetic_path_includes_professional_protocol():
    engine = MixingEngine(knowledge=MIN_KNOWLEDGE)
    adapter = HairColorAdapter(engine)
    result = adapter.evaluate(
        _build_adapter_request(
            case_id="SYNTHETIC-MIX-001",
            hair_color={
                "current_level": {"value": 5, "knowledge_state": "KNOWN"},
                "target_level": {"value": 6, "knowledge_state": "KNOWN"},
                "target_tone_family": {"value": "ash", "knowledge_state": "KNOWN"},
                "gray_percent": {"value": 40, "knowledge_state": "KNOWN"},
            },
        )
    )
    assert result["engine_state"] == "SUGGESTION_REVIEWABLE"
    assert result["options"]
    proto = result["options"][0]["professional_protocol"]
    assert proto["developer_volume"] in {10, 20, 30, 40}
    assert "min" in proto["processing_time_minutes"]
    assert "mix_ratio_color_or_bleach_to_developer" in proto


def test_high_lift_requests_bleach():
    engine = MixingEngine(knowledge=MIN_KNOWLEDGE)
    adapter = HairColorAdapter(engine)
    # Need patterns that still match - ash with large lift
    result = adapter.evaluate(
        _build_adapter_request(
            case_id="SYNTHETIC-MIX-LIFT",
            hair_color={
                "current_level": {"value": 3, "knowledge_state": "KNOWN"},
                "target_level": {"value": 8, "knowledge_state": "KNOWN"},
                "target_tone_family": {"value": "ash", "knowledge_state": "KNOWN"},
                "gray_percent": {"value": 10, "knowledge_state": "KNOWN"},
            },
        )
    )
    assert result["engine_state"] == "SUGGESTION_REVIEWABLE"
    assert result["options"][0]["professional_protocol"]["bleach_powder_required"] is True


def test_missing_fields_fail_closed():
    engine = MixingEngine(knowledge=MIN_KNOWLEDGE)
    adapter = HairColorAdapter(engine)
    result = adapter.evaluate(
        _build_adapter_request(
            case_id="SYNTHETIC-MIX-002",
            hair_color={
                "current_level": {"knowledge_state": "NOT_ASKED"},
                "target_level": {"value": 6, "knowledge_state": "KNOWN"},
                "target_tone_family": {"value": "ash", "knowledge_state": "KNOWN"},
                "gray_percent": {"value": 40, "knowledge_state": "KNOWN"},
            },
        )
    )
    assert result["options"] == []
    assert "DATA_GAP" in result["reason_codes"]
