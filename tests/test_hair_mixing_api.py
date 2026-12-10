"""Synthetic mixing consultation API tests (no persistence, no chemistry)."""
from __future__ import annotations

from unittest.mock import MagicMock

import pytest
from fastapi import FastAPI
from fastapi.testclient import TestClient

from app.api.routers.hair_mixing import router as hair_mixing_router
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


@pytest.fixture
def client(monkeypatch):
    # Inject knowledge so tests do not depend on repo file layout
    monkeypatch.setattr(
        "app.api.routers.hair_mixing.MixingEngine",
        lambda: MixingEngine(knowledge=MIN_KNOWLEDGE),
    )

    app = FastAPI()
    app.include_router(hair_mixing_router, prefix="/api/v1/hair")

    # Bypass auth dependency
    from app.api.routers import hair_mixing as mod

    app.dependency_overrides[mod.require_any_role(ROLE_REVIEWER_QA := "x", "y", "z")] = lambda: None
    # require_any_role returns a dependency factory; override by patching the endpoint deps more simply:
    # Call endpoint logic via TestClient with overridden Depends is awkward; use direct adapter path tests
    # and a thin HTTP test with dependency_overrides on the actual Depends object used in the route.

    # Simpler approach: override all dependencies that match require_any_role by clearing security
    async def _allow():
        return {"role": "admin"}

    # Find the dependency in the route
    route = [r for r in app.routes if getattr(r, "path", "").endswith("/mixing/consult")][0]
    for dep in route.dependant.dependencies:
        app.dependency_overrides[dep.call] = _allow

    return TestClient(app)


def test_rejects_non_synthetic_case(client):
    res = client.post(
        "/api/v1/hair/mixing/consult",
        json={
            "case_id": "REAL-001",
            "case_version": 1,
            "target_version": 1,
            "hair_color": {
                "current_level": {"value": 5, "knowledge_state": "KNOWN"},
                "target_level": {"value": 6, "knowledge_state": "KNOWN"},
                "target_tone_family": {"value": "ash", "knowledge_state": "KNOWN"},
                "gray_percent": {"value": 40, "knowledge_state": "KNOWN"},
            },
        },
    )
    assert res.status_code == 422


def test_synthetic_consult_returns_options_or_gap(client):
    res = client.post(
        "/api/v1/hair/mixing/consult",
        json={
            "case_id": "SYNTHETIC-MIX-001",
            "case_version": 1,
            "target_version": 1,
            "hair_color": {
                "current_level": {"value": 5, "knowledge_state": "KNOWN"},
                "target_level": {"value": 6, "knowledge_state": "KNOWN"},
                "target_tone_family": {"value": "ash", "knowledge_state": "KNOWN"},
                "gray_percent": {"value": 40, "knowledge_state": "KNOWN"},
            },
        },
    )
    assert res.status_code == 200, res.text
    body = res.json()
    assert body["persistence"] == "COMPUTED_ONLY"
    assert body["chemical_execution"] == "PROHIBITED"
    assert body["synthetic"] is True
    assert "consultation" in body
    assert body["consultation"]["engine_state"] in {
        "SUGGESTION_REVIEWABLE",
        "NEEDS_MORE_INFORMATION",
        "STOP_OR_REFER_WITH_REASON",
    }
