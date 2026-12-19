# ورود گروهی هوشمند محصول + موجودی (بدون پیست در تکمیل هوشمند)

**وضعیت:** مسیر رسمی پیشنهادی برای اپراتور / AI بعد از تأیید مالک  
**شاخه کار:** `agent/grok/homepage-v1.1-alignment-no-guess-smart-complete/20261212`  
**ابزار موجود:** `scripts/bulk_product_intake.py` (از قبل در مخزن) + `scripts/bulk_stock_in_from_checkpoint.py` (جدید)

## اصل
- هویت از CSV تأییدشده ساخته می‌شود (API).
- موجودی با stock-in جدا و فقط بعد از داشتن Product ID.
- پیش‌فرض همیشه dry-run است؛ `--apply` فقط بعد از تأیید شما.
- تکمیل هوشمند متن‌آزاد در این مسیر استفاده **نمی‌شود**.

## فایل‌های نمونه پرودرما
- هویت: `data/imports/proderma_sunvest_sunscreen_batch_v1.csv`
- موجودی ۱۲ عدد: `data/imports/proderma_sunvest_stock_in_v1.csv`  
  قبل از اجرا: `REPLACE_USD_PRICE` و `REPLACE_FX` را با عدد واقعی پر کنید.

## اجرا (محلی)

```powershell
Set-Location E:\HBI_GitHub_Current
git fetch origin
git checkout agent/grok/homepage-v1.1-alignment-no-guess-smart-complete/20261212
git pull origin agent/grok/homepage-v1.1-alignment-no-guess-smart-complete/20261212

# Backend باید روی 8000 باشد
# توکن مدیر:
$env:HBI_ACCESS_TOKEN = "PASTE_ADMIN_TOKEN"

# 1) هویت — فقط برنامه (dry-run)
python scripts/bulk_product_intake.py `
  --input data/imports/proderma_sunvest_sunscreen_batch_v1.csv `
  --base-url http://127.0.0.1:8000

# 2) پس از تأیید شما — اعمال هویت
python scripts/bulk_product_intake.py `
  --input data/imports/proderma_sunvest_sunscreen_batch_v1.csv `
  --base-url http://127.0.0.1:8000 `
  --apply `
  --checkpoint data/imports/proderma_identity.checkpoint.json

# 3) موجودی — dry-run
python scripts/bulk_stock_in_from_checkpoint.py `
  --checkpoint data/imports/proderma_identity.checkpoint.json `
  --stock-csv data/imports/proderma_sunvest_stock_in_v1.csv `
  --base-url http://127.0.0.1:8000

# 4) پس از تأیید — اعمال موجودی
python scripts/bulk_stock_in_from_checkpoint.py `
  --checkpoint data/imports/proderma_identity.checkpoint.json `
  --stock-csv data/imports/proderma_sunvest_stock_in_v1.csv `
  --base-url http://127.0.0.1:8000 `
  --apply
```

## نقش AI بعد از این
AI فقط CSV را طبق الگوی نام فارسی می‌سازد/اصلاح می‌کند.  
اجرای `--apply` فقط با تأیید صریح شما و توکن مدیر.

## آنچه این مسیر نیست
- ورود از GitHub به‌صورت جادویی
- پیست در کادر تکمیل هوشمند
- فروش خودکار (فروش مرحله جدا بعد از موجودی و قیمت فروش است)
