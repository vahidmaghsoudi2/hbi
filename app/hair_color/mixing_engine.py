"""Core Bijourka mixing consultation engine (candidate, fail-closed).

Uses bijourka_mixing_candidate_knowledge_v1 including full 88-shade index.
Does not emit chemical execution instructions.
"""
from __future__ import annotations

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
    hair = case_context.get("hair_color") if isinstance(case_context.get("hair_color"), Mapping) else {}
    if not isinstance(hair, Mapping):
        hair = {}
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
        "natural": "natural", "خنثی": "natural", "طبیعی": "natural",
        "ash": "ash", "خاکستری": "ash",
        "smoky": "smoky", "دودی": "smoky",
        "olive": "olive", "زیتونی": "olive",
        "gold": "gold", "طلایی": "gold",
        "honey": "honey", "عسلی": "honey",
        "beige": "beige", "بژ": "beige",
        "mocha": "mocha", "nescafe": "mocha", "نسکافه ای": "mocha",
        "chocolate": "chocolate", "شکلاتی": "chocolate",
        "hazelnut": "hazelnut", "فندقی": "hazelnut",
        "cappuccino": "cappuccino", "کاپوچینو": "cappuccino",
        "biscuit": "biscuit", "بیسکویتی": "biscuit",
        "cherry": "cherry", "آلبالویی": "cherry",
        "wine": "wine", "شرابی": "wine",
        "red": "red", "قرمز": "red",
        "special": "special", "عروسکی": "special",
    }
    return aliases.get(t, t if t in TONE_TO_SERIES else None)


