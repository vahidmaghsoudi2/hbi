# قرارداد ورودی/خروجی مشاوره ترکیب رنگ مو — Draft v0.1

**وضعیت:** `CANDIDATE / DRAFT`  
**دامنه:** مشاوره متنی ترکیب رنگ بیجورکا (بدون تصویر، بدون دستور شیمیایی اجرایی)  
**وابستگی دانش:** `bijourka_mixing_candidate_knowledge_v1`  
**هم‌راستا با:** Adapter Contract 0.2-draft (engine_state / consultation_status / reason_codes)  
**تاریخ:** 2026-12-09

این سند schema مفهومی و فیلدهای الزامی/اختیاری را تعریف می‌کند. پیاده‌سازی runtime و API جداگانه مجوز می‌خواهد.

---

## ۱. اصول

1. Fail-closed: داده ناکافی یا دانش ناکافی → پیشنهاد اجرایی خالی + reason_code مناسب.
2. بدون فرمول شیمیایی، درصد اکسیدان، زمان پردازش.
3. حداکثر ۳ گزینهٔ کاندیدا؛ در حالت مسدود صفر گزینه.
4. هر گزینه باید به `pattern_id` و/یا کد رنگ کاتالوگ قابل ردیابی باشد.
5. فقط دادهٔ مصنوعی تا تصمیم خلاف PO.

---

## ۲. ورودی (Consultation Request Context)

حداقل زمینه‌ای که Orchestrator به موتور می‌دهد (علاوه بر envelopeی Adapter).

### ۲.۱ فیلدهای الزامی برای ارزیابی معنادار

| فیلد | نوع | توضیح |
|------|-----|--------|
| `current_level` | int 1–10 یا `UNKNOWN` | سطح فعلی تقریبی مو |
| `target_level` | int 1–10 یا `UNKNOWN` | سطح هدف |
| `target_tone_family` | enum یا `UNKNOWN` | خانواده ته‌رنگ هدف (پایین) |
| `gray_percent` | int 0–100 یا `UNKNOWN` | درصد سفید |

### ۲.۲ فیلدهای توصیه‌شده (قویاً مؤثر بر کیفیت)

| فیلد | نوع | توضیح |
|------|-----|--------|
| `visible_undertone` | enum یا `UNKNOWN` | ته‌رنگ نامطلوب فعلی: `none` / `orange` / `brass` / `yellow` / `red` / `other` |
| `prior_color_history` | enum | `virgin` / `previously_colored` / `unknown` |
| `desired_result_description` | string (کوتاه) | شرح آزاد هدف مشتری |
| `porosity_or_damage_notes` | string یا `UNKNOWN` | یادداشت آسیب/تخلخل |

### ۲.۳ خانواده ته‌رنگ هدف (`target_tone_family`)

`natural` | `ash` | `smoky` | `olive` | `gold` | `beige` | `mocha` | `chocolate` | `honey` | `hazelnut` | `cherry` | `wine` | `red` | `special` | `unknown`

### ۲.۴ وضعیت داده برای هر فیلد

هر مقدار تصمیم‌ساز باید یکی از این حالت‌ها را داشته باشد (هم‌راستا با Adapter):

`KNOWN` | `UNKNOWN` | `NOT_ASKED` | `MISSING` | `CONFLICT` | `NOT_APPLICABLE`

`false` یا عدد صفر به‌جای `UNKNOWN` پذیرفته نیست.

---

## ۳. خروجی موتور (Engine Consultation Result)

پس از اعتبارسنجی Adapter، ساختار مفهومی نتیجه:

### ۳.۱ فیلدهای اجباری (هم‌نام با Adapter response)

- `engine_state`
- `consultation_status`
- `reason_codes[]`
- `summary` (متن قابل‌فهم برای اپراتور/مشتری)
- `options[]` (۰ تا ۳)
- `missing_information[]`
- `evidence_refs[]`
- `limitations[]`
- `next_step`

### ۳.۲ ساختار هر گزینه (`options[i]`)

| فیلد | الزام | توضیح |
|------|-------|--------|
| `option_key` | بله | کلید محلی درخواست (نه شناسه دائمی ledger) |
| `pattern_id` | بله | از دانش کاندیدا (مثلاً `P01_gray_coverage_natural`) |
| `primary_series` | بله | آرایه نام سری بیجورکا |
| `suggested_shade_codes` | بله | آرایه کدهای کاتالوگ (مثلاً `["۶", "۶.۱"]`) — حداکثر معقول، بدون نسبت گرم |
| `tone_direction` | بله | خلاصه جهت ته‌رنگ |
| `confidence` | بله | `HIGH` / `MEDIUM` / `LOW` |
| `rationale` | بله | دلیل کوتاه قابل ردیابی |
| `conditions` | خیر | شروط لازم (مثلاً نیاز به strand test) |

### ۳.۳ قواعد مسدودسازی

- اگر `engine_state` ∈ {`NEEDS_MORE_INFORMATION`, `STOP_OR_REFER_WITH_REASON`} → `options` باید `[]` باشد.
- اگر `KNOWLEDGE_GAP` یا `DATA_GAP` یا `SAFETY_CONCERN` در reason_codes → بدون گزینه اجرایی.
- هرگز فیلدهای ممنوع Adapter را برنگرداند.

### ۳.۴ `next_step` (مفهومی)

شیء کوتاه، مثلاً:

```json
{
  "action": "ASK_FOR_GRAY_PERCENT",
  "message_fa": "درصد تقریبی موهای سفید را مشخص کنید."
}
```

یا `REFER_SPECIALIST` / `STRAND_TEST_RECOMMENDED` / `NONE`.

---

## ۴. نگاشت حداقل ورودی → الگو

| شرایط ورودی | الگوی ترجیحی |
|-------------|---------------|
| gray ≥ 30 و tone طبیعی/خنثی | P01 |
| هدف ash/silver | P02 |
| undertone نارنجی/برنجی | P03 |
| هدف gold/honey | P04 |
| هدف chocolate/mocha/hazelnut/... | P05 |
| هدف red/wine/cherry | P06 |
| سطح ≥ 8 و زردی | P07 |
| خارج از جدول یا تعارض | KNOWLEDGE_GAP / DATA_GAP |

---

## ۵. مثال فشرده (مصنوعی)

**ورودی:** current_level=5, target_level=6, target_tone_family=ash, gray_percent=40, prior=previously_colored  
**خروجی مفهومی:**  
- pattern P01 + P02  
- suggested codes از سری طبیعی + خاکستری در محدوده سطح ۶  
- confidence MEDIUM  
- limitation: نسبت دقیق و اکسیدان در دانش نیست

---

## ۶. خارج از دامنه این نسخه

- آنالیز تصویر
- دستور اجرای شیمیایی
- Magic Color یا برند دیگر
- داده واقعی مشتری
- تغییر workflow یا acceptance

---

## ۷. معیار آمادگی برای مرحله ۴ (موتور هسته‌ای)

- [ ] این قرارداد توسط PO یا نماینده تخصصی به‌عنوان پایه طراحی تأیید شود (یا اصلاح شود)
- [ ] دانش v1 بدون تغییر شکلی عمده باقی بماند
- [ ] موتور فقط از JSON دانش + این قرارداد بخواند و fail-closed باشد

**مرجع دانش:** `bijourka_mixing_candidate_knowledge_v1.json`  
**مرجع مدیریتی دامنه:** `docs/homepage/encyclopedia/hair-color/README.md`
