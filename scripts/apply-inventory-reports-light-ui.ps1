# Lighten Inventory/Accounting pages (were dark radial) and clarify inventory is report view not main menu
$ErrorActionPreference = "Stop"

$css = "frontend/src/styles/accounting.css"
if (-not (Test-Path $css)) { throw "Missing $css" }
$c = Get-Content -Raw -Encoding UTF8 $css

# Replace dark root background/text with light workspace colors
$c = $c -replace
  'background: radial-gradient\(1200px 600px at 20% -10%, #1a2a40 0%, var\(--bg, #0f1419\) 55%\);',
  'background: #f4f6f9;'
$c = $c -replace
  'color: var\(--text, #e8eef7\);',
  'color: #1a2332;'
$c = $c -replace
  'background: rgba\(15, 20, 25, 0\.9\);',
  'background: #ffffff;'
$c = $c -replace
  'border-bottom: 1px solid var\(--border, #2d3a4f\);',
  'border-bottom: 1px solid #d8dee8;'

# Append light overrides if not present
if ($c -notmatch 'acc-root-light-overrides') {
  $c += @'

/* acc-root-light-overrides — readable report pages on Homepage */
.acc-root {
  background: #f4f6f9 !important;
  color: #1a2332 !important;
}
.acc-header {
  background: #ffffff !important;
  border-bottom: 1px solid #d8dee8 !important;
}
.acc-menu-panel,
.acc-panel,
.acc-table-wrap {
  background: #ffffff;
  color: #1a2332;
  border: 1px solid #e2e8f0;
  border-radius: 12px;
}
.acc-menu {
  display: flex;
  flex-wrap: wrap;
  gap: 0.5rem;
}
.acc-menu-item {
  background: #eef2f7;
  color: #1a2332;
  border: 1px solid #d0d7e2;
  border-radius: 999px;
  padding: 0.4rem 0.9rem;
}
.acc-menu-item.selected {
  background: #dbeafe;
  border-color: #3b82f6;
  font-weight: 600;
}
.acc-table th {
  background: #eef2f7;
  color: #1a2332;
}
.acc-link-btn {
  background: #eef2f7;
  color: #1a2332;
  border: 1px solid #d0d7e2;
}
.acc-error { color: #b91c1c; }
'@
}

Set-Content -Path $css -Value $c -Encoding UTF8
Write-Host "Updated $css"

$inv = "frontend/src/pages/InventoryHomePage.tsx"
if (Test-Path $inv) {
  $t = Get-Content -Raw -Encoding UTF8 $inv
  $t = $t.Replace(
    '<p className="acc-kicker">HBI · کالا و موجودی</p>',
    '<p className="acc-kicker">HBI · موجودی و گزارش‌ها</p>'
  )
  $t = $t.Replace(
    '<h1>کالا و موجودی</h1>',
    '<h1>گزارش موجودی</h1>'
  )
  $t = $t.Replace(
    '<p className="acc-lead">گزارش موجودی، کمبود و گردش کالا؛ جدا از مدیریت مشخصات محصول.</p>',
    '<p className="acc-lead">این صفحه گزارش است (نه منوی اصلی). بین نماها جابه‌جا شوید؛ برای عملیات خرید از «خرید و فروش» استفاده کنید.</p>'
  )
  $t = $t.Replace(
    'aria-label="بخش‌های موجودی"',
    'aria-label="نمای گزارش موجودی"'
  )
  Set-Content -Path $inv -Value $t -Encoding UTF8
  Write-Host "Updated $inv titles"
}

Write-Host "Done. Restart frontend + hard refresh."