def _pick_shades(shade_index: list[dict[str, Any]], series_names: list[str], target_level: int) -> list[dict[str, Any]]:
    picked: list[dict[str, Any]] = []
    for series in series_names:
        candidates = [s for s in shade_index if s.get("series") == series]
        if not candidates:
            continue
        with_level = [s for s in candidates if isinstance(s.get("level"), int)]
        if with_level:
            with_level.sort(key=lambda s: (abs(int(s["level"]) - target_level), int(s["level"])))
            best_level = int(with_level[0]["level"])
            for s in with_level:
                if int(s["level"]) == best_level:
                    picked.append(s)
                if len(picked) >= 6:
                    break
        else:
            for s in candidates[:2]:
                picked.append(s)
        if len(picked) >= 6:
            break
    seen: set[str] = set()
    out: list[dict[str, Any]] = []
    for s in picked:
        key = str(s.get("code_latin") or s.get("code"))
        if key not in seen:
            seen.add(key)
            out.append(s)
    return out[:5]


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
    def __init__(self, knowledge: dict[str, Any] | None = None) -> None:
        self._knowledge = knowledge if knowledge is not None else load_knowledge()
        self._patterns = {
            p["pattern_id"]: p
            for p in self._knowledge.get("mixing_patterns", [])
            if isinstance(p, dict) and "pattern_id" in p
        }
        raw_index = self._knowledge.get("shade_index") or []
        self._shade_index = [s for s in raw_index if isinstance(s, dict)]

    def __call__(self, request: dict[str, Any]) -> dict[str, Any]:
        return self.evaluate(request)

    def evaluate(self, request: Mapping[str, Any]) -> dict[str, Any]:
        evidence_refs = [
            item["evidence_ref"]
            for item in request.get("evidence_context", [])
            if isinstance(item, Mapping)
            and isinstance(item.get("evidence_ref"), str)
            and item["evidence_ref"].strip()
        ]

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
                summary="اطلاعات کافی برای مشاوره ترکیب رنگ موجود نیست.",
                missing=missing,
                limitations=["بدون سطح فعلی/هدف، ته‌رنگ هدف و درصد سفید پیشنهاد نمی‌شود."],
                next_step={
                    "action": "ASK_REQUIRED_FIELDS",
                    "message_fa": "سطح فعلی، سطح هدف، ته‌رنگ هدف و درصد سفید را وارد کنید.",
                },
                evidence_refs=evidence_refs[:1] if evidence_refs else [],
            )

        current_level = _as_int_level(fields["current_level"])
        target_level = _as_int_level(fields["target_level"])
        gray = _as_gray(fields["gray_percent"])
        tone = _normalize_tone(fields["target_tone_family"])
        undertone = fields["visible_undertone"]
        undertone = undertone.strip().lower() if isinstance(undertone, str) else None

        if current_level is None or target_level is None or gray is None or tone is None:
            return _blocked(
                request,
                engine_state="NEEDS_MORE_INFORMATION",
                consultation_status="NEEDS_INFORMATION_OR_TEST",
                reason_codes=["DATA_GAP"],
                summary="مقادیر ورودی نامعتبر هستند.",
                missing=[{"field": "input_validation"}],
                limitations=["سطح ۱–۱۰ و درصد سفید ۰–۱۰۰ الزامی است."],
                next_step={"action": "CORRECT_INPUT", "message_fa": "مقادیر را اصلاح کنید."},
                evidence_refs=evidence_refs[:1] if evidence_refs else [],
            )

        if target_level - current_level >= 4:
            return _blocked(
                request,
                engine_state="STOP_OR_REFER_WITH_REASON",
                consultation_status="NEEDS_IN_PERSON_OR_SPECIALIST_REVIEW",
                reason_codes=["KNOWLEDGE_GAP"],
                summary="اختلاف سطح زیاد است؛ بدون پروتکل روشن‌سازی معتبر پیشنهاد اجرایی داده نمی‌شود.",
                missing=[],
                limitations=["سقف لیفت در دانش کاندیدا تعریف نشده (G02)."],
                next_step={"action": "REFER_SPECIALIST", "message_fa": "ارزیابی تخصصی لازم است."},
                evidence_refs=evidence_refs[:1] if evidence_refs else [],
            )

        if not self._shade_index:
            return _blocked(
                request,
                engine_state="NEEDS_MORE_INFORMATION",
                consultation_status="NEEDS_INFORMATION_OR_TEST",
                reason_codes=["KNOWLEDGE_GAP"],
                summary="ایندکس رنگ کاتالوگ در دانش بارگذاری نشده است.",
                missing=[],
                limitations=["shade_index خالی است."],
                next_step={"action": "FIX_KNOWLEDGE", "message_fa": "فایل دانش را بررسی کنید."},
                evidence_refs=evidence_refs[:1] if evidence_refs else [],
            )

        pattern_ids: list[str] = []
        if gray >= 30 and tone in {
            "natural", "ash", "smoky", "beige", "mocha", "chocolate", "hazelnut", "cappuccino", "biscuit"
        }:
            pattern_ids.append("P01_gray_coverage_natural")
        if undertone in UNDERTONE_TO_PATTERN:
            pattern_ids.append(UNDERTONE_TO_PATTERN[undertone])
        pattern_ids.extend(TONE_TO_PATTERNS.get(tone, []))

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
                summary="برای این هدف الگوی معتبری در دانش کاندیدا نیست.",
                missing=[],
                limitations=["سناریو خارج از الگوهای تعریف‌شده است."],
                next_step={"action": "REFINE_TARGET", "message_fa": "ته‌رنگ هدف را دقیق‌تر کنید."},
                evidence_refs=evidence_refs[:1] if evidence_refs else [],
            )

        if not evidence_refs:
            return _blocked(
                request,
                engine_state="NEEDS_MORE_INFORMATION",
                consultation_status="NEEDS_INFORMATION_OR_TEST",
                reason_codes=["DATA_GAP"],
                summary="evidence_context خالی است؛ بدون مرجع شواهد گزینه منتشر نمی‌شود.",
                missing=[{"field": "evidence_context"}],
                limitations=["الزام قرارداد Adapter."],
                next_step={"action": "SUPPLY_EVIDENCE_REF", "message_fa": "ارجاع دانش را اضافه کنید."},
                evidence_refs=[],
            )

        options: list[dict[str, Any]] = []
        for i, pid in enumerate(ordered[:3]):
            pattern = self._patterns[pid]
            guidance = pattern.get("guidance") or {}
            primary_series = list(guidance.get("primary_series") or TONE_TO_SERIES.get(tone, ["طبیعی"]))
            if gray >= 30 and "طبیعی" not in primary_series:
                primary_series = ["طبیعی"] + primary_series

            shades = _pick_shades(self._shade_index, primary_series, target_level)
            if not shades:
                continue
            conf = str(pattern.get("confidence") or "MEDIUM")
            options.append(
                {
                    "option_key": f"OPT-{i + 1}-{pid}",
                    "pattern_id": pid,
                    "primary_series": primary_series[:4],
                    "suggested_shade_codes": [s.get("code_latin") or s.get("code") for s in shades],
                    "suggested_shades": [
                        {
                            "code": s.get("code_latin") or s.get("code"),
                            "name_fa": s.get("name_fa"),
                            "series": s.get("series"),
                            "level": s.get("level"),
                        }
                        for s in shades
                    ],
                    "tone_direction": tone,
                    "confidence": conf,
                    "rationale": str(guidance.get("principle") or pattern.get("intent") or pid),
                    "conditions": ["strand_test_recommended"]
                    if conf.startswith("LOW") or pid in {"P03_counter_orange_brass", "P06_fashion_red_wine_cherry"}
                    else [],
                }
            )

        if not options:
            return _blocked(
                request,
                engine_state="NEEDS_MORE_INFORMATION",
                consultation_status="NEEDS_INFORMATION_OR_TEST",
                reason_codes=["KNOWLEDGE_GAP"],
                summary="در کاتالوگ برای سری/سطح هدف سایه‌ای پیدا نشد.",
                missing=[],
                limitations=["انتخاب از shade_index نتیجه خالی داد."],
                next_step={"action": "REFINE_TARGET", "message_fa": "سطح یا ته‌رنگ هدف را تنظیم کنید."},
                evidence_refs=evidence_refs[:1],
            )

        limitations = [
            "دانش کاندیداست؛ نسبت ترکیب و اکسیدان تعریف نشده است.",
            "کدها فقط از کاتالوگ ۸۸تایی بیجورکا انتخاب شده‌اند.",
            "پیشنهاد جایگزین تشخیص حضوری نیست.",
        ]

        return {
            "request_id": request["request_id"],
            "case_ref": request["case_ref"],
            "evaluated_case_version": request["case_version"],
            "evaluated_target_version": request["target_version"],
            "engine_state": "SUGGESTION_REVIEWABLE",
            "consultation_status": "SYSTEM_REASONED_SUGGESTION",
            "reason_codes": [],
            "summary": (
                f"پیشنهاد کاندیدای بیجورکا: سطح هدف {target_level}، ته‌رنگ {tone}، "
                f"سفید {gray}٪، {len(options)} گزینه از کاتالوگ واقعی."
            ),
            "options": options,
            "missing_information": [],
            "evidence_refs": [evidence_refs[0]],
            "limitations": limitations,
            "next_step": {
                "action": "REVIEW_OPTIONS",
                "message_fa": "گزینه‌ها را بررسی کنید؛ قبل از اجرا strand test توصیه می‌شود.",
            },
        }
