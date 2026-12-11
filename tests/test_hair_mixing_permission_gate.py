"""Tests for hair mixing permission gate and audit trail."""
from __future__ import annotations

import pytest

from app.hair_color.permission_gate import (
    assert_consult_allowed,
    build_audit_event,
    resolve_mixing_mode,
)


def test_default_mode_is_synthetic_only():
    assert resolve_mixing_mode(env={}) == "synthetic_only"


def test_unknown_mode_fails_closed_to_off():
    assert resolve_mixing_mode(env={"HBI_HAIR_MIXING_MODE": "weird"}) == "off"


def test_off_blocks_all_consults():
    with pytest.raises(PermissionError, match="HAIR_MIXING_DISABLED"):
        assert_consult_allowed(case_id="SYNTHETIC-1", mode="off")


def test_synthetic_only_blocks_real_case_ids():
    with pytest.raises(PermissionError, match="SYNTHETIC_ONLY"):
        assert_consult_allowed(case_id="CASE-REAL-1", mode="synthetic_only")


def test_synthetic_only_allows_synthetic_case():
    assert_consult_allowed(case_id="SYNTHETIC-MIX-9", mode="synthetic_only")


def test_audit_marks_knowledge_gap():
    event = build_audit_event(
        case_id="SYNTHETIC-1",
        request_id="REQ-1",
        mode="synthetic_only",
        consultation={
            "engine_state": "NEEDS_MORE_INFORMATION",
            "consultation_status": "NEEDS_INFORMATION_OR_TEST",
            "reason_codes": ["KNOWLEDGE_GAP"],
            "options": [],
        },
    )
    assert event.knowledge_gap is True
    assert event.data_gap is False
    assert event.option_count == 0
    assert event.chemical_execution == "PROHIBITED"
    assert event.persistence == "COMPUTED_ONLY"
    d = event.to_dict()
    assert d["audit_id"].startswith("AUD-MIX-")
