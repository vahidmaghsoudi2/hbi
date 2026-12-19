# Unify Inventory + Accounting pages with Homepage light palette (home.css tokens)
$ErrorActionPreference = "Stop"
$cssPath = "frontend/src/styles/accounting.css"
if (-not (Test-Path $cssPath)) { throw "Missing $cssPath" }

$marker = "/* UNIFIED_LIGHT_GALLERY_THEME */"
$block = @'
/* UNIFIED_LIGHT_GALLERY_THEME
   Match .home-root.pro-home (docs/homepage light gallery console)
   Overrides legacy dark accounting palette everywhere under .acc-root
*/
.acc-root {
  --bg: #f4f0e8;
  --paper: #ffffff;
  --ink: #1f1c18;
  --muted: #6a6358;
  --line: #ddd4c6;
  --brand: #4f6744;
  --brand-2: #3d5235;
  --accent: #8b7355;
  --soft: #e7eee4;
  --surface: #ffffff;
  --surface-2: #f7f3ec;
  --border: #ddd4c6;
  --text: #1f1c18;
  --warn: #8f3a3a;
  --radius: 14px;
  --shadow: 0 10px 36px rgba(31, 28, 24, 0.07);

  min-height: 100vh !important;
  background: var(--bg) !important;
  color: var(--ink) !important;
  font-family: "Segoe UI", Tahoma, "Iranian Sans", system-ui, sans-serif !important;
  direction: rtl;
}

.acc-header {
  background: rgba(244, 240, 232, 0.94) !important;
  border-bottom: 1px solid var(--line) !important;
  backdrop-filter: blur(12px);
}

.acc-header-inner,
.acc-main {
  max-width: 1080px;
}

.acc-kicker,
.acc-brand-sub,
.acc-lead,
.acc-summary-note,
.acc-footer,
.acc-empty {
  color: var(--muted) !important;
}

.acc-brand-title,
.acc-panel h1,
.acc-panel h2,
.acc-section-head h2 {
  color: var(--ink) !important;
}

.acc-brand-mark {
  color: var(--brand) !important;
}

.acc-panel,
.acc-menu-panel,
.acc-table-wrap,
.acc-summary-card {
  background: var(--paper) !important;
  border: 1px solid var(--line) !important;
  border-radius: var(--radius) !important;
  box-shadow: var(--shadow);
  color: var(--ink) !important;
}

.acc-summary-card h3 {
  color: var(--muted) !important;
}

.acc-summary-value {
  color: var(--ink) !important;
}

.acc-menu {
  display: flex !important;
  flex-wrap: wrap !important;
  gap: 0.5rem !important;
  grid-template-columns: none !important;
}

.acc-menu-item,
.acc-menu-back,
.acc-back-btn,
.acc-link-btn {
  background: var(--soft) !important;
  color: var(--ink) !important;
  border: 1px solid var(--line) !important;
  border-radius: 999px !important;
  font-weight: 600;
}

.acc-menu-item.selected,
.acc-menu-back {
  background: #dfe8d9 !important;
  border-color: var(--brand) !important;
  color: var(--brand-2) !important;
}

.acc-menu-badge {
  border-color: var(--line) !important;
  color: var(--muted) !important;
  background: var(--paper) !important;
}

.acc-table {
  width: 100%;
  border-collapse: collapse;
  color: var(--ink) !important;
  background: var(--paper) !important;
}

.acc-table th {
  background: var(--soft) !important;
  color: var(--ink) !important;
  border-bottom: 1px solid var(--line) !important;
  text-align: right;
  padding: 0.55rem 0.65rem;
}

.acc-table td {
  border-bottom: 1px solid var(--line) !important;
  color: var(--ink) !important;
  background: var(--paper) !important;
  padding: 0.55rem 0.65rem;
}

.acc-table tr:nth-child(even) td {
  background: #faf8f4 !important;
}

.acc-table code {
  color: var(--brand-2) !important;
  background: var(--soft) !important;
  padding: 0.1rem 0.35rem;
  border-radius: 6px;
}

.acc-error {
  color: var(--warn) !important;
  background: #f8ecec !important;
  border: 1px solid #e8cfcf !important;
  border-radius: 10px;
  padding: 0.65rem 0.85rem;
}

.acc-unavailable {
  color: var(--accent) !important;
}

.acc-footer {
  border-top: 1px solid var(--line) !important;
  background: transparent !important;
}
'@

$raw = Get-Content -Raw -Encoding UTF8 $cssPath
if ($raw.Contains($marker)) {
  # Replace existing unified block from marker to EOF-ish: drop old unified section then append
  $idx = $raw.IndexOf($marker)
  $raw = $raw.Substring(0, $idx).TrimEnd() + "`r`n`r`n" + $block
  Write-Host "Replaced existing unified theme block"
} else {
  $raw = $raw.TrimEnd() + "`r`n`r`n" + $block
  Write-Host "Appended unified theme block"
}

Set-Content -Path $cssPath -Value $raw -Encoding UTF8
Write-Host "Saved $cssPath"
Write-Host "Restart frontend and hard-refresh (Ctrl+F5)."
