# V1.1 Smart Completion Governance

**Authority:** سند مبنای ورود، شناسایی و تکمیل دانش محصولات پوستی گالری — V1.1 §7  
**Status:** Binding product rule for Homepage Product Intake  
**Related:** V1_1_HOMEPAGE_READINESS_AND_GAP_MATRIX.md · V1_1_NO_GUESS_DEFAULTS_PATCH.md

## Purpose

باکس تکمیل هوشمند الزام قطعی مسیر ورود محصول در V1 است.  
هدف آن تسریع کار اپراتور است، نه ساخت حقیقت.

## Mandatory rules

1. **Suggestion only**  
   خروجی فقط پیشنهاد است. هیچ فیلدی بدون بررسی و اقدام صریح اپراتور به‌عنوان داده تأییدشده ذخیره نمی‌شود.

2. **No invented data**  
   اگر مقدار در متن ورودی وجود ندارد → فیلد خالی بماند یا UNKNOWN.  
   پیش‌فرض ساختگی (مثلاً size=50ml یا variant=clear) ممنوع است.

3. **Source attribution required**  
   هر داده‌ای که به Evidence یا ProductKnowledge می‌رود باید Source و Claim Type داشته باشد (FACT / MANUFACTURER_CLAIM / …).

4. **Never auto-create / auto-activate**  
   تکمیل هوشمند محصول نمی‌سازد، وضعیت را عوض نمی‌کند، از DuplicateCheck یا QA عبور نمی‌کند.

5. **Product Line never inferred**  
   انتخاب Product Line فقط توسط اپراتور انجام می‌شود.

6. **Category / template is classification, not claim**  
   انتخاب قالب یا دسته پیشنهادی به معنی تأیید علمی کاربرد یا ارتباط با مشکل پوستی نیست.

7. **Operator remains accountable**  
   مسئولیت نهایی صحت هویت و دانش با اپراتور و مالک محصول است.

## UI requirements (to be implemented)

- برچسب واضح روی خروجی تکمیل هوشمند: «پیشنهاد — نیاز به تأیید اپراتور»
- تمایز بصری بین مقدار استخراج‌شده و مقدار خالی/UNKNOWN
- امکان رد کامل پیشنهاد و ورود دستی

## Value / Risk

| Aspect | Value-add | Risk if violated |
|--------|-----------|------------------|
| Speed | اپراتور سریع‌تر فیلدها را پر می‌کند | — |
| Integrity | حقیقت فقط بعد از تأیید انسانی ثبت می‌شود | آلودگی FACT و ProductKnowledge |
| Audit | منبع هر داده قابل ردیابی است | تصمیم‌های غیرقابل دفاع در مشاوره |

## Non-goals

- تحقیق خودکار و مستقل در اینترنت (دامنه جدا و نیازمند مجوز)
- تأیید علمی یا ایمنی محصول
- اتصال خودکار به بانک مشکلات پوستی

## Implementation status (2026-12-12)

- `completeFromIntro` exists and is extractive in intent.
- Hard-coded brand invention lists removed (V1.1 no-guess).
- EMPTY defaults no longer invent size/variant.
- Full UI labelling and end-to-end governance still PARTIAL — tracked in readiness matrix.
