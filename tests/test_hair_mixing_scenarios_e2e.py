"""Synthetic end-to-end scenarios for Bijourka mixing consultation (stage 9)."""
from __future__ import annotations

import pytest

from app.hair_color.adapter import HairColorAdapter
from app.hair_color.mixing_engine import MixingEngine
from app.hair_color.permission_gate import assert_consult_allowed, resolve_mixing_mode


def _knowledge():
    return {
        "status": "CANDIDATE",
        "shade_index": [
            {"series": "طبیعی", "code": "5", "code_latin": "5", "name_fa": "قهوه ای روشن", "level": 5},
            {"series": "طبیعی", "code": "6", "code_latin": "6", "name_fa": "بلوند تیره", "level": 6},
            {"series": "خاکستری", "code": "6.1", "code_latin": "6.1", "name_fa": "بلوند خاکستری تیره", "level": 6},
            {"series": "طلایی", "code": "6.5", "code_latin": "6.5", "name_fa": "بلوند طلایی تیره", "level": 6},
            {"series": "شکلاتی", "code": "5.53", "code_latin": "5.53", "name_fa": "شکلاتی", "level": 5},
            {"series": "عروسکی", "code": "8.56", "code_latin": "8.56", "name_fa": "ضد زردی", "level": 8},
        ],
        "mixing_patterns": [
            {"pattern_id": "P01_gray_coverage_natural", "confidence": "MEDIUM", "guidance": {"primary_series": ["طبیعی"], "principle": "gray"}},
            {"pattern_id": "P02_cool_ash_result", "confidence": "MEDIUM", "guidance": {"primary_series": ["خاکستری"], "principle": "ash"}},
            {"pattern_id": "P03_counter_orange_brass", "confidence": "LOW", "guidance": {"primary_series": ["خاکستری"], "principle": "brass"}},
            {"pattern_id": "P04_warm_gold_honey", "confidence": "MEDIUM", "guidance": {"primary_series": ["طلایی"], "principle": "gold"}},
            {"pattern_id": "P05_chocolate_mocha_brown", "confidence": "MEDIUM", "guidance": {"primary_series": ["شکلاتی"], "principle": "choco"}},
            {"pattern_id": "P07_anti_yellow_special", "confidence": "LOW", "guidance": {"primary_series": ["عروسکی"], "principle": "anti-yellow"}},
        ],
    }


def _req(hair: dict, case_id: str = "SYNTHETIC-E2E-1") -> dict:
    return {
        "contract_version": "0.2-draft",
        "request_id": "REQ-E2E-1",
        "operation": "EVALUATE_CASE",
        "case_ref": case_id,
        "case_version": 1,
        "target_version": 1,
        "case_context": {"hair_color": hair, "synthetic": True},
        "evidence_context": [{"evidence_ref": "KNOWLEDGE:bijourka_mixing_candidate_v1"}],
        "policy_context": {"chemical_execution_instructions": "PROHIBITED"},
    }


def _known(v):
    return {"value": v, "knowledge_state": "KNOWN"}


@pytest.fixture
def adapter():
    return HairColorAdapter(MixingEngine(knowledge=_knowledge()))


def test_permission_default_allows_synthetic():
    mode = resolve_mixing_mode(env={})
    assert mode == "synthetic_only"
    assert_consult_allowed(case_id="SYNTHETIC-E2E-1", mode=mode)


def test_scenario_gray_coverage_ash(adapter):
    result = adapter.evaluate(
        _req(
            {
                "current_level": _known(5),
                "target_level": _known(6),
                "target_tone_family": _known("ash"),
                "gray_percent": _known(45),
            }
        )
    )
    assert result["engine_state"] == "SUGGESTION_REVIEWABLE"
    assert result["options"]
    codes = " ".join(result["options"][0]["suggested_shade_codes"])
    assert "6" in codes or "6.1" in codes


def test_scenario_brass_correction_prefers_cool(adapter):
    result = adapter.evaluate(
        _req(
            {
                "current_level": _known(6),
                "target_level": _known(6),
                "target_tone_family": _known("ash"),
                "gray_percent": _known(10),
                "visible_undertone": _known("brass"),
            }
        )
    )
    assert result["engine_state"] == "SUGGESTION_REVIEWABLE"
    pids = {o["pattern_id"] for o in result["options"]}
    assert "P03_counter_orange_brass" in pids or "P02_cool_ash_result" in pids


def test_scenario_large_lift_refers(adapter):
    result = adapter.evaluate(
        _req(
            {
                "current_level": _known(3),
                "target_level": _known(8),
                "target_tone_family": _known("gold"),
                "gray_percent": _known(5),
            }
        )
    )
    assert result["options"] == []
    assert "KNOWLEDGE_GAP" in result["reason_codes"]


def test_scenario_missing_gray_data_gap(adapter):
    result = adapter.evaluate(
        _req(
            {
                "current_level": _known(5),
                "target_level": _known(6),
                "target_tone_family": _known("chocolate"),
                "gray_percent": {"knowledge_state": "NOT_ASKED"},
            }
        )
    )
    assert result["options"] == []
    assert "DATA_GAP" in result["reason_codes"]
