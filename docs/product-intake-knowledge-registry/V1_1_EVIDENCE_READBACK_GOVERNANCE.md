# V1.1 Evidence & Read-back Governance

**Authority:** سند مبنای ورود V1.1 — جداسازی FACT / CLAIM / UNKNOWN و ممنوعیت ادعای موفقیت بدون Read-back  
**Status:** Binding product rule for Homepage Product Intake  
**Related:** V1_1_HOMEPAGE_READINESS_AND_GAP_MATRIX.md · V1_1_SMART_COMPLETION_GOVERNANCE.md

## Purpose

هر داده دانش محصول فقط از مسیر Evidence با منبع قابل ردیابی وارد می‌شود.  
موفقیت ثبت فقط پس از بازخوانی از سرور اعلام می‌شود.

## Mandatory rules

1. **No write without source**  
   claim + source_type + source_reference الزامی است.

2. **Claim type discipline**  
   - `MANUFACTURER_CLAIM` — ادعای سازنده  
   - `FACT` — فقط وقتی منبع مستقل/مقرراتی/آزمایشی صریح است  
   - `UNKNOWN` — وقتی قطعیت نیست  
   - `CONFLICT` — تعارض منابع  
   حدس اپراتور هرگز FACT نیست.

3. **Default state after create**  
   QA=`PENDING` · evidence_status=`UNKNOWN` تا بررسی صریح.

4. **Read-back required**  
   بعد از `createResearchDraft` باید `getProductEvidence` اجرا شود و لیست سروری نمایش داده شود.  
   پیام موفقیت فقط بر اساس داده بازخوانی‌شده مجاز است.

5. **Verify is explicit**  
   `verifyEvidence` نیازمند دلیل بررسی است و جایگزین ساخت دانش از حدس نمی‌شود.

6. **No activation from Evidence path**  
   این مسیر محصول را ACTIVE یا مشاوره‌ای نمی‌کند.

## UI requirements

- نمایش `claim_type` در هر ردیف بازخوانی‌شده  
- دکمه «بازخوانی شواهد» همیشه در دسترس  
- هشدار هنگام انتخاب `FACT`  
- پیام‌ها صریحاً PENDING/UNKNOWN را بگویند

## Value / Risk

| Aspect | Value-add | Risk if violated |
|--------|-----------|------------------|
| Source binding | دانش قابل دفاع | ادعای بی‌مدرک در مشاوره |
| Read-back | اطمینان از persistence واقعی | پیام موفقیت دروغین |
| FACT discipline | جداسازی حقیقت از ادعا | آلودگی بانک دانش |

## Implementation status (2026-12-12)

- createResearchDraft + loadResearch after save: present  
- verifyEvidence with reason: present  
- claim_type selector: present  
- claim_type in list row + FACT warning: applied on this branch  
