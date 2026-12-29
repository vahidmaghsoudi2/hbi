"""
HBI Hair Color Consultation Engine — Version 1 (Offline / Fail-Closed)

This module implements the decision logic defined in:
  consultation_protocol_v1.md

It does NOT invent formulas. It performs diagnosis, risk assessment,
scenario selection, and produces a structured consultation response.
Final execution decision remains with the operator.
"""

from __future__ import annotations
from dataclasses import dataclass, field
from typing import List, Optional, Dict, Any


@dataclass
class CaseInput:
    """Minimal required input for V1 consultation."""
    current_level_root: Optional[float] = None
    current_level_mid: Optional[float] = None
    gray_percent: Optional[float] = None
    porosity: str = "medium"          # low | medium | high
    thickness: str = "medium"         # fine | medium | coarse
    previous_color: Optional[str] = None   # e.g. "sharab", "natural", "blonde"
    last_color_days_ago: Optional[int] = None
    chemical_history: List[str] = field(default_factory=list)  # henna, metallic, bleach, ...
    target_shade: Optional[str] = None     # e.g. "7.53", "chocolate"
    target_level: Optional[float] = None
    notes: str = ""


@dataclass
class Scenario:
    name: str                 # conservative | balanced | not_recommended
    title_fa: str
    description: str
    recommended: bool = False


@dataclass
class ConsultationResult:
    diagnosis: str
    feasibility: str
    scenarios: List[Scenario]
    primary_recommendation: str
    warnings: List[str]
    requires_operator_approval: bool = True
    missing_info: List[str] = field(default_factory=list)
    zone_formulation_needed: bool = False
    suggested_next_action: str = ""


def _has_saturated_red(previous_color: Optional[str]) -> bool:
    if not previous_color:
        return False
    red_keywords = ["sharab", "شرابی", "burgundy", "wine", "red", "قرمز", "آلبالو"]
    return any(k in previous_color.lower() for k in red_keywords)


def _is_recent_color(days: Optional[int]) -> bool:
    return days is not None and days <= 14


def _level_gap(current: Optional[float], target: Optional[float]) -> Optional[float]:
    if current is None or target is None:
        return None
    return abs(target - current)


