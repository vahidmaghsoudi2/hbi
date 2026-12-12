# مسیر مشاوره متنی ساختاریافته — MVP v1

**وضعیت:** CANDIDATE  
**مرحله:** ۷ از مسیر تکمیل مشاوره ترکیب رنگ  
**شاخه کاری واحد:** `feat/hair-mixing-permission-gate-v1`

## هدف
حداقل محصول قابل‌استفاده برای مشاوره **بدون تصویر**: اپراتور/سیستم مصنوعی فیلدهای متنی را می‌فرستد و پیشنهاد جهت‌دار بیجورکا می‌گیرد.

## Endpoint

`POST /api/v1/hair/mixing/consult`  
`GET  /api/v1/hair/mixing/input-schema`

### پیش‌شرط مجوز
- نقش: REVIEWER_QA | PO | ADMIN
- `case_id` باید با `SYNTHETIC-` شروع شود
- `HBI_HAIR_MIXING_MODE` ∈ {`synthetic_only`, `candidate`} (مقدار `off` = 403)

## فیلدهای ورودی الزامی
| فیلد | مقدار |
|------|--------|
| current_level | 1–10 + knowledge_state |
| target_level | 1–10 + knowledge_state |
| target_tone_family | natural/ash/smoky/... + knowledge_state |
| gray_percent | 0–100 + knowledge_state |

## فیلدهای اختیاری مفید
visible_undertone, prior_color_history, desired_result_description, porosity_or_damage_notes

## خروجی
- consultation (Adapter 0.2)
- audit (مرحله ۶)
- mixing_mode
- chemical_execution=PROHIBITED
- display_allowed=false

## مثال
```json
{
  "case_id": "SYNTHETIC-MIX-001",
  "case_version": 1,
  "target_version": 1,
  "hair_color": {
    "current_level": {"value": 5, "knowledge_state": "KNOWN"},
    "target_level": {"value": 6, "knowledge_state": "KNOWN"},
    "target_tone_family": {"value": "ash", "knowledge_state": "KNOWN"},
    "gray_percent": {"value": 40, "knowledge_state": "KNOWN"}
  }
}
```

## خارج از دامنه MVP متنی
- تصویر
- داده واقعی مشتری
- دستور اکسیدان/زمان
