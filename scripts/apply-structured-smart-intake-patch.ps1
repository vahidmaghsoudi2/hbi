# Apply structured smart-intake wiring into ProductIntakePanel.tsx
# Run from repo root after: git pull on the homepage work branch
$ErrorActionPreference = "Stop"
$panel = "frontend/src/pages/ProductIntakePanel.tsx"
if (-not (Test-Path $panel)) { throw "Missing $panel" }
if (-not (Test-Path "frontend/src/lib/structuredSmartIntake.ts")) {
  throw "Missing frontend/src/lib/structuredSmartIntake.ts — git pull first"
}
$t = Get-Content -Raw -Encoding UTF8 $panel
if ($t -match "parseStructuredSmartIntake") {
  Write-Host "Already patched."
  exit 0
}
if ($t -notmatch 'from "\.\./types/api";') { throw "import anchor not found" }
$t = $t.Replace(
  '} from "../types/api";',
  '} from "../types/api";`r`nimport { parseStructuredSmartIntake } from "../lib/structuredSmartIntake";'
)
$old = @'
export function completeFromIntro(raw: string): Draft {
  const text = raw.trim();
  const d: Draft = { ...EMPTY };

  const spfM = text.match(/SPF\s*(\d+\+?)/i);
'@
$new = @'
export function completeFromIntro(raw: string): Draft & { purchase_price_toman?: number; stock_quantity?: number } {
  const text = raw.trim();
  const d: Draft & { purchase_price_toman?: number; stock_quantity?: number } = { ...EMPTY };

  const structured = parseStructuredSmartIntake(text);
  if (structured.structured) {
    d.brand = structured.brand;
    d.product_name = structured.product_name;
    d.product_line = structured.product_line;
    d.variant = structured.variant;
    d.size_value = structured.size_value;
    d.size_unit = structured.size_unit;
    d.spf = structured.spf;
    d.category = structured.category;
    if (structured.purchase_price_toman) d.purchase_price_toman = structured.purchase_price_toman;
    if (structured.stock_quantity) d.stock_quantity = structured.stock_quantity;
    d.product_id = "";
    d.identity_status = "NEEDS_REVIEW";
    d.qa_verdict = "PENDING";
    d.status = "DRAFT";
    return d;
  }

  const spfM = text.match(/SPF\s*(\d+\+?)/i);
'@
if (-not $t.Contains($old)) { throw "completeFromIntro anchor not found — file may have diverged" }
$t = $t.Replace($old, $new)
$oldMsg = 'setMsg("پیشنهاد تکمیل شد — نیاز به تأیید اپراتور. قالب و خانه‌های ویژگی پوست (در صورت کاربرد) پیشنهادی پر شدند؛ «پیدا نشد» را دستی کامل کنید.");'
$newMsg = @'
const priceHint = (completed as { purchase_price_toman?: number }).purchase_price_toman;
    const qtyHint = (completed as { stock_quantity?: number }).stock_quantity;
    const buyHint =
      priceHint || qtyHint
        ? ` | خرید پیشنهادی: تعداد ${qtyHint ?? "—"} × قیمت ${priceHint ?? "—"} تومان (بعد از ثبت هویت در منوی خرید وارد شود)`
        : "";
    setMsg("پیشنهاد تکمیل شد — نیاز به تأیید اپراتور." + buyHint);
'@
if ($t.Contains($oldMsg)) { $t = $t.Replace($oldMsg, $newMsg) }
Set-Content -Path $panel -Value $t -Encoding UTF8
Write-Host "Patched $panel"
