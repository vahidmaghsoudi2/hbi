"""Core Bijourka mixing consultation engine (candidate, fail-closed).

Uses bijourka_mixing_candidate_knowledge_v1. Does not emit chemical
execution instructions, oxidant percentages, or processing times.
Designed to be injected into HairColorAdapter.
"""
from __future__ import annotations

from copy import deepcopy
from typing import Any, Mapping

from app.hair_color.knowledge_loader import load_knowledge

TONE_TO_PATTERNS: dict[str, list[str]] = {
    "natural": ["P01_gray_coverage_natural"],
    "ash": ["P02_cool_ash_result"],
    "smoky": ["P02_cool_ash_result"],
    "olive": ["P03_counter_orange_brass"],
    "gold": ["P04_warm_gold_honey"],
    "honey": ["P04_warm_gold_honey"],
    "beige": ["P04_warm_gold_honey"],
    "mocha": ["P05_chocolate_mocha_brown"],
    "chocolate": ["P05_chocolate_mocha_brown"],
    "hazelnut": ["P05_chocolate_mocha_brown"],
    "cappuccino": ["P05_chocolate_mocha_brown"],
    "biscuit": ["P05_chocolate_mocha_brown"],
    "cherry": ["P06_fashion_red_wine_cherry"],
    "wine": ["P06_fashion_red_wine_cherry"],
    "red": ["P06_fashion_red_wine_cherry"],
    "special": ["P07_anti_yellow_special"],
}

UNDERTONE_TO_PATTERN: dict[str, str] = {
    "orange": "P03_counter_orange_brass",
    "brass": "P03_counter_orange_brass",
    "yellow": "P07_anti_yellow_special",
    "red": "P03_counter_orange_brass",
}

# Map tone family -> preferred series names (as in catalog)
TONE_TO_SERIES: dict[str, list[str]] = {
    "natural": ["طبیعی"],
    "ash": ["خاکستری"],
    "smoky": ["دودی"],
    "olive": ["زیتونی"],
    "gold": ["طلایی"],
    "honey": ["عسلی"],
    "beige": ["بژ"],
    "mocha": ["نسکافه ای"],
    "chocolate": ["شکلاتی"],
    "hazelnut": ["فندقی"],
    "cappuccino": ["کاپوچینو"],
    "biscuit": ["بیسکویتی"],
    "cherry": ["آلبالویی"],
    "wine": ["شرابی"],
    "red": ["قرمز"],
    "special": ["عروسکی"],
}


def _ctx(case_context: Mapping[str, Any]) -> dict[str, Any]:
    """Flatten consultation fields from case_context."""
    hair = case_context.get("hair_color") if isinstance(case_context.get("hair_color"), Mapping) else {}
    if not isinstance(hair, Mapping):
        hair = {}
    # Allow both nested hair_color.* and top-level keys
    src = {**dict(case_context), **dict(hair)}

    def val(key: str) -> Any:
        item = src.get(key)
        if isinstance(item, Mapping) and "value" in item:
            return item.get("value")
        return item

    def state(key: str) -> str:
        item = src.get(key)
        if isinstance(item, Mapping) and isinstance(item.get("knowledge_state"), str):
            return item["knowledge_state"]
        if key not in src or src.get(key) is None:
            return "NOT_ASKED"
        return "KNOWN"

    return {
        "current_level": val("current_level"),
        "target_level": val("target_level"),
        "target_tone_family": val("target_tone_family"),
        "gray_percent": val("gray_percent"),
        "visible_undertone": val("visible_undertone"),
        "prior_color_history": val("prior_color_history"),
        "states": {
            "current_level": state("current_level"),
            "target_level": state("target_level"),
            "target_tone_family": state("target_tone_family"),
            "gray_percent": state("gray_percent"),
        },
    }


def _is_unknown(value: Any, state: str) -> bool:
    if state in {"UNKNOWN", "NOT_ASKED", "MISSING"}:
        return True
    if value is None:
        return True
    if isinstance(value, str) and value.strip().upper() in {"", "UNKNOWN", "NOT_ASKED", "MISSING"}:
        return True
    return False


def _as_int_level(value: Any) -> int | None:
    if isinstance(value, bool):
        return None
    if isinstance(value, int) and 1 <= value <= 10:
        return value
    if isinstance(value, str) and value.strip().isdigit():
        n = int(value.strip())
        if 1 <= n <= 10:
            return n
    return None


def _as_gray(value: Any) -> int | None:
    if isinstance(value, bool):
        return None
    if isinstance(value, (int, float)) and 0 <= float(value) <= 100:
        return int(value)
    if isinstance(value, str) and value.strip().isdigit():
        n = int(value.strip())
        if 0 <= n <= 100:
            return n
    return None


