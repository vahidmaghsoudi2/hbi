"""Professional hair colorimetry helpers (offline foundation).

Implements standard cosmetology color wheel + underlying pigment tables
+ professional formulation rules (gray coverage Natural share, pipeline).
Does not replace brand technical sheets.
"""
from __future__ import annotations

import json
from functools import lru_cache
from pathlib import Path
from typing import Any

_CORE_PATH = (
    Path(__file__).resolve().parents[2]
    / "docs"
    / "homepage"
    / "encyclopedia"
    / "hair-color"
    / "knowledge"
    / "hair_colorimetry_core_v1.json"
)

_PROF_PATH = (
    Path(__file__).resolve().parents[2]
    / "docs"
    / "homepage"
    / "encyclopedia"
    / "hair-color"
    / "knowledge"
    / "professional_formulation_core_v1.json"
)


@lru_cache(maxsize=1)
def load_colorimetry() -> dict[str, Any]:
    with _CORE_PATH.open(encoding="utf-8") as fh:
        data = json.load(fh)
    if not isinstance(data, dict):
        raise ValueError("colorimetry knowledge must be an object")
    return data


@lru_cache(maxsize=1)
def load_professional() -> dict[str, Any]:
    if not _PROF_PATH.is_file():
        return {}
    with _PROF_PATH.open(encoding="utf-8") as fh:
        data = json.load(fh)
    if not isinstance(data, dict):
        raise ValueError("professional formulation knowledge must be an object")
    return data


def underlying_pigment_for_level(level: int) -> dict[str, str] | None:
    # Prefer professional table if present, else core
    prof = load_professional().get("underlying_pigment_by_level") or {}
    item = prof.get(str(level))
    if isinstance(item, dict):
        return dict(item)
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
        "copper": "orange",
    }
    key = aliases.get(key, key)

    # Prefer professional pairs
    pairs = load_professional().get("complementary_pairs") or []
    for pair in pairs:
        if isinstance(pair, dict) and str(pair.get("unwanted", "")).lower() == key:
            return dict(pair)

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


def natural_share_for_gray(gray_percent: int) -> dict[str, Any]:
    """Conservative industry-consensus Natural share when brand table is absent."""
    gray = max(0, min(100, int(gray_percent)))
    bands = (
        (load_professional().get("gray_coverage") or {})
        .get("natural_ratio_guidance", {})
        .get("fallback_industry_consensus")
        or []
    )
    for band in bands:
        if not isinstance(band, dict):
            continue
        if int(band.get("gray_min", 0)) <= gray <= int(band.get("gray_max", 100)):
            return {
                "gray_percent": gray,
                "natural_share": float(band.get("natural_share", 0.0)),
                "note": band.get("note"),
                "source": "fallback_industry_consensus",
            }
    # safety default
    if gray >= 75:
        share = 0.65
    elif gray >= 50:
        share = 0.50
    elif gray >= 25:
        share = 0.33
    else:
        share = 0.0
    return {
        "gray_percent": gray,
        "natural_share": share,
        "note": "fallback default",
        "source": "fallback_industry_consensus",
    }


def developer_for_lift(lift: int, *, gray_percent: int = 0) -> dict[str, Any]:
    vols = load_professional().get("developer_volumes") or load_colorimetry().get("developer_volumes") or {}
    if lift <= 0:
        vol = "10" if gray_percent < 30 else "20"
    elif lift == 1:
        vol = "20"
    elif lift <= 3:
        vol = "30"
    else:
        vol = "40"
    # Gray coverage prefers 20 vol as standard; do not use 10 when gray is significant
    if gray_percent >= 30 and vol == "10":
        vol = "20"
    if gray_percent >= 75 and lift > 2:
        # hard rule: high gray + high lift is risky → prefer limiting lift message
        pass
    meta = dict(vols.get(vol) or vols.get(str(vol)) or {})
    meta["selected_volume"] = int(vol)
    return meta


def colorimetry_brief(
    *,
    current_level: int,
    target_level: int,
    gray_percent: int = 0,
    unwanted_tone: str | None = None,
) -> dict[str, Any]:
    pred = predict_exposed_pigment(current_level=current_level, target_level=target_level)
    lift = int(pred.get("lift") or 0)
    dev = developer_for_lift(lift, gray_percent=gray_percent)
    nat = natural_share_for_gray(gray_percent)
    corr = neutralize_unwanted(unwanted_tone) if unwanted_tone else None
    if corr is None and isinstance(pred.get("exposed_pigment"), dict):
        nw = str(pred["exposed_pigment"].get("neutralize_with") or "")
        if "ash" in nw or "blue" in nw:
            corr = neutralize_unwanted("orange")
        elif "violet" in nw:
            corr = neutralize_unwanted("yellow")
        elif "green" in nw or "matte" in nw:
            corr = neutralize_unwanted("red")

    darkening = current_level - target_level  # positive when going darker
    filler_required = darkening >= 2

    hard_rules = load_professional().get("hard_rules_for_engine") or []
    pipeline = load_professional().get("formulation_pipeline") or load_colorimetry().get(
        "formulation_steps_professional"
    )

    return {
        "knowledge_id": "professional_formulation_core_v1 + hair_colorimetry_core_v1",
        "prediction": pred,
        "developer": dev,
        "natural_share": nat,
        "correction": corr,
        "filler_required": filler_required,
        "formulation_pipeline": pipeline,
        "hard_rules": hard_rules,
        "still_brand_dependent": load_professional().get("still_brand_dependent")
        or load_colorimetry().get("still_missing_for_master_level"),
    }
