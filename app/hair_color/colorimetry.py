"""Professional hair colorimetry helpers (offline foundation).

Implements standard cosmetology color wheel + underlying pigment tables.
Does not replace brand technical sheets.
"""
from __future__ import annotations

import json
from functools import lru_cache
from pathlib import Path
from typing import Any

_KNOWLEDGE_PATH = (
    Path(__file__).resolve().parents[2]
    / "docs"
    / "homepage"
    / "encyclopedia"
    / "hair-color"
    / "knowledge"
    / "hair_colorimetry_core_v1.json"
)


@lru_cache(maxsize=1)
def load_colorimetry() -> dict[str, Any]:
    with _KNOWLEDGE_PATH.open(encoding="utf-8") as fh:
        data = json.load(fh)
    if not isinstance(data, dict):
        raise ValueError("colorimetry knowledge must be an object")
    return data


def underlying_pigment_for_level(level: int) -> dict[str, str] | None:
    table = load_colorimetry().get("underlying_pigment_by_level") or {}
    item = table.get(str(level))
    return dict(item) if isinstance(item, dict) else None


def neutralize_unwanted(tone: str) -> dict[str, Any] | None:
    key = tone.strip().lower().replace("-", "_")
    aliases = {
        "brassy": "brass",
        "orange_brass": "brass",
        "yellow_brass": "yellow",
        "gold": "yellow_orange",
        "golden": "yellow_orange",
    }
    key = aliases.get(key, key)
    pairs = (load_colorimetry().get("color_wheel") or {}).get("complementary_pairs") or []
    for pair in pairs:
        if isinstance(pair, dict) and str(pair.get("unwanted", "")).lower() == key:
            return dict(pair)
    return None


def predict_exposed_pigment(*, current_level: int, target_level: int) -> dict[str, Any]:
    """If lifting, pigment exposed is that of the target depth stage."""
    if target_level <= current_level:
        return {
            "action": "deposit_or_same_level",
            "lift": 0,
            "exposed_pigment": None,
            "note_fa": "بدون لیفت؛ رنگدانهٔ زیرین لیفت مطرح نیست؛ تمرکز روی رسوب و ته‌رنگ هدف.",
        }
    exposed = underlying_pigment_for_level(target_level)
    return {
        "action": "lift",
        "lift": target_level - current_level,
        "exposed_pigment": exposed,
        "note_fa": (
            f"با لیفت به سطح {target_level} رنگدانهٔ زیرین غالب: "
            f"{(exposed or {}).get('pigment', 'unknown')}؛ خنثی‌سازی پیشنهادی: "
            f"{(exposed or {}).get('neutralize_with', 'unknown')}."
        ),
    }


def developer_for_lift(lift: int, *, gray_percent: int = 0) -> dict[str, Any]:
    vols = load_colorimetry().get("developer_volumes") or {}
    if lift <= 0:
        vol = "10" if gray_percent < 30 else "20"
    elif lift == 1:
        vol = "20"
    elif lift <= 3:
        vol = "30"
    else:
        vol = "40"
    if gray_percent >= 50 and vol == "10":
        vol = "20"
    meta = dict(vols.get(vol) or {})
    meta["selected_volume"] = int(vol)
    return meta


def colorimetry_brief(*, current_level: int, target_level: int, gray_percent: int = 0, unwanted_tone: str | None = None) -> dict[str, Any]:
    pred = predict_exposed_pigment(current_level=current_level, target_level=target_level)
    lift = int(pred.get("lift") or 0)
    dev = developer_for_lift(lift, gray_percent=gray_percent)
    corr = neutralize_unwanted(unwanted_tone) if unwanted_tone else None
    if corr is None and isinstance(pred.get("exposed_pigment"), dict):
        # map neutralize_with token to pair search loosely
        nw = str(pred["exposed_pigment"].get("neutralize_with") or "")
        if "ash" in nw or nw == "blue":
            corr = neutralize_unwanted("orange")
        elif "violet" in nw:
            corr = neutralize_unwanted("yellow")
        elif "green" in nw or "matte" in nw:
            corr = neutralize_unwanted("red")
    return {
        "knowledge_id": "hair_colorimetry_core_v1",
        "prediction": pred,
        "developer": dev,
        "correction": corr,
        "formulation_steps": load_colorimetry().get("formulation_steps_professional"),
        "still_missing": load_colorimetry().get("still_missing_for_master_level"),
    }
