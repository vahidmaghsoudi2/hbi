# Homepage IA: merge Purchase into Sales (خرید و فروش),
# merge Accounting reports into Inventory (موجودی و گزارش‌ها).
# Product management stays identity-only (no purchase doc).
$ErrorActionPreference = "Stop"
$path = "frontend/src/pages/NewHomePage.tsx"
if (-not (Test-Path $path)) { throw "Missing $path" }
$t = Get-Content -Raw -Encoding UTF8 $path

# --- Main menu cards ---
$t = $t.Replace(
  '<article className="pro-product-card"><h2>فروش</h2><p className="pro-muted">ثبت فروش؛ مشاوره پیش‌نیاز فروش مستقیم نیست.</p><button type="button" className="pro-btn-primary" onClick={() => openMainSection("sales")}>ورود به فروش</button></article>',
  '<article className="pro-product-card"><h2>خرید و فروش</h2><p className="pro-muted">عملیات روزمره: ثبت خرید (ورود انبار با قیمت خرید) و ثبت فروش. تعریف مشخصات کالا در مدیریت محصولات است.</p><button type="button" className="pro-btn-primary" onClick={() => openMainSection("sales")}>ورود به خرید و فروش</button></article>'
)

$t = $t.Replace(
  '<article className="pro-product-card"><h2>کالا و موجودی</h2><p className="pro-muted">عملیات انبار و گردش موجودی؛ تعریف و تکمیل مشخصات محصول در «مدیریت محصولات» انجام می‌شود.</p><button type="button" className="pro-btn-primary" onClick={() => openMainSection("inventory")}>ورود به کالا و موجودی</button></article>',
  '<article className="pro-product-card"><h2>موجودی و گزارش‌ها</h2><p className="pro-muted">موجودی، کمبود، گردش کالا و گزارش‌های فروش/مالی — فقط مشاهده و کنترل.</p><button type="button" className="pro-btn-primary" onClick={() => openMainSection("inventory")}>ورود به موجودی و گزارش‌ها</button></article>'
)

# Remove standalone خرید and حسابداری cards from main grid
$buyCard = '<article className="pro-product-card"><h2>خرید</h2><p className="pro-muted">جریان تأمین و ورود فیزیکی موجودی؛ مشخصات محصول اینجا تعریف نمی‌شود. Stock-In طبق Backend فقط برای محصول تأییدشده مجاز است.</p><button type="button" className="pro-btn-primary" onClick={() => openMainSection("purchases")}>ورود به خرید</button></article>'
if ($t.Contains($buyCard)) { $t = $t.Replace($buyCard, '') ; Write-Host "Removed standalone خرید card" } else { Write-Host "خرید card pattern not exact — check manually" }

# Accounting card may be split across lines; remove by regex
$t2 = [regex]::Replace($t, '<article className="pro-product-card"><h2>حسابداری و گزارش‌ها</h2>.*?</article>', '', 1)
if ($t2.Length -lt $t.Length) { $t = $t2; Write-Host "Removed حسابداری card" } else { Write-Host "حسابداری card not matched" }

# --- Section titles map ---
$t = $t.Replace('sales: "فروش"', 'sales: "خرید و فروش"')
$t = $t.Replace('inventory: "کالا و موجودی"', 'inventory: "موجودی و گزارش‌ها"')
$t = $t.Replace('purchases: "خرید"', 'purchases: "خرید و فروش"')
$t = $t.Replace('reports: "حسابداری و گزارش‌ها"', 'reports: "موجودی و گزارش‌ها"')

# --- sales section: both خرید and فروش ---
$oldSales = '{mainSection === "sales" ? <article className="pro-product-card"><h2>ثبت فروش مستقیم</h2><p className="pro-muted">ثبت فروش بدون الزام به مشاورهٔ قبلی؛ نمایش آخرین فروش پس از ثبت.</p><button type="button" className="pro-btn-primary" onClick={() => go("sales")}>بازکردن ثبت فروش</button></article> : null}'
$newSales = @'
{mainSection === "sales" || mainSection === "purchases" ? <>
                <article className="pro-product-card"><h2>ثبت فروش</h2><p className="pro-muted">ثبت فروش بدون الزام به مشاورهٔ قبلی.</p><button type="button" className="pro-btn-primary" onClick={() => go("sales")}>بازکردن ثبت فروش</button></article>
                <article className="pro-product-card"><h2>خرید / ورود کالا</h2><p className="pro-muted">ثبت تعداد و قیمت خرید و ورود فیزیکی به انبار. مشخصات کالا از مدیریت محصولات می‌آید.</p><Link to="/purchase" className="pro-btn-primary">بازکردن خرید</Link></article>
              </> : null}
