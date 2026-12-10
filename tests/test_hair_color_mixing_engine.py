"""Tests for Bijourka mixing candidate engine (fail-closed, no chemistry)."""
from __future__ import annotations

import pytest

from app.hair_color.adapter import HairColorAdapter, AdapterContractError
from app.hair_color.mixing_engine import MixingEngine


MIN_KNOWLEDGE = {
    "status": "CANDIDATE",
    "mixing_patterns": [
        {
            "pattern_id": "P01_gray_coverage_natural",
            "intent": "gray_coverage",
            "confidence": "MEDIUM",
            "guidance": {
                "primary_series": ["طبیعی"],
                "principle": "Natural base for gray coverage.",
            },
        },
        {
            "pattern_id": "P02_cool_ash_result",
            "intent": "cool_ash",
            "confidence": "MEDIUM",
            "guidance": {
                "primary_series": ["خاکستری"],
                "principle": "Ash cool direction.",
            },
        },
        {
            "pattern_id": "P03_counter_orange_brass",
            "intent": "correct_orange",
            "confidence": "LOW",
            "guidance": {
                "primary_series": ["خاکستری", "دودی"],
                "principle": "Counter brass with ash/smoky.",
            },
        },
        {
            "pattern_id": "P04_warm_gold_honey",
            "intent": "warm_gold",
            "confidence": "MEDIUM",
            "guidance": {"primary_series": ["طلایی"], "principle": "Gold warm."},
        },
        {
            "pattern_id": "P05_chocolate_mocha_brown",
            "intent": "brown",
            "confidence": "MEDIUM",
            "guidance": {"primary_series": ["شکلاتی"], "principle": "Chocolate brown."},
        },
        {
            "pattern_id": "P06_fashion_red_wine_cherry",
            "intent": "red",
            "confidence": "LOW",
            "guidance": {"primary_series": ["قرمز"], "principle": "Fashion red."},
        },
        {
            "pattern_id": "P07_anti_yellow_special",
            "intent": "anti_yellow",
            "confidence": "LOW",
            "guidance": {"primary_series": ["عروسکی"], "principle": "Anti yellow."},
        },
    ],
    "knowledge_gaps": [{"gap_id": "G01", "topic": "ratios"}],
}


def base_request(**case_overrides):
    hair = {
        "current_level": {"value": 5, "knowledge_state": "KNOWN"},
        "target_level": {"value": 6, "knowledge_state": "KNOWN"},
        "target_tone_family": {"value": "ash", "knowledge_state": "KNOWN"},
        "gray_percent": {"value": 40, "knowledge_state": "KNOWN"},
    }
    hair.update(case_overrides)
    return {
        "contract_version": "0.2-draft",
        "request_id": "REQ-MIX-001",
        "operation": "EVALUATE_CASE",
        "case_ref": "CASE-MIX-001",
        "case_version": 1,
        "target_version": 1,
        "case_context": {"hair_color": hair},
        "evidence_context": [{"evidence_ref": "KNOWLEDGE:bijourka_mixing_candidate_v1"}],
        "policy_context": {"chemical_execution_instructions": "PROHIBITED"},
    }


@pytest.fixture
def engine():
    return MixingEngine(knowledge=MIN_KNOWLEDGE)


def test_data_gap_when_required_fields_missing(engine):
    req = base_request(
        current_level={"value": None, "knowledge_state": "NOT_ASKED"},
    )
    # replace with not asked properly
    req["case_context"]["hair_color"]["current_level"] = {"knowledge_state": "NOT_ASKED"}
    result = engine(req)
    assert result["reason_codes"] == ["DATA_GAP"]
    assert result["options"] == []
    assert result["engine_state"] == "NEEDS_MORE_INFORMATION"


def test_suggestion_for_ash_with_gray(engine):
    result = engine(base_request())
    assert result["engine_state"] == "SUGGESTION_REVIEWABLE"
    assert result["consultation_status"] == "SYSTEM_REASONED_SUGGESTION"
    assert len(result["options"]) >= 1
    assert result["options"][0]["pattern_id"] in {
        "P01_gray_coverage_natural",
        "P02_cool_ash_result",
    }
    assert "suggested_shade_codes" in result["options"][0]
    assert "oxidant_percentage" not in str(result)


def test_large_lift_refers_specialist(engine):
    req = base_request(
        current_level={"value": 3, "knowledge_state": "KNOWN"},
        target_level={"value": 8, "knowledge_state": "KNOWN"},
    )
    result = engine(req)
    assert result["options"] == []
    assert "KNOWLEDGE_GAP" in result["reason_codes"]
    assert result["consultation_status"] == "NEEDS_IN_PERSON_OR_SPECIALIST_REVIEW"


def test_adapter_accepts_engine_success(engine):
    adapter = HairColorAdapter(engine)
    result = adapter.evaluate(base_request())
    assert result["engine_state"] == "SUGGESTION_REVIEWABLE"
    assert len(result["options"]) >= 1


def test_adapter_accepts_engine_data_gap(engine):
    adapter = HairColorAdapter(engine)
    req = base_request()
    req["case_context"]["hair_color"]["gray_percent"] = {"knowledge_state": "NOT_ASKED"}
    result = adapter.evaluate(req)
    assert result["options"] == []
    assert result["reason_codes"] == ["DATA_GAP"]


def test_missing_evidence_blocks_options(engine):
    req = base_request()
    req["evidence_context"] = []
    result = engine(req)
    assert result["options"] == []
    assert "DATA_GAP" in result["reason_codes"]
