"""Tests for Bijourka mixing candidate engine (fail-closed, catalog-backed)."""
from __future__ import annotations

import pytest

from app.hair_color.adapter import HairColorAdapter
from app.hair_color.mixing_engine import MixingEngine


MIN_KNOWLEDGE = {
    "status": "CANDIDATE",
    "shade_index": [
        {"series": "طبیعی", "code": "5", "code_latin": "5", "name_fa": "قهوه ای روشن", "level": 5},
        {"series": "طبیعی", "code": "6", "code_latin": "6", "name_fa": "بلوند تیره", "level": 6},
        {"series": "خاکستری", "code": "6.1", "code_latin": "6.1", "name_fa": "بلوند خاکستری تیره", "level": 6},
        {"series": "خاکستری", "code": "5.1", "code_latin": "5.1", "name_fa": "قهوه ای خاکستری روشن", "level": 5},
        {"series": "طلایی", "code": "6.5", "code_latin": "6.5", "name_fa": "بلوند طلایی تیره", "level": 6},
        {"series": "عروسکی", "code": "8.56", "code_latin": "8.56", "name_fa": "ضد زردی", "level": 8},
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
        {
            "pattern_id": "P03_counter_orange_brass",
            "intent": "correct_orange",
            "confidence": "LOW",
            "guidance": {"primary_series": ["خاکستری"], "principle": "Counter brass."},
        },
        {
            "pattern_id": "P04_warm_gold_honey",
            "intent": "warm_gold",
            "confidence": "MEDIUM",
            "guidance": {"primary_series": ["طلایی"], "principle": "Gold."},
        },
        {
            "pattern_id": "P05_chocolate_mocha_brown",
            "intent": "brown",
            "confidence": "MEDIUM",
            "guidance": {"primary_series": ["طبیعی"], "principle": "Brown fallback."},
        },
        {
            "pattern_id": "P06_fashion_red_wine_cherry",
            "intent": "red",
            "confidence": "LOW",
            "guidance": {"primary_series": ["طبیعی"], "principle": "Red fallback."},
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
    req = base_request()
    req["case_context"]["hair_color"]["current_level"] = {"knowledge_state": "NOT_ASKED"}
    result = engine(req)
    assert result["reason_codes"] == ["DATA_GAP"]
    assert result["options"] == []


def test_suggestion_uses_catalog_shade_codes(engine):
    result = engine(base_request())
    assert result["engine_state"] == "SUGGESTION_REVIEWABLE"
    assert len(result["options"]) >= 1
    codes = result["options"][0]["suggested_shade_codes"]
    assert codes
    assert "6.1" in codes or "6" in codes
    assert "suggested_shades" in result["options"][0]
    assert result["options"][0]["suggested_shades"][0]["name_fa"]


def test_large_lift_refers_specialist(engine):
    req = base_request(
        current_level={"value": 3, "knowledge_state": "KNOWN"},
        target_level={"value": 8, "knowledge_state": "KNOWN"},
    )
    result = engine(req)
    assert result["options"] == []
    assert "KNOWLEDGE_GAP" in result["reason_codes"]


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