def consult(case: CaseInput) -> ConsultationResult:
    """
    Main entry point.
    Returns a structured consultation result following V1 protocol.
    """
    warnings: List[str] = []
    missing: List[str] = []
    scenarios: List[Scenario] = []

    # --- Collect missing information ---
    if case.current_level_root is None and case.current_level_mid is None:
        missing.append("سطح فعلی مو (ریشه/ساقه)")
    if case.gray_percent is None:
        missing.append("درصد سفیدی")
    if case.target_shade is None and case.target_level is None:
        missing.append("هدف دقیق مشتری (شماره یا سطح)")
    if case.previous_color is None:
        missing.append("رنگ قبلی / سابقه رنگ")

    # --- Risk detection ---
    saturated_red = _has_saturated_red(case.previous_color)
    recent = _is_recent_color(case.last_color_days_ago)
    high_porosity = case.porosity == "high"
    has_henna = any("henna" in h.lower() or "حنا" in h for h in case.chemical_history)
    has_metallic = any("metal" in h.lower() or "متال" in h for h in case.chemical_history)

    if has_henna or has_metallic:
        warnings.append("سابقه حنا یا مواد متالیک → ارزیابی تخصصی الزامی است.")
    if saturated_red:
        warnings.append("رنگ قبلی شرابی/قرمز اشباع‌شده → پیگمنت قرمز مقاوم است. اجرای مستقیم رنگ جدید ریسک نتیجه گل‌آلود یا قرمز باقی‌مانده دارد.")
    if recent:
        warnings.append("رنگ‌آمیزی اخیر (کمتر از ۲ هفته) → ریسک بالاتر آسیب و جذب ناهموار.")
    if high_porosity:
        warnings.append("تخلخل بالا → جذب سریع‌تر رنگ، نیاز به اکسیدان پایین‌تر و زمان کمتر در انتها.")

    gap = _level_gap(case.current_level_mid or case.current_level_root, case.target_level)

    # --- Scenario selection logic (V1 rules) ---
    primary = "conservative"

    if missing and len(missing) >= 3:
        # Too little information
        diagnosis = "اطلاعات ناکافی برای ارائه پیشنهاد اجرایی."
        feasibility = "امکان‌پذیری قابل ارزیابی نیست تا اطلاعات تکمیل شود."
        scenarios = [
            Scenario("not_recommended", "غیرقابل توصیه (فعلاً)",
                     "تا تکمیل اطلاعات ضروری، پیشنهاد اجرایی داده نمی‌شود.", True)
        ]
        return ConsultationResult(
            diagnosis=diagnosis,
            feasibility=feasibility,
            scenarios=scenarios,
            primary_recommendation="not_recommended",
            warnings=warnings,
            missing_info=missing,
            suggested_next_action="ابتدا اطلاعات ضروری را تکمیل کنید."
        )

    if saturated_red and (gap is None or gap >= 2 or recent):
        primary = "not_recommended"
        diagnosis = (
            "این کیس اصلاح رنگ است. رنگ قبلی شرابی/قرمز اشباع‌شده دارد. "
            "رسیدن مستقیم به هدف شکلاتی در یک مرحله احتمال نتیجه نامطلوب را بالا می‌برد."
        )
        feasibility = "در یک جلسه مستقیم توصیه نمی‌شود. مسیر چندمرحله‌ای یا خنثی‌سازی اولیه امن‌تر است."

        scenarios = [
            Scenario(
                "conservative",
                "محافظه‌کارانه",
                "ابتدا کاهش شدت پیگمنت قرمز (خنثی‌سازی کنترل‌شده) سپس رسیدن تدریجی به شکلاتی. اولویت با سلامت مو.",
                recommended=True
            ),
            Scenario(
                "balanced",
                "متعادل",
                "در صورت سلامت خوب مو و اصرار مشتری: ترکیب با ضدقرمزی + Natural + شکلاتی، همراه با strand test و zone در صورت نیاز.",
                recommended=False
            ),
            Scenario(
                "not_recommended",
                "غیرقابل توصیه",
                "اجرای مستقیم رنگ شکلاتی روی شرابی اشباع‌شده بدون آماده‌سازی. ریسک نتیجه قرمز باقی‌مانده یا کدر بالاست.",
                recommended=False
            ),
        ]
    elif gap is not None and gap <= 1 and not saturated_red and not recent:
        primary = "conservative"
        diagnosis = "تغییر محدود در سطح یا عمدتاً تغییر تناژ. مو در شرایط نسبتاً مناسب به نظر می‌رسد."
        feasibility = "قابل انجام در یک جلسه با رویکرد محافظه‌کارانه."
        scenarios = [
            Scenario("conservative", "محافظه‌کارانه",
                     "تغییر ملایم با اولویت سلامت مو و پوشش مناسب سفیدی.", True),
            Scenario("balanced", "متعادل",
                     "نزدیک‌تر به خواسته مشتری با کنترل ریسک.", False),
            Scenario("not_recommended", "غیرقابل توصیه",
                     "اقدام تهاجمی غیرضروری.", False),
        ]
    else:
        primary = "balanced"
        diagnosis = "کیس متوسط. نیاز به ارزیابی دقیق‌تر سطح، تخلخل و سابقه دارد."
        feasibility = "با مدیریت انتظار و در صورت نیاز zone formulation قابل بررسی است."
        scenarios = [
            Scenario("conservative", "محافظه‌کارانه",
                     "مسیر کم‌ریسک‌تر و احتمالاً چندجلسه.", False),
            Scenario("balanced", "متعادل",
                     "تعادل بین خواسته مشتری و واقعیت فنی.", True),
            Scenario("not_recommended", "غیرقابل توصیه",
                     "تغییر شدید در یک جلسه بدون آماده‌سازی.", False),
        ]

    zone_needed = high_porosity or (
        case.current_level_root is not None
        and case.current_level_mid is not None
        and abs(case.current_level_root - case.current_level_mid) >= 1.5
    )

    result = ConsultationResult(
        diagnosis=diagnosis,
        feasibility=feasibility,
        scenarios=scenarios,
        primary_recommendation=primary,
        warnings=warnings,
        requires_operator_approval=True,
        missing_info=missing,
        zone_formulation_needed=zone_needed,
        suggested_next_action=(
            "تصمیم نهایی با اپراتور است. در صورت وجود هشدار جدی، تا تأیید اپراتور اجرا نشود."
        ),
    )
    return result


def format_result_fa(result: ConsultationResult) -> str:
    """Human-readable Persian output for operator / test."""
    lines = []
    lines.append("=== نتیجه مشاوره نسخه ۱ ===")
    lines.append(f"\nتشخیص:\n{result.diagnosis}")
    lines.append(f"\nامکان‌پذیری:\n{result.feasibility}")

    lines.append("\n--- سناریوها ---")
    for s in result.scenarios:
        marker = "← پیشنهاد اصلی" if s.recommended else ""
        lines.append(f"• {s.title_fa}: {s.description} {marker}")

    if result.warnings:
        lines.append("\n--- هشدارها ---")
        for w in result.warnings:
            lines.append(f"⚠ {w}")

    if result.missing_info:
        lines.append("\n--- اطلاعات ناقص ---")
        for m in result.missing_info:
            lines.append(f"- {m}")

    if result.zone_formulation_needed:
        lines.append("\nZone Formulation: توصیه می‌شود.")

    lines.append(f"\nاقدام بعدی پیشنهادی: {result.suggested_next_action}")
    lines.append("\n(تصمیم نهایی همیشه با اپراتور است)")
    return "\n".join(lines)


# ---------------------------------------------------------------------------
# Quick self-test (the burgundy → chocolate case)
# ---------------------------------------------------------------------------
if __name__ == "__main__":
    demo = CaseInput(
        previous_color="شرابی",
        target_shade="7.53",
        target_level=7.0,
        current_level_mid=5.0,
        gray_percent=30,
        porosity="medium",
        last_color_days_ago=20,
        notes="سومین رنگ شکلاتی کاتالوگ",
    )
    res = consult(demo)
    print(format_result_fa(res))
