"""HBI Hair Color Consultation Engine v1

Implements the decision logic defined in:
  docs/homepage/encyclopedia/hair-color/knowledge/consultation_protocol_v1.md

Responsibilities (V1):
- Diagnose the case
- Assess risk and feasibility
- Produce three scenarios: conservative / balanced / not_recommended
- Emit serious warnings when needed
- Always leave final decision to the operator

This engine does NOT emit chemical formulas or developer volumes as executable instructions.
It is designed to sit in front of (or alongside) the MixingEngine.
"""
from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any, Mapping


# ---------------------------------------------------------------------------
# Data structures
# ---------------------------------------------------------------------------

@dataclass
class Scenario:
    key: str                    # conservative | balanced | not_recommended
    title_fa: str
    description_fa: str
    is_primary: bool = False


@dataclass
class ConsultationResult:
    diagnosis_fa: str
    feasibility_fa: str
    scenarios: list[Scenario]
    primary_key: str
    warnings: list[str] = field(default_factory=list)
    missing_fields: list[str] = field(default_factory=list)
    zone_formulation_needed: bool = False
    requires_operator_approval: bool = True
    next_action_fa: str = "تصمیم نهایی با اپراتور است."
    engine_state: str = "SUGGESTION_REVIEWABLE"  # or NEEDS_MORE_INFORMATION / STOP_OR_REFER

    def to_dict(self) -> dict[str, Any]:
        return {
            "diagnosis_fa": self.diagnosis_fa,
            "feasibility_fa": self.feasibility_fa,
            "scenarios": [
                {
                    "key": s.key,
                    "title_fa": s.title_fa,
                    "description_fa": s.description_fa,
                    "is_primary": s.is_primary,
                }
                for s in self.scenarios
            ],
            "primary_key": self.primary_key,
            "warnings": self.warnings,
            "missing_fields": self.missing_fields,
            "zone_formulation_needed": self.zone_formulation_needed,
            "requires_operator_approval": self.requires_operator_approval,
            "next_action_fa": self.next_action_fa,
            "engine_state": self.engine_state,
        }

    def format_fa(self) -> str:
        lines = ["=== نتیجه مشاوره رنگ مو (نسخه ۱) ===", ""]
        lines.append(f"تشخیص:\n{self.diagnosis_fa}")
        lines.append(f"\nامکان‌پذیری:\n{self.feasibility_fa}")
        lines.append("\n--- سناریوها ---")
        for s in self.scenarios:
            marker = "  ← پیشنهاد اصلی" if s.is_primary else ""
            lines.append(f"• {s.title_fa}: {s.description_fa}{marker}")
        if self.warnings:
            lines.append("\n--- هشدارها ---")
            for w in self.warnings:
                lines.append(f"⚠ {w}")
        if self.missing_fields:
            lines.append("\n--- اطلاعات ناقص ---")
            for m in self.missing_fields:
                lines.append(f"- {m}")
        if self.zone_formulation_needed:
            lines.append("\nZone Formulation: توصیه می‌شود.")
        lines.append(f"\nاقدام بعدی: {self.next_action_fa}")
        lines.append("(تصمیم نهایی همیشه با اپراتور است)")
        return "\n".join(lines)


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

RED_KEYWORDS = ("sharab", "شرابی", "burgundy", "wine", "red", "قرمز", "آلبالو", "cherry")
HENNA_KEYWORDS = ("henna", "حنا")
METAL_KEYWORDS = ("metal", "متال", "metallic")


def _has_keyword(text: str | None, keywords: tuple[str, ...]) -> bool:
    if not text:
        return False
    lower = text.lower()
    return any(k in lower for k in keywords)


def _as_float(value: Any) -> float | None:
    if isinstance(value, bool):
        return None
    if isinstance(value, (int, float)):
        return float(value)
    if isinstance(value, str):
        try:
            return float(value.strip())
        except ValueError:
            return None
    return None


def _extract(case: Mapping[str, Any], *keys: str) -> Any:
    """Try multiple possible key names."""
    for k in keys:
        if k in case and case[k] is not None:
            return case[k]
    # nested hair_color
    hair = case.get("hair_color")
    if isinstance(hair, Mapping):
        for k in keys:
            if k in hair and hair[k] is not None:
                val = hair[k]
                if isinstance(val, Mapping) and "value" in val:
                    return val["value"]
                return val
    return None