'@
if ($t.Contains($oldSales)) { $t = $t.Replace($oldSales, $newSales); Write-Host "sales section merged" } else { Write-Host "sales section pattern miss" }

# --- inventory section: add reports ---
$oldInvEnd = @'
              {mainSection === "inventory" ? <>
                <article className="pro-product-card"><h2>موجودی کالا</h2><p className="pro-muted">موجودی قابل مشاهده و ارزش‌گذاری‌شده بر پایه آخرین قیمت خرید ثبت‌شده.</p><Link to="/inventory?section=inventory" className="pro-btn-primary">بازکردن گزارش موجودی</Link></article>
                <article className="pro-product-card"><h2>کمبود موجودی</h2><p className="pro-muted">کالاهایی که مقدار ثبت‌شدهٔ موجودی آن‌ها به آستانهٔ هشدار رسیده است.</p><Link to="/inventory?section=low-stock" className="pro-btn-primary">بازکردن کمبود موجودی</Link></article>
                <article className="pro-product-card"><h2>گردش کالا</h2><p className="pro-muted">بررسی گردش‌های ثبت‌شدهٔ ورود و خروج کالا.</p><Link to="/inventory?section=stock-flow" className="pro-btn-primary">بازکردن گردش کالا</Link></article>
              </> : null}
              {mainSection === "purchases" ? <article className="pro-product-card"><h2>خرید / ورود موجودی</h2><p className="pro-muted">ثبت خرید و ورود فیزیکی کالا.</p><Link to="/purchase" className="pro-btn-primary">بازکردن خرید و موجودی</Link></article> : null}
              {mainSection === "reports" ? <>
                <article className="pro-product-card"><h2>گزارش فروش</h2><p className="pro-muted">خلاصه فروش روز جاری.</p><Link to="/accounting?section=sales" className="pro-btn-primary">بازکردن گزارش فروش</Link></article>
                <article className="pro-product-card"><h2>گزارش مالی</h2><p className="pro-muted">خلاصه گزارش مالی موجود.</p><Link to="/accounting?section=finance-report" className="pro-btn-primary">بازکردن گزارش مالی</Link></article>
              </> : null}
'@

$newInv = @'
              {mainSection === "inventory" || mainSection === "reports" ? <>
                <article className="pro-product-card"><h2>موجودی کالا</h2><p className="pro-muted">موجودی قابل مشاهده بر پایه آخرین ورود ثبت‌شده.</p><Link to="/inventory?section=inventory" className="pro-btn-primary">بازکردن گزارش موجودی</Link></article>
                <article className="pro-product-card"><h2>کمبود موجودی</h2><p className="pro-muted">کالاهایی که موجودی آن‌ها به آستانهٔ هشدار رسیده است.</p><Link to="/inventory?section=low-stock" className="pro-btn-primary">بازکردن کمبود موجودی</Link></article>
                <article className="pro-product-card"><h2>گردش کالا</h2><p className="pro-muted">ورود و خروج ثبت‌شدهٔ کالا.</p><Link to="/inventory?section=stock-flow" className="pro-btn-primary">بازکردن گردش کالا</Link></article>
                <article className="pro-product-card"><h2>گزارش فروش</h2><p className="pro-muted">خلاصه فروش روز جاری.</p><Link to="/accounting?section=sales" className="pro-btn-primary">بازکردن گزارش فروش</Link></article>
                <article className="pro-product-card"><h2>گزارش مالی</h2><p className="pro-muted">خلاصه گزارش مالی موجود.</p><Link to="/accounting?section=finance-report" className="pro-btn-primary">بازکردن گزارش مالی</Link></article>
              </> : null}
'@

if ($t.Contains($oldInvEnd)) { $t = $t.Replace($oldInvEnd, $newInv); Write-Host "inventory+reports merged" } else { Write-Host "inventory block pattern miss — partial apply only" }

# openMainSection: map legacy purchases -> sales, reports -> inventory
$anchor = "function openMainSection(next: MainSection) {"
if ($t.Contains($anchor) -and $t -notmatch "legacy menu IA map") {
  $t = $t.Replace($anchor, @'
function openMainSection(next: MainSection) {
    // legacy menu IA map: purchases→sales (خرید و فروش), reports→inventory (موجودی و گزارش‌ها)
    if (next === "purchases") next = "sales";
    if (next === "reports") next = "inventory";
'@)
  Write-Host "openMainSection mapped"
}

Set-Content -Path $path -Value $t -Encoding UTF8
Write-Host "Saved $path"
Write-Host "Done. Restart frontend and hard-refresh browser."