def _normalize_tone(value: Any) -> str | None:
    if not isinstance(value, str):
        return None
    t = value.strip().lower()
    aliases = {
        "natural": "natural",
        "خنثی": "natural",
        "طبیعی": "natural",
        "ash": "ash",
        "خاکستری": "ash",
        "smoky": "smoky",
        "دودی": "smoky",
        "olive": "olive",
        "زیتونی": "olive",
        "gold": "gold",
        "طلایی": "gold",
        "honey": "honey",
        "عسلی": "honey",
        "beige": "beige",
        "بژ": "beige",
        "mocha": "mocha",
        "nescafe": "mocha",
        "نسکافه ای": "mocha",
        "chocolate": "chocolate",
        "شکلاتی": "chocolate",
        "hazelnut": "hazelnut",
        "فندقی": "hazelnut",
        "cappuccino": "cappuccino",
        "کاپوچینو": "cappuccino",
        "biscuit": "biscuit",
        "بیسکویتی": "biscuit",
        "cherry": "cherry",
        "آلبالویی": "cherry",
        "wine": "wine",
        "شرابی": "wine",
        "red": "red",
        "قرمز": "red",
        "special": "special",
        "عروسکی": "special",
    }
    return aliases.get(t, t if t in TONE_TO_SERIES else None)


def _shade_codes_for_level(knowledge: dict[str, Any], series_names: list[str], level: int) -> list[str]:
    """Pick catalog-like codes from series_roles keys + level heuristics."""
    # Codes are not fully listed in knowledge JSON series_roles; use conventional codes.
    codes: list[str] = []
    level_s = str(level)
    for series in series_names:
        if series == "طبیعی":
            codes.append(level_s)
        elif series == "طبیعی اکسترا":
            # +05..+09 approximate band
            if 5 <= level <= 9:
                codes.append(f"+0{level}")
        elif series == "خاکستری":
            codes.append(f"{level}.1" if level != 1 else "1.1")
        elif series == "دودی":
            if level >= 6:
                codes.append(f"{level}.2")
        elif series == "زیتونی":
            if level >= 5:
                codes.append(f"{level}.3")
        elif series == "طلایی":
            if level >= 5:
                codes.append(f"{level}.5")
        elif series == "بژ":
            if level >= 7:
                codes.append(f"{level}.31")
        elif series == "نسکافه ای":
            if 6 <= level <= 9:
                codes.append(f"{level}.7")
        elif series == "آلبالویی":
            if 5 <= level <= 7:
                codes.append(f"{level}.6")
        elif series == "شکلاتی":
            if 5 <= level <= 8:
                codes.append(f"{level}.53")
        elif series == "عسلی":
            if 6 <= level <= 8:
                codes.append(f"{level}.54")
        elif series == "فندقی":
            if 5 <= level <= 8:
                codes.append(f"{level}.65")
        elif series == "شرابی":
            if 4 <= level <= 7:
                codes.append(f"{level}.20")
        elif series == "قرمز":
            codes.append("RE.7" if level >= 7 else f"{level}.62")
        elif series == "عروسکی":
            if level >= 8:
                codes.append("8.56")
        elif series == "بیسکویتی":
            if level in {6, 8}:
                codes.append(f"{level}.73")
        elif series == "کاپوچینو":
            if level in {6, 8}:
                codes.append(f"{level}.75")
    # de-dupe preserve order
    seen: set[str] = set()
    out: list[str] = []
    for c in codes:
        if c not in seen:
            seen.add(c)
            out.append(c)
    return out[:4]


def _blocked(
    request: Mapping[str, Any],
    *,
    engine_state: str,
    consultation_status: str,
    reason_codes: list[str],
    summary: str,
    missing: list[Any],
    limitations: list[str],
    next_step: dict[str, Any],
    evidence_refs: list[str],
) -> dict[str, Any]:
    return {
        "request_id": request["request_id"],
        "case_ref": request["case_ref"],
        "evaluated_case_version": request["case_version"],
        "evaluated_target_version": request["target_version"],
        "engine_state": engine_state,
        "consultation_status": consultation_status,
        "reason_codes": reason_codes,
        "summary": summary,
        "options": [],
        "missing_information": missing,
        "evidence_refs": evidence_refs,
        "limitations": limitations,
        "next_step": next_step,
    }


