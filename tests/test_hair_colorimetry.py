"""Tests for colorimetry foundation knowledge."""
from __future__ import annotations

from app.hair_color.colorimetry import (
    colorimetry_brief,
    neutralize_unwanted,
    predict_exposed_pigment,
    underlying_pigment_for_level,
)


def test_level_6_exposes_orange():
    p = underlying_pigment_for_level(6)
    assert p is not None
    assert p["pigment"] == "orange"
    assert "blue" in p["neutralize_with"] or "ash" in p["neutralize_with"]


def test_orange_cancels_with_blue_ash():
    n = neutralize_unwanted("orange")
    assert n is not None
    assert n["cancels_with"] == "blue"
    assert "خاکستری" in n["bijourka_series_hint"]


def test_lift_prediction_note():
    pred = predict_exposed_pigment(current_level=5, target_level=7)
    assert pred["lift"] == 2
    assert pred["exposed_pigment"]["pigment"] in {"yellow_orange", "orange"}


def test_brief_includes_developer():
    b = colorimetry_brief(current_level=5, target_level=6, gray_percent=40)
    assert b["developer"]["selected_volume"] in {10, 20, 30, 40}
    assert b["knowledge_id"] == "hair_colorimetry_core_v1"
