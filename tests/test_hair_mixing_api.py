"""Synthetic mixing consultation path tests (no HTTP stack, no persistence)."""
from __future__ import annotations

import pytest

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


def _is_synthetic_case(case_id: str) -> bool:
    return isinstance(case_id, str) and case_id.startswith("SYNTHETIC-")


def _build_adapter_request(
    *,
    case_id: str,
    case_version: int = 1,
    target_version: int = 1,
    hair_color: dict,
    evidence_ref: str = "KNOWLEDGE:bijourka_mixing_candidate_v1",
    request_id: str = "REQ-SYN-MIX-TEST",
) -> dict:
    """Mirror of API request construction used by hair_mixing router."""
    return {
        "contract_version": "0.2-draft",
        "request_id": request_id,
        "operation": "EVALUATE_CASE",
        "case_ref": case_id,
        "case_version": case_version,
        "target_version": target_version,
        "case_context": {"hair_color": hair_color, "synthetic": True},
        "evidence_context": [{"evidence_ref": evidence_ref}],
        "policy_context": {"chemical_execution_instructions": "PROHIBITED"},
    }


def test_rejects_non_synthetic_case_id():
    assert _is_synthetic_case("SYNTHETIC-MIX-001") is True
    assert _is_synthetic_case("REAL-001") is False
    assert _is_synthetic_case("") is False


def test_synthetic_path_returns_reviewable_or_gap():
    engine = MixingEngine(knowledge=MIN_KNOWLEDGE)
    adapter = HairColorAdapter(engine)
    request = _build_adapter_request(
        case_id="SYNTHETIC-MIX-001",
        hair_color={
            "current_level": {"value": 5, "knowledge_state": "KNOWN"},
            "target_level": {"value": 6, "knowledge_state": "KNOWN"},
            "target_tone_family": {"value": "ash", "knowledge_state": "KNOWN"},
            "gray_percent": {"value": 40, "knowledge_state": "KNOWN"},
        },
    )
    result = adapter.evaluate(request)
    assert result["engine_state"] in {
        "SUGGESTION_REVIEWABLE",
        "NEEDS_MORE_INFORMATION",
        "STOP_OR_REFER_WITH_REASON",
    }
    assert "oxidant_percentage" not in str(result).lower()
    assert "processing_time" not in str(result).lower()
    if result["engine_state"] == "SUGGESTION_REVIEWABLE":
        assert 1 <= len(result["options"]) <= 3
        assert result["options"][0]["suggested_shade_codes"]


def test_missing_fields_fail_closed():
    engine = MixingEngine(knowledge=MIN_KNOWLEDGE)
    adapter = HairColorAdapter(engine)
    request = _build_adapter_request(
        case_id="SYNTHETIC-MIX-002",
        hair_color={
            "current_level": {"knowledge_state": "NOT_ASKED"},
            "target_level": {"value": 6, "knowledge_state": "KNOWN"},
            "target_tone_family": {"value": "ash", "knowledge_state": "KNOWN"},
            "gray_percent": {"value": 40, "knowledge_state": "KNOWN"},
        },
    )
    result = adapter.evaluate(request)
    assert result["options"] == []
    assert "DATA_GAP" in result["reason_codes"]