class MixingEngine:
    """Deterministic candidate mixing engine for Bijourka consultation."""

    def __init__(self, knowledge: dict[str, Any] | None = None) -> None:
        self._knowledge = knowledge if knowledge is not None else load_knowledge()
        if self._knowledge.get("status") not in {None, "CANDIDATE"}:
            # Still allow load; production gate is external
            pass
        self._patterns = {
            p["pattern_id"]: p for p in self._knowledge.get("mixing_patterns", []) if isinstance(p, dict)
        }

    def __call__(self, request: dict[str, Any]) -> dict[str, Any]:
        return self.evaluate(request)

    def evaluate(self, request: Mapping[str, Any]) -> dict[str, Any]:
        evidence_refs = [
            item["evidence_ref"]
            for item in request.get("evidence_context", [])
            if isinstance(item, Mapping) and isinstance(item.get("evidence_ref"), str) and item["evidence_ref"].strip()
        ]
        # Candidate knowledge is not manufacturer evidence; use supplied refs only when present.
        # For synthetic consultation without product evidence, attach catalog knowledge ref label.
        catalog_ref = "KNOWLEDGE:bijourka_mixing_candidate_v1"
        if not evidence_refs:
            # Adapter requires evidence_refs when options non-empty; orchestrator should supply.
            # We still need a ref for successful options — require caller to pass one, else DATA_GAP.
            pass

        case_context = request.get("case_context") or {}
        if not isinstance(case_context, Mapping):
            case_context = {}
        fields = _ctx(case_context)
        states = fields["states"]

        missing: list[dict[str, str]] = []
        for key in ("current_level", "target_level", "target_tone_family", "gray_percent"):
            if _is_unknown(fields[key], states[key]):
                missing.append({"field": key})

        if missing:
            return _blocked(
                request,
                engine_state="NEEDS_MORE_INFORMATION",
                consultation_status="NEEDS_INFORMATION_OR_TEST",
                reason_codes=["DATA_GAP"],
                summary="اطلاعات کافی برای مشاوره ترکیب رنگ موجود نیست. سطح فعلی، سطح هدف، خانواده ته‌رنگ و درصد سفید لازم است.",
                missing=missing,
                limitations=["بدون داده کامل پیشنهاد اجرایی صادر نمی‌شود."],
                next_step={
                    "action": "ASK_REQUIRED_FIELDS",
                    "message_fa": "سطح فعلی مو، سطح هدف، نوع ته‌رنگ هدف و درصد موهای سفید را مشخص کنید.",
                },
                evidence_refs=evidence_refs[:1] if evidence_refs else [],
            )

        current_level = _as_int_level(fields["current_level"])
        target_level = _as_int_level(fields["target_level"])
        gray = _as_gray(fields["gray_percent"])
        tone = _normalize_tone(fields["target_tone_family"])
        undertone = fields["visible_undertone"]
        if isinstance(undertone, str):
            undertone = undertone.strip().lower()
        else:
            undertone = None

        if current_level is None or target_level is None or gray is None or tone is None:
            return _blocked(
                request,
                engine_state="NEEDS_MORE_INFORMATION",
                consultation_status="NEEDS_INFORMATION_OR_TEST",
                reason_codes=["DATA_GAP"],
                summary="مقادیر ورودی نامعتبر یا خارج از دامنه هستند.",
                missing=[{"field": "input_validation"}],
                limitations=["سطح باید ۱–۱۰ و درصد سفید ۰–۱۰۰ باشد."],
                next_step={"action": "CORRECT_INPUT", "message_fa": "مقادیر سطح و درصد سفید را اصلاح کنید."},
                evidence_refs=evidence_refs[:1] if evidence_refs else [],
            )

        # Large lift without supporting knowledge → knowledge gap / refer
        if target_level - current_level >= 4:
            return _blocked(
                request,
                engine_state="STOP_OR_REFER_WITH_REASON",
                consultation_status="NEEDS_IN_PERSON_OR_SPECIALIST_REVIEW",
                reason_codes=["KNOWLEDGE_GAP"],
                summary="اختلاف سطح هدف و فعلی زیاد است؛ بدون پروتکل روشن‌سازی معتبر پیشنهاد اجرایی داده نمی‌شود.",
                missing=[],
                limitations=["حداکثر لیفت قابل‌اتکا در دانش کاندیدا تعریف نشده است (G02)."],
                next_step={"action": "REFER_SPECIALIST", "message_fa": "برای روشن‌سازی چندسطحی به ارزیابی تخصصی نیاز است."},
                evidence_refs=evidence_refs[:1] if evidence_refs else [],
            )

        pattern_ids: list[str] = []
        if gray >= 30 and tone in {"natural", "ash", "smoky", "beige", "mocha", "chocolate", "hazelnut"}:
            pattern_ids.append("P01_gray_coverage_natural")
        if undertone in UNDERTONE_TO_PATTERN:
            pattern_ids.append(UNDERTONE_TO_PATTERN[undertone])
        pattern_ids.extend(TONE_TO_PATTERNS.get(tone, []))
        # unique preserve order
        seen: set[str] = set()
        ordered: list[str] = []
        for pid in pattern_ids:
            if pid not in seen and pid in self._patterns:
                seen.add(pid)
                ordered.append(pid)

        if not ordered:
            return _blocked(
                request,
                engine_state="NEEDS_MORE_INFORMATION",
                consultation_status="NEEDS_INFORMATION_OR_TEST",
                reason_codes=["KNOWLEDGE_GAP"],
                summary="برای این ترکیب هدف، الگوی معتبری در دانش کاندیدا یافت نشد.",
                missing=[],
                limitations=["سناریو خارج از الگوهای P01–P07 است."],
                next_step={"action": "REFINE_TARGET", "message_fa": "ته‌رنگ هدف را دقیق‌تر مشخص کنید یا به متخصص ارجاع دهید."},
                evidence_refs=evidence_refs[:1] if evidence_refs else [],
            )

        # Successful path requires at least one evidence_ref for Adapter contract
        if not evidence_refs:
            return _blocked(
                request,
                engine_state="NEEDS_MORE_INFORMATION",
                consultation_status="NEEDS_INFORMATION_OR_TEST",
                reason_codes=["DATA_GAP"],
                summary="مرجع شواهد برای پیشنهاد موجود نیست؛ Orchestrator باید evidence_context را تأمین کند.",
                missing=[{"field": "evidence_context"}],
                limitations=["Adapter بدون evidence_ref گزینه منتشر نمی‌کند."],
                next_step={"action": "SUPPLY_EVIDENCE_REF", "message_fa": "ارجاع دانش/شواهد را به درخواست اضافه کنید."},
                evidence_refs=[],
            )

        options: list[dict[str, Any]] = []
        for i, pid in enumerate(ordered[:3]):
            pattern = self._patterns[pid]
            guidance = pattern.get("guidance") or {}
            primary_series = list(guidance.get("primary_series") or TONE_TO_SERIES.get(tone, ["طبیعی"]))
            if gray >= 30 and "طبیعی" not in primary_series and pid == "P01_gray_coverage_natural":
                primary_series = ["طبیعی"] + primary_series
            if gray >= 30 and "طبیعی" not in primary_series:
                primary_series = primary_series + ["طبیعی"]

            shade_codes = _shade_codes_for_level(self._knowledge, primary_series, target_level)
            conf = str(pattern.get("confidence") or "MEDIUM")
            options.append(
                {
                    "option_key": f"OPT-{i+1}-{pid}",
                    "pattern_id": pid,
                    "primary_series": primary_series[:3],
                    "suggested_shade_codes": shade_codes,
                    "tone_direction": tone,
                    "confidence": conf,
                    "rationale": str(guidance.get("principle") or pattern.get("intent") or pid),
                    "conditions": ["strand_test_recommended"]
                    if conf.startswith("LOW") or pid in {"P03_counter_orange_brass", "P06_fashion_red_wine_cherry"}
                    else [],
                }
            )

        limitations = [
            "دانش کاندیداست؛ نسبت ترکیب و اکسیدان تعریف نشده است.",
            "پیشنهاد جهت‌دار است و جایگزین تشخیص حضوری متخصص نیست.",
        ]
        for gap in self._knowledge.get("knowledge_gaps", [])[:3]:
            if isinstance(gap, Mapping) and gap.get("gap_id"):
                limitations.append(f"GAP {gap['gap_id']}: {gap.get('topic', '')}")

        summary = (
            f"پیشنهاد کاندیدای ترکیب بیجورکا برای هدف سطح {target_level} و ته‌رنگ {tone} "
            f"(سفید تقریبی {gray}٪). تعداد گزینه: {len(options)}."
        )

        return {
            "request_id": request["request_id"],
            "case_ref": request["case_ref"],
            "evaluated_case_version": request["case_version"],
            "evaluated_target_version": request["target_version"],
            "engine_state": "SUGGESTION_REVIEWABLE",
            "consultation_status": "SYSTEM_REASONED_SUGGESTION",
            "reason_codes": [],
            "summary": summary,
            "options": options,
            "missing_information": [],
            "evidence_refs": [evidence_refs[0]],
            "limitations": limitations,
            "next_step": {"action": "REVIEW_OPTIONS", "message_fa": "گزینه‌ها را بررسی کنید؛ قبل از اجرا strand test توصیه می‌شود."},
        }
