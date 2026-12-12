# راهنمای فعال‌سازی مشاوره ترکیب رنگ بیجورکا — v1

**وضعیت دانش/موتور:** CANDIDATE  
**مسیر کاری واحد:** شاخه `feat/hair-mixing-permission-gate-v1` (مراحل ۶–۱۰)  
**پایه master برای مراحل ۱–۵:** merge PR #679

## ۱. اجزای سیستم

| جزء | مسیر |
|------|------|
| دانش ترکیبی | `docs/.../knowledge/bijourka_mixing_candidate_knowledge_v1.json` |
| ایندکس ۸۸ رنگ | `docs/.../knowledge/bijourka_shade_index_v1.json` |
| موتور | `app/hair_color/mixing_engine.py` |
| مجوز/audit | `app/hair_color/permission_gate.py` |
| API | `app/api/routers/hair_mixing.py` |
| قرارداد I/O | `hair_color_consultation_io_contract_v0.1.md` |
| مسیر متنی MVP | `hair_color_text_consultation_path_v1.md` |
| محدوده تصویر | `hair_color_image_analysis_scope_v0.md` |

## ۲. حالت‌های اجرا (`HBI_HAIR_MIXING_MODE`)

| مقدار | رفتار |
|--------|--------|
| `off` | همه مشاوره‌ها 403 |
| `synthetic_only` (پیش‌فرض) | فقط `SYNTHETIC-*` |
| `candidate` | همان محدودیت مصنوعی فعلی + برچسب candidate |

**هیچ حالتی chemical execution را مجاز نمی‌کند.**

## ۳. API

- `GET  /api/v1/hair/mixing/input-schema`
- `POST /api/v1/hair/mixing/consult`

نقش لازم: REVIEWER_QA | PO | ADMIN

## ۴. تست‌ها

```bash
pytest -q tests/test_hair_color_mixing_engine.py \
         tests/test_hair_mixing_api.py \
         tests/test_hair_mixing_permission_gate.py \
         tests/test_hair_mixing_scenarios_e2e.py
```

## ۵. فعال‌سازی بعد از merge این PR

1. Merge همین یک PR (مراحل ۶–۱۰)
2. env را `synthetic_only` نگه دارید مگر PO خلاف بگوید
3. فقط پرونده‌های `SYNTHETIC-` را به endpoint بدهید
4. برای production واقعی: مجوز جدا + بستن gaps دانش (G01–G07) لازم است

## ۶. صریحاً انجام نشده

- آنالیز تصویر اجرایی
- داده واقعی مشتری
- اکسیدان / زمان / فرمول گرم
- نمایش به مشتری نهایی (`display_allowed=false`)

## ۷. معیار پذیرش این مسیر کاندیدا

- [x] مشاوره متنی مصنوعی با فیلدهای سطح/ته‌رنگ/سفید
- [x] fail-closed روی داده/دانش ناقص
- [x] انتخاب کد از کاتالوگ ۸۸تایی
- [x] permission gate + audit در پاسخ
- [x] بدون chemical execution
