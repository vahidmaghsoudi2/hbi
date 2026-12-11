# پل اپراتور مشاوره رنگ مو — v1

**وضعیت:** CANDIDATE / SYNTHETIC-ONLY  
**مرجع حاکمیتی:** `docs/homepage/encyclopedia/hair-color/README.md`

## اصل
عکس مرجع شبکه + مشاهده زوم گالری **شواهد کمکی**اند.  
اپراتور/متخصص فیلدها را می‌بیند و تأیید می‌کند؛ سپس موتور ترکیب صدا زده می‌شود.

تصویر به‌تنهایی `KNOWN` نمی‌سازد.

## جریان
1. `POST /api/v1/hair/mixing/operator-intake`  
   متادیتای تصاویر + پیش‌نویس مشاهده اپراتور + خواسته مشتری → draft_fields
2. اپراتور فیلدها را در UI/ابزار خود اصلاح و تأیید می‌کند
3. `POST /api/v1/hair/mixing/operator-confirm-consult`  
   `confirmed_fields` + مقادیر → در صورت کامل بودن → MixingEngine

## نقش تصاویر
| role | معنی |
|------|------|
| REFERENCE_WISH | عکس رنگ مطلوب (مثلاً از شبکه) |
| OBSERVED_CAPTURE | ثبت مشاهده مو (مثلاً زوم گالری) |

کیفیت: `EVALUABLE` | `NOT_EVALUABLE` | `UNKNOWN`  
اگر `NOT_EVALUABLE` → مسدود تا تصویر مجدد.

## ممنوع
- داده واقعی مشتری (فقط `SYNTHETIC-`)
- CV خودکار با وضعیت KNOWN
- دستور اکسیدان/زمان/فرمول اجرایی