# ---------------------------------------------------------------------------
# Main engine
# ---------------------------------------------------------------------------

class ConsultationEngine:
    """V1 consultation decision engine."""

    def evaluate(self, case: Mapping[str, Any]) -> ConsultationResult:
        previous_color = _extract(case, "previous_color", "prior_color_history", "last_color")
        if isinstance(previous_color, list):
            previous_color = " ".join(str(x) for x in previous_color)

        target_shade = _extract(case, "target_shade", "target_tone_family", "target")
        current_level = _as_float(_extract(case, "current_level", "current_level_mid", "level"))
        root_level = _as_float(_extract(case, "current_level_root", "root_level"))
        target_level = _as_float(_extract(case, "target_level"))
        gray = _as_float(_extract(case, "gray_percent", "gray", "white_percent"))
        porosity = str(_extract(case, "porosity") or "medium").lower()
        last_days = _as_float(_extract(case, "last_color_days_ago", "days_since_last_color"))
        history = _extract(case, "chemical_history", "history") or []
        if isinstance(history, str):
            history = [history]

        missing: list[str] = []
        if current_level is None and root_level is None:
            missing.append("سطح فعلی مو")
        if target_shade is None and target_level is None:
            missing.append("هدف مشتری")
        if previous_color is None:
            missing.append("رنگ / سابقه قبلی")

        warnings: list[str] = []
        saturated_red = _has_keyword(str(previous_color) if previous_color else None, RED_KEYWORDS)
        recent = last_days is not None and last_days <= 14
        high_porosity = porosity in {"high", "بالا"}
        has_henna = any(_has_keyword(str(h), HENNA_KEYWORDS) for h in history)
        has_metal = any(_has_keyword(str(h), METAL_KEYWORDS) for h in history)

        if has_henna or has_metal:
            warnings.append("سابقه حنا یا مواد متالیک → ارزیابی تخصصی الزامی است.")
        if saturated_red:
            warnings.append(
                "رنگ قبلی شرابی/قرمز اشباع‌شده → پیگمنت قرمز مقاوم است. "
                "اجرای مستقیم رنگ جدید ریسک نتیجه گل‌آلود یا قرمز باقی‌مانده دارد."
            )
        if recent:
            warnings.append("رنگ‌آمیزی اخیر (کمتر از ۲ هفته) → ریسک بالاتر آسیب و جذب ناهموار.")
        if high_porosity:
            warnings.append("تخلخل بالا → جذب سریع‌تر؛ اکسیدان پایین‌تر و زمان کمتر برای انتها توصیه می‌شود.")

        gap = None
        if target_level is not None and (current_level is not None or root_level is not None):
            base = current_level if current_level is not None else root_level
            gap = abs(target_level - base)  # type: ignore[arg-type]

        zone_needed = high_porosity or (
            root_level is not None
            and current_level is not None
            and abs(root_level - current_level) >= 1.5
        )

        # ---------- Decision logic (V1 protocol) ----------
        if len(missing) >= 3:
            return ConsultationResult(
                diagnosis_fa="اطلاعات ناکافی برای ارائه پیشنهاد اجرایی.",
                feasibility_fa="امکان‌پذیری قابل ارزیابی نیست تا اطلاعات تکمیل شود.",
                scenarios=[
                    Scenario(
                        "not_recommended",
                        "غیرقابل توصیه (فعلاً)",
                        "تا تکمیل اطلاعات ضروری، پیشنهاد اجرایی داده نمی‌شود.",
                        is_primary=True,
                    )
                ],
                primary_key="not_recommended",
                warnings=warnings,
                missing_fields=missing,
                engine_state="NEEDS_MORE_INFORMATION",
                next_action_fa="ابتدا اطلاعات ضروری را تکمیل کنید.",
            )

        if saturated_red and (gap is None or gap >= 2 or recent):
            scenarios = [
                Scenario(
                    "conservative",
                    "محافظه‌کارانه",
                    "ابتدا کاهش شدت پیگمنت قرمز (خنثی‌سازی کنترل‌شده) سپس رسیدن تدریجی به هدف. اولویت با سلامت مو.",
                    is_primary=True,
                ),
                Scenario(
                    "balanced",
                    "متعادل",
                    "در صورت سلامت خوب مو: ترکیب با ضدقرمزی + Natural + رنگ هدف، همراه با strand test و در صورت نیاز zone.",
                    is_primary=False,
                ),
                Scenario(
                    "not_recommended",
                    "غیرقابل توصیه",
                    "اجرای مستقیم رنگ هدف روی شرابی/قرمز اشباع‌شده بدون آماده‌سازی. ریسک نتیجه نامطلوب بالاست.",
                    is_primary=False,
                ),
            ]
            return ConsultationResult(
                diagnosis_fa=(
                    "این کیس اصلاح رنگ است. رنگ قبلی شرابی/قرمز اشباع‌شده دارد. "
                    "رسیدن مستقیم به هدف در یک مرحله احتمال نتیجه نامطلوب را بالا می‌برد."
                ),
                feasibility_fa="در یک جلسه مستقیم توصیه نمی‌شود. مسیر چندمرحله‌ای یا خنثی‌سازی اولیه امن‌تر است.",
                scenarios=scenarios,
                primary_key="conservative",
                warnings=warnings,
                missing_fields=missing,
                zone_formulation_needed=zone_needed,
                engine_state="STOP_OR_REFER",
                next_action_fa="مسیر محافظه‌کارانه پیشنهاد می‌شود. تصمیم نهایی با اپراتور است.",
            )

        if gap is not None and gap <= 1 and not saturated_red and not recent:
            scenarios = [
                Scenario(
                    "conservative",
                    "محافظه‌کارانه",
                    "تغییر ملایم با اولویت سلامت مو و پوشش مناسب سفیدی.",
                    is_primary=True,
                ),
                Scenario(
                    "balanced",
                    "متعادل",
                    "نزدیک‌تر به خواسته مشتری با کنترل ریسک.",
                    is_primary=False,
                ),
                Scenario(
                    "not_recommended",
                    "غیرقابل توصیه",
                    "اقدام تهاجمی غیرضروری.",
                    is_primary=False,
                ),
            ]
            return ConsultationResult(
                diagnosis_fa="تغییر محدود در سطح یا عمدتاً تغییر تناژ. شرایط نسبتاً مناسب به نظر می‌رسد.",
                feasibility_fa="قابل انجام در یک جلسه با رویکرد محافظه‌کارانه.",
                scenarios=scenarios,
                primary_key="conservative",
                warnings=warnings,
                missing_fields=missing,
                zone_formulation_needed=zone_needed,
            )

        # Default medium-risk path
        scenarios = [
            Scenario(
                "conservative",
                "محافظه‌کارانه",
                "مسیر کم‌ریسک‌تر و احتمالاً چندجلسه.",
                is_primary=False,
            ),
            Scenario(
                "balanced",
                "متعادل",
                "تعادل بین خواسته مشتری و واقعیت فنی.",
                is_primary=True,
            ),
            Scenario(
                "not_recommended",
                "غیرقابل توصیه",
                "تغییر شدید در یک جلسه بدون آماده‌سازی.",
                is_primary=False,
            ),
        ]
        return ConsultationResult(
            diagnosis_fa="کیس متوسط. نیاز به ارزیابی دقیق‌تر سطح، تخلخل و سابقه دارد.",
            feasibility_fa="با مدیریت انتظار و در صورت نیاز zone formulation قابل بررسی است.",
            scenarios=scenarios,
            primary_key="balanced",
            warnings=warnings,
            missing_fields=missing,
            zone_formulation_needed=zone_needed,
        )

    def __call__(self, case: Mapping[str, Any]) -> ConsultationResult:
        return self.evaluate(case)


# ---------------------------------------------------------------------------
# Convenience
# ---------------------------------------------------------------------------

def consult(case: Mapping[str, Any]) -> ConsultationResult:
    return ConsultationEngine().evaluate(case)


if __name__ == "__main__":
    demo = {
        "previous_color": "شرابی",
        "target_shade": "7.53",
        "target_level": 7,
        "current_level": 5,
        "gray_percent": 30,
        "porosity": "medium",
        "last_color_days_ago": 20,
    }
    result = consult(demo)
    print(result.format_fa())
